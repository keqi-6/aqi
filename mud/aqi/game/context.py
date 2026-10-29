"""决策前上下文：路径记忆、注意力、知识提示、工作记忆。"""
import time

def build(st, world):
    try:
        from aqi.mind import worldmap
        pathmem = worldmap.summary(worldmap.load(), st.get("location") or "")
    except Exception:
        pathmem = ""
    try:
        b = (world.get("workspace") or {}).get("broadcast") or []
        world["attention"] = [{"想": x.get("text", ""), "权重": round(float(x.get("score") or 0), 2)} for x in b[:4]]
    except Exception:
        world["attention"] = []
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
    try:
        from aqi.mind import wm
        from aqi.memory import facade as _mf
        from aqi.social import affect
        cands = []
        aims = world.get("aims") or []
        if aims:
            cands.append({"kind": "aim", "text": "最要紧：" + aims[0]["aim"]})
        if world.get("jq_hint"):
            cands.append({"kind": "quest", "text": "任务提示：" + world["jq_hint"][:80], "rel": 0.9})
        if world.get("last_out"):
            cands.append({"kind": "recent", "text": "刚发生：" + world["last_out"][-160:], "ts": time.time()})
        cands.append({"kind": "affect", "text": "心情：" + affect.tone()})
        for k in (world.get("kb_hints") or [])[:3]:
            cands.append({"kind": "knowledge", "text": str(k)[:80], "rel": 0.7})
        try:
            qtext = " ".join([st.get("location") or "",
                              (aims[0]["aim"] if aims else ""),
                              str(world.get("jq_hint") or "")])
            _pack = _mf.context_pack(qtext, world="mud", k=10, budget_chars=800)
            _items = _pack.get("items") or []
            # 由 LLM 按处境选该想起哪几条；同处境 10 分钟内不重复调用
            _sig = f"{st.get('location')}|{qtext[:120]}"
            _now = time.time()
            _same = (world.get("recall_llm_sig") == _sig
                     and _now - float(world.get("recall_llm_at") or 0) < 600)
            if _same:
                _chosen = [{"text": t, "why": ""} for t in (world.get("recall_llm_items") or [])]
            else:
                from aqi.memory import recall_llm as _rl
                _chosen = _rl.select(qtext, _rl._situation(world, st), _items, k=4)
                world["recall_llm_sig"] = _sig
                world["recall_llm_at"] = _now
                world["recall_llm_items"] = [str(m.get("text") or "")[:80] for m in _chosen]
            for m in _chosen:
                cands.append({"kind": "memory", "text": m["text"][:60],
                              "ts": time.time(), "why": m.get("why", "")})
        except Exception:
            pass
        world["wm"] = wm.assemble(cands)
    except Exception:
        world["wm"] = []
    return pathmem
