"""把经历变成人格：读 world/bus/objectives → 写 state.json（traits 生长）。
对齐 projectBEA 的 dreamer（self_facts / people / carry_over）。"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD") or _os.path.join(_os.environ.get("AQI_ROOT", "/opt/qqbot"), "mud"))
from aqi.core.paths import MUD, rt, INSTANCE
import os as _os, time as _time
_os.environ["TZ"] = "Asia/Shanghai"
try: _time.tzset()
except Exception: pass
import json, sys, time

sys.path.insert(0, MUD + "")
from aqi.social import people
from aqi.mind import objectives
from aqi.core import llmcfg
STATE = rt("state.json")

SYS = """你要给她写一份「这段时间的总结」，材料是她在游戏里和聊天里的真实经历。
输出 JSON：
{"title":"一句话概括这段时间（只能是主题，不写具体动作）",
 "chapter":"这一章的主题/地点，不写没证据的具体动作",
 "chapter_evidence":"chapter 依据的材料原文，必须逐字出现在材料里；没有就空",
 "recent":"3-4 句近况，用她的口吻，别写流水账",
 "mood":"此刻心境，8 个字以内",
 "self_facts":[{"text":"从这些经历里得出的、关于她自己的新认识","importance":0.0-1.0}],最多 2 条，没有就空数组
 "self_notes":["她自己想记住的一条自我提醒，最多 1 条，没有就空数组"],
 "focal":["最近反复出现的念头/主题，最多 3 条，每条 8 字以内"],
 "insights":[{"thought":"从这些事里想明白的一件事","evidence":"依据哪件事"}],
 "intents":["她接下来自己想做的事，1~2 条，要具体（想去看哪、想问谁、想试什么），没有就空数组"],
 "people":[{"name":"人名","fact":"对他的新认识，一句话"}],
 "card_delta":{"traits":[],"habits":[],"rules":[],"bonds":[],"chapter":""},
 "traits_final":["把「现在的性子」与本次新认识合并：意思相近或一条包含另一条的，只留更具体的一条；最多 6 条"],
 "values":["从这段经历看，她更看重什么（如好奇/谨慎/义气/自立/从容），最多 3 个"]}
