"""主动开口：不是定时播报，是"想说话了才说"（对齐 BEA 的 SpontaneousPresence）。"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD") or _os.path.join(_os.environ.get("AQI_ROOT", "/opt/qqbot"), "mud"))
from aqi.core.paths import MUD
import time as _time
_os.environ["TZ"] = "Asia/Shanghai"
try: _time.tzset()
except Exception: pass
import json, time, urllib.request

OWNER = 1234567890
from aqi.core import llmcfg
WORLD = MUD + "/world.json"
STATE = MUD + "/state.json"

QUIET = (0, 7)          # 这段不打扰人
MIN_GAP = 3 * 3600      # 两次主动之间至少隔 3 小时

SYS = """你要以"阿栖"的身份，主动给柯祁发一条很短的消息（不是回复，是忽然想找他说话）。
给你你此刻的近况、心境、正在做的事。
要求：
- 1~2 句，短，像随手发的一条
- 可以说刚做了什么、看到什么、想到什么，或者单纯想问一句
- 不要提"记录""状态"，不要报流水账
- 只输出要说的话本身""".replace("{voice}", "")

def send(text):
    body = json.dumps({"user_id": OWNER, "message": text}, ensure_ascii=False).encode()
    req = urllib.request.Request("http://127.0.0.1:3000/send_private_msg", data=body,
        headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=15))

def _voice():
    try:
        from aqi.mind import card
        return card.register() + "。比如：" + card.examples()
    except Exception:
        return ""

def compose():
    st = {}
    try: st = json.load(open(STATE, encoding="utf-8"))
    except Exception: pass
    w = {}
    try: w = json.load(open(WORLD, encoding="utf-8"))
    except Exception: pass
    try:
        from aqi.mind import selfstate
        from aqi.social import qq_mind as _qm
        selfstate.tick(w, w.get("last_state") or {}, group=_qm.latest_group())
        _sb = selfstate.brief()
    except Exception:
        _sb = ""
    live = w.get("last_state", {})
    hn = live.get("hp_num", {})
    ctx = {"近况": st.get("recent", ""), "心境": st.get("mood", ""),
           "性格变化": st.get("traits", [])[-3:],
           "此刻在": live.get("location"), "身体": f"食物{hn.get('food')} 水{hn.get('water')}",
           "最近做的": [e.get("task") for e in w.get("log", [])[-4:]],
           "需求": w.get("drives", {}), "此刻": _sb, "说话风格": _voice()}
    return llmcfg.ask_system(SYS, json.dumps(ctx, ensure_ascii=False),
                             temp=0.9, max_tokens=120, module="spontaneous", timeout=45)

def main():
    from aqi.core import runtime
    w = runtime.load("world", {})
    h = time.localtime().tm_hour
    if QUIET[0] <= h < QUIET[1]:
        return "安静时段"
    _p = runtime.load("proactive", {}) or {}
    if time.time() - float(_p.get("ts") or 0) < MIN_GAP:
        return "还没到想说话的时候"
    try:
        from aqi.social import affect
        from aqi.social import affect
        if affect.current()["valence"] < -0.35:
            return "心情不太好，不想说话"
    except Exception:
        pass
    # 得有点事可讲：最近 3 小时有活动
    acts = [e for e in w.get("log", []) if e.get("ok")]
    if not acts:
        return "没什么可说的"
    try:
        text = compose()
    except Exception as e:
        return f"生成失败 {e}"
    from aqi.social import output as _out
    text = _out.prepare(text, group=False)
    if not text or len(text) < 4:
        return "空消息"
    try:
        from aqi.social import qq_policy as _qp
        _k = "private:" + str(OWNER)
        _ok, _why = _qp.allow(_k, proactive=True)
        if not _ok: return "私聊限流：" + _why
    except Exception as e:
        # 限流判断本身失败：不当作"可以发"，也不当作"已发"。
        return f"发送前检查失败：{type(e).__name__}: {e}"
    try:
        send(text)
    except Exception as e:
        # 发送失败就是失败。**绝不重发**：第一次可能已经到达服务器，
        # 重发会让她对同一个人说两遍同样的话（02 §3 三态：未知不改事实）。
        return f"发送失败：{type(e).__name__}: {e}"
    try:
        _qp.record(_k)
    except Exception:
        pass
    try:
        from aqi.core import driver as _driver
        if not _driver.held():
            runtime.update("proactive", lambda x: {**x, "ts": time.time()})
    except Exception:
        pass
    try:
        import bus
        bus.push("qq", "out", text)
    except Exception:
        pass
    return "已发送：" + text[:60]

if __name__ == "__main__":
    print(main())
