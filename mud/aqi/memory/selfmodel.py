"""她的自我：读自己（L1）与写自己（L2）。
self.md 是她自己的本子，只写关于她自己的认识；改动进 git，可回滚。
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import MUD
import os

from aqi.core.paths import rt
PATH = rt("self.md")
MAX_CHARS = 2400

HEADER = "# 我自己的本子\n\n（这是阿栖自己写的。她说得对就留着，说错了她会自己划掉。）\n"

SECTIONS = ["我怎么说话", "我喜欢什么", "我想改的地方", "关于我这个人"]

def load():
    if not os.path.exists(PATH):
        open(PATH, "w", encoding="utf-8").write(HEADER)
        return HEADER
    return open(PATH, encoding="utf-8").read()

def lines():
    return [l.strip() for l in load().splitlines() if l.strip().startswith("- ")]

def add(text, section="关于我这个人"):
    text = " ".join(str(text).split())[:120]
    if len(text) < 4: return None
    d = load()
    if text in d:
        return None
    lines = d.rstrip().splitlines()
    header = f"## {section}"
    if header not in lines:
        lines += ["", header]
        idx = len(lines) - 1
    else:
        idx = lines.index(header)
    # 插到该章节的最后一条之后
    ins = idx + 1
    while ins < len(lines) and lines[ins].strip().startswith("- "):
        ins += 1
    lines.insert(ins, f"- {text}")
    d = "\n".join(lines) + "\n"
    if len(d) > MAX_CHARS:
        d = d[-MAX_CHARS:]
        d = HEADER + "\n" + d
    open(PATH, "w", encoding="utf-8").write(d)
    try:
        from aqi.core import store as S
        from aqi.memory import facade
        facade.put("self", text, kind="note", meta={"section": section}, importance=0.7)
    except Exception:
        pass
    return text

def report(world=None, state=None):
    """L1：给她一份"我现在是什么样"的自述。"""
    out = []
    try:
        st = state or {}
        out.append(f"心境：{st.get('mood','')}")
        if st.get("recent"): out.append(f"近况：{st['recent'][:100]}")
        if st.get("traits"): out.append("长出来的性子：" + "；".join(st["traits"][-3:]))
    except Exception: pass
    try:
        w = world or {}
        live = w.get("last_state", {})
        if live.get("location"): out.append(f"此刻在：{live['location']}")
        hn = live.get("hp_num", {})
        if hn.get("food") is not None: out.append(f"身体：食物 {hn.get('food')}/300，水 {hn.get('water')}/300")
        if w.get("skills") or w.get("last_state"):
            pass
    except Exception: pass
    try:
        from aqi.memory import skills as _sk
        sk = {r["cmd"]: r for r in _sk._all()}
        out.append(f"学会的做法：{len(sk)} 条")
    except Exception: pass
    notes = lines()
    if notes: out.append("我写下的：" + "；".join(n[2:] for n in notes[-4:]))
    return "\n".join(out)
