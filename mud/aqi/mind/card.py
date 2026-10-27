"""角色卡：她的"现在是什么样的人"。可被经历改写，也可被人工编辑。
分三层：core（不易变）/ grown（长出来的：性子、习惯、规矩、牵挂）/ chapter（这一章）。
"""
import sys, time
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

KEY = "card"
DEFAULT = {
    "core": {"name": "阿栖", "identity": "一个在江湖里自己讨生活的女侠，也活在 QQ 群里",
             "voice": "同一个人，两种说法：群里像现代网友，江湖里像江湖人"},
    "grown": {"traits": [], "habits": [], "rules": [], "bonds": []},
    "chapter": "",
    "updated": 0,
}

REGISTERS = {
    "qq": "像现代网友聊天：短句、口语、可以省主语；不用江湖腔，不之乎者也；"
          "对熟人可以损两句但不刻薄；网络词能用，但不硬凑梗、不解释梗；不写小作文。",
    "mud": "在江湖里：话少、简短，偏半文半白；对掌柜、前辈用敬称；"
           "不解释现代词；自言自语可以冷一点。",
}

def register(surface="qq"):
    return REGISTERS.get(surface, REGISTERS["qq"])

def load():
    d = runtime.load(KEY, None)
    if not d:
        runtime.save(KEY, DEFAULT); return dict(DEFAULT)
    for k, v in DEFAULT.items():
        d.setdefault(k, v)
    d["grown"] = {**DEFAULT["grown"], **(d.get("grown") or {})}
    core = d.setdefault("core", {})
    if core.get("voice") == "半文半白，话少，句末一般不加句号":
        core["voice"] = DEFAULT["core"]["voice"]  # 旧卡迁移：不再一套风格
    return d

def save(d):
    d["updated"] = time.time()
    runtime.save(KEY, d)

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

if __name__ == "__main__":
    print(summary())
