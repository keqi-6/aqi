"""她的身体：MUD 世界的接口层。
原则：**无损** —— 原始屏幕永远保留，解析只是附加视图。
上层（drives/mind/wm）只依赖这里的方法，不再碰日志格式。
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import MUD
import fcntl, os, re, time

from aqi.body import capture
from aqi.body import parse as gparse
from aqi.body import effects
from aqi.body import canon
from aqi.body import state as gstate
from aqi.transport.mud import MudCLI
LOCK = os.environ.get("AQI_BODY_LOCK") or "/tmp/aqi_body.lock"
LOG = "/tmp/mud_session.log"
IN = "/tmp/mud_in.txt"
STATE = MUD + "/world.json"

def _mark():
    try: return os.path.getsize(LOG)
    except FileNotFoundError: return 0

def _since(pos):
    try:
        with open(LOG, "r", encoding="utf-8", errors="ignore") as f:
            f.seek(pos); return f.read()
    except FileNotFoundError:
        return ""

def _wait_prompt(pos, timeout=12):
    end = time.time() + timeout
    buf = ""
    while time.time() < end:
        time.sleep(0.4)
        buf = _since(pos)
        if re.search(r"\n>\s*$", buf.rstrip() + "\n"):
            break
    return buf

class Body:
    HP_TTL = 30.0

    def __init__(self):
        self._n = 0
        self.last = {}
        self._last_hp = {}
        self._hp_at = 0.0
        self._cli = MudCLI() if os.environ.get("AQI_MUD_CLI", "1") == "1" else None

    # ---------- 动作 ----------
    def act(self, cmd, timeout=12, settle=0.0):
        """唯一收口：归一化 + 身体互斥（同一时刻只有一个驱动者）。"""
        lk = open(LOCK, "w")
        got = False
        for _ in range(10):
            try:
                fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB); got = True; break
            except OSError:
                time.sleep(0.3)
        if not got:
            lk.close()
            return {"cmd": cmd, "raw": "", "ts": time.time(), "busy": True}
        try:
            return self._act_locked(cmd, timeout, settle)
        finally:
            try: fcntl.flock(lk, fcntl.LOCK_UN)
            except Exception: pass
            lk.close()

    def _act_locked(self, cmd, timeout=12, settle=0.0):
        cmd = canon.canon(cmd)
        if not cmd:
            return {"cmd": "", "raw": "", "ts": time.time(), "skipped": True}
        if self._cli:
            try:
                raw = self._cli.send(cmd, timeout)
            except Exception as e:
                return {"cmd": cmd, "raw": "", "ts": time.time(), "error": str(e)}
        else:
            pos = _mark()
            with open(IN, "a", encoding="utf-8") as f:
                f.write(cmd + "\n")
            raw = _wait_prompt(pos, timeout)
        # 效果类动作会让 hp/容器变化；清 hp 缓存，下一次 snapshot 必须真读
        if (cmd.split()[0].lower() if cmd.split() else "") in ("eat", "drink", "fill", "sleep"):
            self._hp_at = 0.0
        if settle: time.sleep(settle)
        return {"cmd": cmd, "raw": capture.clean(raw), "ts": time.time()}

    # ---------- 感知 ----------
    def look(self):
        r = self.act("look")
        return r["raw"], gparse.look(r["raw"])

    def hp(self):
        r = self.act("hp")
        return r["raw"], gparse.hp(r["raw"])

    def inventory(self):
        r = self.act("i")
        return r["raw"], gparse.inventory(r["raw"])

    def snapshot(self, full=None):
        """当前状态：raw 全保留，parsed 是视图，changes 是和上一次的差异。"""
        self._n += 1
        if full is None:
            full = (self._n % 3 == 1)
        look_raw, look_p = self.look()
        now = time.time()
        hp_raw, hp_p = ("", {})
        if not self._last_hp or now - self._hp_at >= self.HP_TTL:
            hp_raw, hp_p = self.hp()
            if hp_p:
                self._last_hp = dict(hp_p)
                self._hp_at = now
            else:
                hp_p = dict(self._last_hp)
        else:
            hp_p = dict(self._last_hp)
        inv_raw, inv_p = ("", [])
        if full:
            inv_raw, inv_p = self.inventory()
            if not inv_p:                       # 捕获窗口偶尔在背包框前截断，重试一次
                inv_raw, inv_p = self.inventory()

        st = {}
        st["look_ok"] = bool(look_p)
        st.update(look_p)
        st["location"] = st.get("room")
        st.update(hp_p)
        st["hp_at"] = self._hp_at
        st["hp_stale"] = round(max(0.0, now - self._hp_at), 1) if (self._hp_at or self._last_hp) else None
        if inv_p: st["inventory"] = inv_p
        if inv_raw:
            try:
                st["inventory_counts"] = gparse.inventory_counts(inv_raw)
            except Exception:
                st["inventory_counts"] = {}
            try:
                st["wealth"] = gparse.wealth(inv_raw)
            except Exception:
                st["wealth"] = ""
        elif "wealth" in self.last:
            st["wealth"] = self.last.get("wealth")
        st["hp_num"] = {k: v for k, v in hp_p.items()
                        if k in ("food","max_food","water","max_water","qi","max_qi","eff_qi","jing","jingli","max_jingli")}
        st["room_items"] = st.get("items") or []
        st["screen"] = look_raw[-600:]
        st["raw"] = look_raw + "\n" + hp_raw + ("\n" + inv_raw if inv_raw else "")
        prev = self.last or {}
        st = gstate.stamp(
            st, now,
            look_ok=bool(look_p.get("room")),
            body_at=self._hp_at or prev.get("body_at"),
            body_fresh=bool(hp_raw and hp_p),
            inv_ok=bool(inv_p),
        )
        st = gstate.validate(st)
        st["changes"] = effects.diff(self.last, st) if self.last else {}
        self.last = st
        return st
