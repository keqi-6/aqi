"""决策前上下文：路径记忆、知识提示。

只产出真有下游的东西：pathmem 交给 turn，kb_hints 进 mind 的「已知规则」。
曾经还往 world 里写 attention / wm，两者都没有读者，已删（见 ADR-002）。
"""

def build(st, world):
    try:
        from aqi.mind import worldmap
        pathmem = worldmap.summary(worldmap.load(), st.get("location") or "")
    except Exception:
        pathmem = ""
    try:
        from aqi.core.num import num
        from aqi.memory import knowledge
        hp = st.get("hp_num") or {}
        need = []
        if num(hp, "water") < 30:
            need.append("装水 水源 河边 溪水")
        if num(hp, "food") < 30:
            need.append("找吃的 野果 食物")
        if (world.get("drives") or {}).get("困", 0) > 0.8:
            need.append("睡觉 客栈 厢房")
        q = " ".join([st.get("location") or "", world.get("body_blocked") or ""] + need + ["商店 出门"])
        world["kb_hints"] = [k["text"][:80] for k in knowledge.search(q)[:3]]
    except Exception:
        world["kb_hints"] = []
    return pathmem
