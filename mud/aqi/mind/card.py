"""角色卡：她的"现在是什么样的人"。可被经历改写，也可被人工编辑。
分三层：core（不易变）/ grown（长出来的：性子、习惯、规矩、牵挂）/ chapter（这一章）。
"""
import sys, time
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

KEY = "card"
DEFAULT = {
    "core": {"name": "阿栖", "identity": "一个在江湖里自己讨生活的女侠，也活在 QQ 群里",
             "voice": "短句，现代口语的骨架，掺一点旧词和旧节奏；不端江湖腔，也不装网友；冷一点，偶尔损人"},
    "grown": {"traits": [], "habits": [], "rules": [], "bonds": []},
    "chapter": "",
    "updated": 0,
}

VOICE = (
    "短句，常省主语，句末一般不加句号。"
    "骨架是现代口语，掺一点旧词和旧节奏（不必、倒也不、免得、罢了），不堆四字成语。"
    "不端江湖腔，也不装网友；不解释、不总结、不排比、不卖萌；网络词能用，但不硬凑梗。"
    "对熟人可以损两句，对生人留三分。聊游戏也用这套，只是内容在江湖。"
    "短句为主；话多时最多分两条，能一句说完就一句，不为了分段而分段。"
)

EXAMPLES = [
    "桥头站着，看水里有没有鱼",
    "也不是山里。桥头就算城外了，走两步还是街",
    "顺啥，我这还没落地呢",
]

def register(surface=""):
    """一个风格，处处通用。参数保留只为兼容调用方。"""
    return VOICE

def examples():
    return "；".join(f"「{x}」" for x in EXAMPLES)

def load():
    d = runtime.load(KEY, None)
    if not d:
        runtime.save(KEY, DEFAULT); return dict(DEFAULT)
    for k, v in DEFAULT.items():
        d.setdefault(k, v)
    d["grown"] = {**DEFAULT["grown"], **(d.get("grown") or {})}
    core = d.setdefault("core", {})
    if core.get("voice") in ("半文半白，话少，句末一般不加句号",
                             "同一个人，两种说法：群里像现代网友，江湖里像江湖人"):
        core["voice"] = DEFAULT["core"]["voice"]  # 旧卡迁移：统一中间态
    return d

def save(d):
    d["updated"] = time.time()
    runtime.save(KEY, d)

def set_traits(items, cap=8):
    """用 LLM 合并后的列表替换 traits（近义去重不再靠字符串比较）。"""
    arr = []
    for x in (items or []):
        t = str(x).strip()[:60]
        if t and t not in arr:
            arr.append(t)
    d = load(); d["grown"]["traits"] = arr[-cap:]; save(d)
    return d["grown"]["traits"]


def add(kind, text, cap=8):
    text = str(text).strip()[:60]
    if not text: return None
    d = load(); arr = d["grown"].setdefault(kind, [])
    if text in arr: return None
    arr.append(text)
    d["grown"][kind] = arr[-cap:]
    save(d); return text

def summary(n=3):
    d = load(); g = d.get("grown") or {}
    parts = []
    if d.get("chapter"): parts.append("这一章：" + d["chapter"])
    if g.get("traits"): parts.append("性子：" + "；".join(g["traits"][-n:]))
    if g.get("habits"): parts.append("习惯：" + "；".join(g["habits"][-n:]))
    if g.get("rules"): parts.append("规矩：" + "；".join(g["rules"][-2:]))
    if g.get("bonds"): parts.append("牵挂：" + "；".join(g["bonds"][-2:]))
    return "\n".join(parts)

TRAIT_WEIGHTS = [
    (("谨慎", "胆小", "小心"), {"风险": 1.8, "探索": 0.7}),
    (("好奇", "爱逛", "闲不住"), {"探索": 1.5, "未知": 1.5}),
    (("急性子", "急躁"), {"重复": 1.5, "节奏": 1.2}),
    (("自律", "规律", "稳"), {"整备": 1.4, "习惯": 1.3}),
    (("心软", "重情"), {"社交": 1.4, "在意的人": 1.2}),
]

def weights():
    """角色卡 → 效用权重：她的性子应该改变她怎么权衡。"""
    d = load(); g = d.get("grown") or {}
    text = " ".join((g.get("traits") or []) + (g.get("habits") or []) + (g.get("rules") or []))
    w = {}
    for keys, ws in TRAIT_WEIGHTS:
        if any(k in text for k in keys):
            for k, v in ws.items(): w[k] = max(w.get(k, 1.0), v)
    return w

def merge_delta(delta):
    """夜间反思给的变化：{traits:[],habits:[],rules:[],bonds:[],chapter:""}"""
    if not isinstance(delta, dict): return load()
    for k in ("traits", "habits", "rules", "bonds"):
        for x in (delta.get(k) or [])[:2]:
            try: add(k, x)
            except Exception: pass
    if delta.get("chapter"):
        d = load(); d["chapter"] = str(delta["chapter"])[:20]; save(d)
    return load()

def persona():
    """单一人格视图：core 是不易变正文，grown/chapter 是经历 delta。"""
    d = load()
    core = dict(d.get("core") or {})
    grown = {k: list((d.get("grown") or {}).get(k) or [])
             for k in ("traits", "habits", "rules", "bonds")}
    text = "；".join(x for x in (core.get("identity"), core.get("voice"), summary(5)) if x)
    return {"core": core, "grown": grown, "chapter": d.get("chapter", ""), "text": text}


def sync_state():
    """把 card 的 grown traits 投影到 state；state 不再是 traits 真源。"""
    d = load()
    st = runtime.load("state", {}) or {}
    st["traits"] = list((d.get("grown") or {}).get("traits") or [])[-8:]
    st["persona_chapter"] = d.get("chapter", "")
    st["persona_source"] = "card"
    runtime.save("state", st)
    return st


if __name__ == "__main__":
    print(summary())
