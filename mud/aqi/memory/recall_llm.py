"""召回判断：程序只给宽候选，由 LLM 按此刻处境选“该想起哪几条”。

之前 `store.query` 用固定权重（rel/向量/激活/importance）决定召回，
等于程序替她决定“现在该想起什么”。人类是按处境挑相关的记忆，不是按公式。
"""
import json

SYS = """你在帮她回忆。给你她此刻的处境和一批候选记忆。
挑出此刻真的用得上的 0~5 条，按重要程度排列。
只选和当前需要/地点/任务/眼前的人直接相关的；过时的、重复的、技术/修复话题不要。
输出 JSON：{"use":[候选编号...],"why":"一句话说明为什么选这些"}
不要编新内容，只能从候选里选。"""


def _situation(world, state):
    st = state or {}
    w = world or {}
    aims = w.get("aims") or []
    hp = st.get("hp_num") or {}
    return ("地点：" + str(st.get("location") or "未知")
            + "；水 " + str(hp.get("water")) + "，食物 " + str(hp.get("food"))
            + "；惦记：" + "、".join(str(a.get("aim") or "") for a in aims[:2])
            + "；任务：" + str(w.get("jq_hint") or "无")[:60]
            + "；刚做：" + str(w.get("last_out") or "")[-120:])


def select(query, situation, candidates, k=5, llm=None):
    """返回选中的候选（保持原对象）；LLM 不可用/格式坏时回退前 k 条。"""
    cands = [c for c in (candidates or []) if str(c.get("text") or "").strip()]
    if not cands:
        return []
    if llm is None:
        from aqi.core import llmcfg
        llm = llmcfg.ask_system
    lines = [f"[{i}] {str(c.get('text') or '')[:80]}" for i, c in enumerate(cands)]
    user = ("处境：\n" + str(situation or "") + "\n问题：" + str(query or "")
            + "\n候选：\n" + "\n".join(lines))
    try:
        out = llm(SYS, user, temp=0.2, max_tokens=200, module="recall_llm")
    except Exception:
        return cands[:k]
    try:
        d = json.loads(str(out)[str(out).find("{"):str(out).rfind("}") + 1])
    except Exception:
        return cands[:k]
    use = d.get("use")
    if not isinstance(use, list):
        return cands[:k]
    picked, seen = [], set()
    for x in use:
        try:
            i = int(x)
        except Exception:
            continue
        if 0 <= i < len(cands) and i not in seen:
            seen.add(i)
            picked.append(cands[i])
        if len(picked) >= k:
            break
    return picked
