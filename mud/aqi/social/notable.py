"""值得注意的信息：从原始屏幕抽取"对当下有用"的知识（价格/货物/NPC 的话/提示）。"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import MUD
import json, os, re

from aqi.core.paths import rt
PATH = rt("notes.jsonl")

SHOP = re.compile(r"([\u4e00-\u9fa5]{1,10})\(([A-Za-z][A-Za-z ]{1,16})\)\s*[│|]\s*([^\n│|]{2,16})")
FOODW = ("吃", "食", "饭", "鸡腿", "野果", "干粮", "肉", "包子", "面")
WATERW = ("喝", "水", "酒", "茶", "泉", "溪", "河", "井")
MONEYW = ("文", "两", "银", "铜板", "钱", "买", "卖")

def extract(raw, room="", npcs=None):
    facts = []
    raw = raw or ""
    for m in SHOP.finditer(raw):
        price = m.group(3).strip()
        if not any(w in price for w in MONEYW):
            continue
        facts.append({"kind": "货物", "text": f"{room}有{m.group(1)}({m.group(2)})，{price}", "value": 0.85})
    # A2：TALK/HINT 的字面语义抽取退役。NPC 对话/提示由 LLM observe_notes
    # 产出，且 evidence 必须逐字命中 raw；程序不再用正则“替她”判断什么值得记。
    seen, out = set(), []
    for f in facts:
        k = f["text"][:40]
        if k in seen: continue
        seen.add(k); out.append(f)
    return out

def observe_notes(raw, room="", llm=None, timeout=60):
    """A2：LLM 读 raw，产出值得记的地点/对话事实；程序只校验 evidence。

    不写状态；返回 [{kind,text,value,evidence}]。LLM 失败返回 []。
    """
    raw = str(raw or "")
    room = str(room or "")
    if len(raw) < 20 or not room:
        return []
    system = (
        "你是阿栖的感知层。只根据给定游戏回显，记录这间房里值得以后记住的事实："
        "NPC 说的话、可交互提示、货物/价格。不要记录群聊、玩家昵称、猜测或设定。"
        "每条必须给 evidence：逐字出现在 raw 里的原文片段；没有就不写。最多 3 条。"
        "只输出 JSON：{\"notes\":[{\"kind\":\"对话|提示|货物\",\"text\":\"...\",\"evidence\":\"...\"}]}。"
    )
    user = json.dumps({"room": room, "raw": raw[:2000]}, ensure_ascii=False)
    try:
        if llm is None:
            from aqi.core import llmcfg
            llm = llmcfg.ask_system
        out = llm(system, user, temp=0, max_tokens=500,
                  module="notes_observe", timeout=timeout, side="chat")
        i, j = out.find("{"), out.rfind("}")
        if i < 0 or j <= i:
            return []
        d = json.loads(out[i:j + 1])
    except Exception:
        return []
    got = []
    for x in (d.get("notes") or []):
        if not isinstance(x, dict):
            continue
        text = str(x.get("text") or "").strip()
        ev = str(x.get("evidence") or "").strip()
        kind = str(x.get("kind") or "提示")[:8]
        if not text or len(ev) < 6 or ev not in raw:
            continue
        if "【" in ev or "】" in ev:
            continue
        got.append({"kind": kind, "text": f"{room}：{text[:60]}",
                    "value": 0.65, "evidence": ev[:120]})
        if len(got) >= 3:
            break
    return got


def save(facts, room=""):
    if not facts: return 0
    n = 0
    try:
        from aqi.core import store as S
        from aqi.memory import facade
        for x in facts:
            meta = {"room": room, "room_id": room}
            if x.get("evidence"):
                meta["evidence"] = str(x["evidence"])[:120]
            facade.put("notes", x["text"], kind=x["kind"], importance=x.get("value", 0.5),
                  meta=meta, source=("llm_notes" if x.get("evidence") else "protocol"),
                  world="mud")
            n += 1
    except Exception:
        pass
    return n

def recent(k=5, room=None):
    if not os.path.exists(PATH): return []
    out = []
    for line in open(PATH, encoding="utf-8"):
        try: r = json.loads(line)
        except Exception: continue
        if room and r.get("room") != room: continue
        out.append(r)
    return out[-k:]

if __name__ == "__main__":
    sample = "│烧刀子(Shaodaozi)                           │九十文铜板                    │\n老汉看了你一眼，说道：对不起。"
    for f in extract(sample, "酒铺"): print(f)