要求：
- 区分：哪些是你亲身经历的（游戏里走到的、做到的），哪些是群里听来的；听说的事要标"听说"，不能当成自己走过的路
- 群里聊程序/插件/记忆修复/接入这些技术话题的，不是你的经历，不要写进 self_facts
- 你是阿栖，不是"别人游戏里的角色"；不要把自己说成程序或系统
- self_facts 必须是**从经历里推出来的**（比如"遇到饿会先去摘果子，不慌"），不要复述事件
- recent 只能复述材料里出现过的动作/地点；材料里没有的 fill/买/走/喝，绝不能写
- chapter/title 也只能用材料里出现过的地点/主题；chapter 必须给 chapter_evidence（材料原文），没有证据就留空
- recent 里不要出现"深夜/凌晨/清早"这类时间词，只写发生了什么
- 没有足够材料就留空，不要编"""

def llm(user, mx=600):
    return llmcfg.ask_system(SYS, user, temp=0.6, max_tokens=mx, module="reflect3", timeout=60,
                            profile="deep")

def _self_facts(d):
    """兼容旧格式（纯字符串）与新格式（{text, importance}）。"""
    out = []
    for it in ((d or {}).get("self_facts") or []):
        if isinstance(it, dict):
            t = str(it.get("text") or "").strip()
            try:
                imp = max(0.0, min(1.0, float(it.get("importance"))))
            except Exception:
                imp = 0.7
        else:
            t = str(it).strip()
            imp = 0.7
        if t:
            out.append((t, imp))
    return out


def gather():
    from aqi.core import runtime
    from aqi.game.result import status_word
    w = runtime.load("world", {})
    st = w.get("last_state", {})
    hn = st.get("hp_num") or {}
    lines = [f"位置：{st.get('location','未知')}；食物 {hn.get('food')}/300，饮水 {hn.get('water')}/300",
             f"背包：{','.join(st.get('inventory', [])) or '空'}"]
    log = w.get("log", [])[-12:]
    if log:
        lines.append("游戏里做的事：" + "；".join(f"{e.get('t')} {e.get('task')}({status_word(e)})" for e in log))
    _tr = w.get("last_command_results") or []
    if _tr:
        lines.append("可引用的动作（只能写这些）: " + "；".join(
            f"{r.get('cmd')}@{r.get('loc') or '?'}({status_word(r)})"
            + (f"|{str(r.get('raw') or '')[:80]}" if r.get("raw") else "")
            for r in _tr[-8:]))
    if w.get("last_out"):
        lines.append("最后回显：" + str(w.get("last_out"))[:300])
    qa = w.get("last_qa")
    if qa:
        lines.append("她自问自答：" + "；".join(f"{q}→{a}" for q, a in qa))
    try:
        bus = [json.loads(l) for l in open(rt("bus.jsonl"), encoding="utf-8")][-15:]
    except Exception:
        bus = []
    # 隐私过滤（private 不进反思材料）是安全边界，保留；
    # 但“这条是不是技术话题/算不算她的经历”交给 LLM（SYS 已明确），不再用词表替它筛。
    qq = [b for b in bus if not INSTANCE and b.get("source") == "qq"
          and b.get("visibility") != "private"]
    if qq:
        lines.append("聊天：" + "；".join(f"{b.get('who','')}:{b.get('text','')[:40]}" for b in qq[-6:]))
    try:
        from aqi.core import store as S
        evs = S.query("events", "最近 做了什么 说了什么", k=12, world="mud")
        if evs:
            lines.append("最近的记忆：" + "；".join(e["text"][:40] for e in evs[:8]))
    except Exception:
        pass
    try:
        from aqi.memory import skills
        rows = [r for r in skills._all() if r["ok"] > r["fail"]]
        if rows:
            lines.append("学会的做法：" + "；".join(r["cmd"] for r in rows[:5]))
    except Exception:
        pass
    try:
        from aqi.mind import card as _cr
        _tr = (_cr.load().get("grown") or {}).get("traits") or []
        if _tr:
            lines.append("现在的性子：" + "；".join(str(x) for x in _tr))
    except Exception:
        pass
    ob = objectives.load()[-5:]
    if ob:
        lines.append("她的目标：" + "；".join(f"{o['text']}({o['status']})" for o in ob))
    return "\n".join(lines)

def _persist_self(d, state):
    """只写自我模型（trait/focal），不把自由叙事 recent 写成 state 事实。

    M15/P0-4：`recent` 是 3-4 句叙事，不是逐命令事实；把它写进 store 的
    `self:state` 会被 recall 当经历，模型会把没发生的 fill 说成真的
    （9632「在酒铺把葫芦灌满」，raw 104314 却是 fill 失败）。
    参考 generative_agents：thought / event 分开，反思不能当 event。
    """
    from aqi.core import store as S
    _facts_main = _self_facts(d)
    for t, _imp in (_facts_main or [(x, 0.7) for x in (state.get("traits") or [])]):
        S.put("self", t, kind="trait", importance=_imp)
    for f in (state.get("focal") or []):
        S.put("self", f, kind="focal", importance=0.6)


def chapter_ok(chapter, evidence, material):
    """chapter 只能引用材料里逐字出现的证据；地点也必须在材料里出现。"""
    ch = str(chapter or "").strip()
    ev = str(evidence or "").strip()
    mat = str(material or "")
    if not ch or len(ev) < 6 or ev not in mat:
        return False
    # 保守防串房：chapter 点名的已知房间，必须也出现在材料里。
    try:
        from aqi.world import map as _wm
        rooms = [str(x) for x in ((_wm.load() or {}).get("rooms") or {}) if len(str(x)) >= 2]
        for room in rooms:
            if room in ch and room not in mat:
                return False
    except Exception:
        pass
    return True


def main():
    from aqi.core import runtime
    old = runtime.load("state", {})
    material = gather()
    out = llm(material)
    try:
        d = json.loads(out[out.find("{"):out.rfind("}") + 1])
    except Exception:
        print("反思解析失败，保留旧状态"); return
    if not d.get("recent"):
        print("反思为空，保留旧状态"); return
    from aqi.mind import card as _card0
    _tf = [str(x).strip() for x in (d.get("traits_final") or []) if str(x).strip()][:8]
    if _tf:
        _card0.set_traits(_tf)
    else:
        # 兼容旧输出：没有合并列表时才逐条追加
        for t in (old.get("traits") or []):
            if str(t).strip():
                _card0.add("traits", str(t))
        for t, _imp in _self_facts(d):
            _card0.add("traits", t)
    traits = list((_card0.load().get("grown") or {}).get("traits") or [])
    try:
        with open(rt("persona_history.jsonl"), "a", encoding="utf-8") as _h:
            _h.write(json.dumps({"ts": time.strftime("%Y-%m-%d %H:%M"), "old": old}, ensure_ascii=False) + "\n")
    except Exception:
        pass
    focal = [str(x)[:20] for x in (d.get("focal") or []) if str(x).strip()][:3]
    insights = [i for i in (d.get("insights") or []) if isinstance(i, dict) and i.get("thought")][:3]
    _chapter = str(d.get("chapter") or "").strip()
    _chapter_ev = str(d.get("chapter_evidence") or "").strip()
    _chapter_ok = chapter_ok(_chapter, _chapter_ev, material)
    state = {"recent": d["recent"], "mood": d.get("mood", ""),
             "chapter": _chapter[:16] if _chapter_ok else "",
             "chapter_evidence": _chapter_ev if _chapter_ok else "",
             "traits": traits[-8:], "title": d.get("title", ""),
             "focal": focal, "insights": insights,
             "updated": time.strftime("%Y-%m-%d %H:%M")}
    runtime.save("state", state)
    try:
        _persist_self(d, state)
    except Exception:
        pass
    try:
        from aqi.memory import selfmodel
        for n in (d.get("self_notes") or [])[:1]:
            if n: selfmodel.add(str(n)[:60], "我想改的地方")
        for ins in insights[:2]:
            t = str(ins.get("thought") or "").strip()
            if t: selfmodel.add(t[:60], "我想明白的事")
    except Exception:
        pass
    try:
        from aqi.mind import autonomy
        for it in (d.get("intents") or [])[:2]:
            if str(it).strip(): autonomy.add_intent(str(it)[:60])
        from aqi.mind import intentions as _I
        _I.prune(5)
    except Exception:
        pass
    try:
        from aqi.mind import card as _card
        _cd = dict(d.get("card_delta") or {})
        _cd.pop("chapter", None)  # 未验证的 chapter 不能借 card_delta 混进来
        _card.merge_delta(_cd)
        if _chapter_ok:
            _card.merge_delta({"chapter": _chapter})
        _card.sync_state()
        try:
            from aqi.mind import narrative as _nar
            _nar.update(_chapter if _chapter_ok else "", traits, insights,
                        values=d.get("values"))
        except Exception:
            pass
    except Exception:
        pass
    for p in d.get("people") or []:
        try: people.touch(p.get("name", ""), p.get("name", ""), trust=0.02, note=p.get("fact", "")[:60])
        except Exception: pass
    try:
        from aqi.social import group_memory as _gm, qq_mind as _qm
        _g = _qm.latest_group()
        if _g:
            _gm.refresh(_g)
    except Exception:
        pass
    print("已更新：", state["mood"], "| 新认识：", len(traits))

if __name__ == "__main__":
    main()
