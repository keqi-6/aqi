"""记忆判断：由 LLM 决定这一段经历值不值得记、记住什么、多重要。

程序只做：给材料、校验格式、去重、落库。不再用固定 importance/流水账代替判断。
一手对照：人类不会把每一步操作都写进日记；记住的是去处、人、办法、教训、承诺。
"""
import json

SYS = """你在帮她回忆刚才这一段经历。只根据给出的材料，不要编。
输出 JSON：
{"remember":[{"text":"一句第一人称的短记忆","kind":"event|action|lesson|person","importance":0.0-1.0,"why":"为什么值得记"}],
 "skip":"如果都不值得记，一句话为什么"}
最多 3 条。只留以后真的会用上的：去处、人、办法、教训、承诺。
流水账、"走了几步"、"用了什么命令"不要。没有值得记的就 {"remember":[]}。"""

KINDS = ("event", "action", "lesson", "person")


def _materials(results, loc, allout):
    lines = []
    for r in (results or [])[:6]:
        if not isinstance(r, dict):
            continue
        cmd = str(r.get("cmd") or "")[:40]
        state = "成功" if r.get("ok") else ("未知" if not r.get("known") else "失败")
        lines.append(f"{cmd} -> {state}")
    out = str(allout or "")[-600:]
    return ("地点：" + str(loc or "未知") + "\n命令：" + ("；".join(lines) or "无")
            + "\n回显：\n" + out)


def reflect_turn(world, results, loc="", allout="", llm=None):
    """返回写入的条目；LLM 不可用/格式坏返回 None，不写任何东西。"""
    if llm is None:
        from aqi.core import llmcfg
        llm = llmcfg.ask_system
    text = _materials(results, loc, allout)
    if len(text.strip()) < 20:
        return None
    try:
        out = llm(SYS, text, temp=0.4, max_tokens=400, module="memory_judge")
    except Exception:
        return None
    try:
        d = json.loads(str(out)[str(out).find("{"):str(out).rfind("}") + 1])
    except Exception:
        return None
    items = d.get("remember")
    if not isinstance(items, list):
        return None
    from aqi.core import store as S
    wrote = []
    for it in items:
        if len(wrote) >= 3:
            break
        if not isinstance(it, dict):
            continue
        t = " ".join(str(it.get("text") or "").split())
        if not (4 <= len(t) <= 120):
            continue
        try:
            imp = max(0.0, min(1.0, float(it.get("importance"))))
        except Exception:
            imp = 0.5
        kind = str(it.get("kind") or "event")
        if kind not in KINDS:
            kind = "event"
        meta = {"why": str(it.get("why") or "")[:80], "loc": str(loc or "")[:40],
                "judge": "llm"}
        i = S.put("events", t, kind=kind, meta=meta, source="llm.judge",
                  importance=imp, world="mud")
        if i:
            wrote.append({"id": i, "text": t, "importance": imp, "kind": kind})
    return wrote or []
