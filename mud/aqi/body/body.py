"""她的身体：MUD 世界的接口层。
原则：**无损** —— 原始屏幕永远保留，解析只是附加视图。
上层（drives/mind/wm）只依赖这里的方法，不再碰日志格式。
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD") or _os.path.join(_os.environ.get("AQI_ROOT", "/opt/qqbot"), "mud"))
from aqi.core.paths import MUD
import fcntl, os, re, time

from aqi.body import capture
from aqi.body import parse as gparse
from aqi.body import effects
from aqi.body import canon
from aqi.body import state as gstate
from aqi.transport.mud import MudCLI
from aqi.core.paths import rt, resource, MUD_LOG
LOCK = resource("AQI_BODY_LOCK", "aqi_body.lock", "/tmp/aqi_body.lock")
LOG = MUD_LOG
IN = resource("AQI_MUD_IN", "mud_in.txt", "/tmp/mud_in.txt")
STATE = rt("world.json")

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
    # 北侠服务端 hp.c 的硬规则：`time() - last_hp_time < 2` 直接拒绝。
    # 源码：ly19811105/pkuxkx-utf8@0eaf237 cmds/usr/hp.c:221-225。
    # 这是协议层节流，不是游戏语义；不要在 2 秒内重发 hp。
    HP_MIN_INTERVAL = 2.0

    def __init__(self):
        self._n = 0
        self.last = {}
        self._last_hp = {}
        self._hp_at = 0.0
        self._last_hp_sent = 0.0
        self._hp_dirty = True
        self._hp_throttled = False
        self._hp_next_at = 0.0
        self._cli = MudCLI() if os.environ.get("AQI_MUD_CLI", "1") == "1" else None

    # ---------- 动作 ----------
    def act(self, cmd, timeout=12, settle=0.0):
        """唯一收口：归一化 + 身体互斥（同一时刻只有一个驱动者）。"""
        lk = open(LOCK, "w")
        try:
            # 事件驱动：内核级 flock 阻塞等待，不再 sleep 轮询。
            fcntl.flock(lk, fcntl.LOCK_EX)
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
        # 效果类动作会让 hp/容器变化；标脏，由 snapshot 在 2 秒协议窗口后决定是否真读。
        # 不要在这里把 _hp_at 清零：那会让同一回合的每条命令都强制 hp，触发服务端限速。
        if (cmd.split()[0].lower() if cmd.split() else "") in ("eat", "drink", "fill", "sleep"):
            self._hp_dirty = True
        if settle: time.sleep(settle)
        return {"cmd": cmd, "raw": capture.clean(raw), "ts": time.time()}

    # ---------- 感知 ----------
    def look(self):
        r = self.act("look")
        return r["raw"], gparse.look(r["raw"])

    def hp(self):
        r = self.act("hp")
        raw = r.get("raw") or ""
        now = time.time()
        self._last_hp_sent = now
        if "太频繁" in raw:
            self._hp_throttled = True
            self._hp_next_at = max(self._hp_next_at, now + self.HP_MIN_INTERVAL)
            return raw, {}
        self._hp_throttled = False
        return raw, gparse.hp(raw)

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
        hp_fresh = False
        # 协议窗口优先于 TTL：即使 TTL 到期，也不在 2 秒内重发。
        not_before = max(self._hp_next_at, self._last_hp_sent + self.HP_MIN_INTERVAL)
        due = now >= not_before and (
            (not self._last_hp) or (now - self._hp_at >= self.HP_TTL) or self._hp_dirty
        )
        if due:
            hp_raw, hp_p = self.hp()
            if hp_p:
                self._last_hp = dict(hp_p)
                self._hp_at = now
                self._hp_dirty = False
                hp_fresh = True
            else:
                self._hp_next_at = max(self._hp_next_at,
                                       time.time() + self.HP_MIN_INTERVAL)
                hp_p = dict(self._last_hp)
        else:
            hp_p = dict(self._last_hp)
        inv_raw, inv_p = ("", [])
        if full:
            inv_raw, inv_p = self.inventory()
            if not inv_p:                       # 捕获窗口偶尔在背包框前截断，重试一次
                inv_raw, inv_p = self.inventory()

        st = {}
        st["look_ok"] = bool(look_p.get("room"))
        st.update(look_p)
        st["location"] = st.get("room")
        st.update(hp_p)
        st["hp_at"] = self._hp_at
        st["hp_stale"] = round(max(0.0, now - self._hp_at), 1) if (self._hp_at or self._last_hp) else None
        st["hp_fresh"] = bool(hp_fresh)
        st["body_fresh"] = bool(hp_fresh)
        st["hp_throttled"] = bool(self._hp_throttled)
        st["hp_pending"] = bool(self._hp_dirty)
        st["hp_next_at"] = self._hp_next_at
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
            body_fresh=bool(hp_fresh),
            inv_ok=bool(inv_p),
        )
        st = gstate.validate(st)
        st["changes"] = effects.diff(self.last, st) if self.last else {}
        self.last = st
        return st
