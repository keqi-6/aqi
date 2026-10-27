"""她的身体：MUD 世界的接口层。
原则：**无损** —— 原始屏幕永远保留，解析只是附加视图。
上层（drives/mind/wm）只依赖这里的方法，不再碰日志格式。
"""
import json, os, re, time

import capture
import parse as gparse
import effects
import canon
import state as gstate

LOG = "/tmp/mud_session.log"
IN = "/tmp/mud_in.txt"
STATE = "/opt/qqbot/mud/world.json"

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
    def __init__(self):
        self._n = 0
        self.last = {}

    # ---------- 动作 ----------
    def act(self, cmd, timeout=12, settle=0.0):
        """唯一收口：所有命令先归一化，再发；返回原始回显。"""
        cmd = canon.canon(cmd)
        if not cmd:
            return {"cmd": "", "raw": "", "ts": time.time(), "skipped": True}
        pos = _mark()
        with open(IN, "a", encoding="utf-8") as f:
            f.write(cmd + "\n")
        raw = _wait_prompt(pos, timeout)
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
        hp_raw, hp_p = self.hp()
        inv_raw, inv_p = ("", [])
        if full:
            inv_raw, inv_p = self.inventory()

        st = {}
        st.update(look_p)
        st["location"] = st.get("room")
        st.update(hp_p)
        if inv_p: st["inventory"] = inv_p
        st["hp_num"] = {k: v for k, v in hp_p.items()
                        if k in ("food","max_food","water","max_water","qi","max_qi","eff_qi","jing","jingli","max_jingli")}
        st["room_items"] = st.get("items") or []
        st["screen"] = look_raw[-600:]
        st["raw"] = look_raw + "\n" + hp_raw + ("\n" + inv_raw if inv_raw else "")
        st = gstate.validate(st)
        st["changes"] = effects.diff(self.last, st) if self.last else {}
        self.last = st
        return st
