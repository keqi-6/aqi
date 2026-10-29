"""QQ 只读 ContextPack：状态锚点/群前情。

只读 selfstate / group_memory；不写记忆、不改输出。persona_live 不再自己拼这两块。
"""

def _age_text(age_s):
    if age_s is None:
        return "未知"
    try:
        a = float(age_s)
    except Exception:
        return "未知"
    if a < 5:
        return "刚刚"
    if a < 120:
        return f"{int(a)}秒前"
    return f"{max(1, int(a / 60))}分钟前"


def game_anchor(live_s="", fresh=True, seen="", age_s=None):
    """游戏位置/任务提示/刚做；非 fresh 时明确“未知（最后看到）”。"""
    try:
        from aqi.mind import selfstate as _ss
        m = _ss.now() or {}
    except Exception:
        m = {}
    if fresh:
        # fresh 的观测优先于 selfstate 的旧总结
        where = str(seen or m.get("where") or "未知")
    else:
        where = f"未知（最后看到：{seen or '未知'}，{_age_text(age_s)}）"
    return ("【状态锚点】游戏位置=" + where +
            "；任务提示=" + str(m.get("task_hint") or "无") +
            "；刚做=" + str(m.get("last_action") or "无") +
            "。只有 fresh 的游戏位置才算现在；旧总结/聊天里的旧话不能覆盖。")


def person_view(uid, key="", name="", text=""):
    """关于这个人的会话视图；text 非空时显式写 chat_summary（副作用只在这里）。"""
    summary, facts, familiarity = "", [], 0.0
    try:
        from aqi.social import chat_summary
        if text:
            chat_summary.add(uid, name, text, key=key)
        summary = chat_summary.get(uid, key) or ""
    except Exception:
        pass
    try:
        from aqi.social import people
        facts = list(people.facts_for(uid, key=key) or [])
        familiarity = float((people.get(uid) or {}).get("familiarity") or 0)
    except Exception:
        pass
    return {"summary": summary, "facts": facts[:3], "familiarity": familiarity}


def workspace_view(text="", addressed=False):
    """QQ 焦点：显式 offer 到 qq 通道，再返回 brief。"""
    try:
        from aqi.mind import workspace
        workspace.offer("qq", text or "群里有人说话",
                        1.0 if addressed else 0.45, "qq")
        return workspace.brief() or ""
    except Exception:
        return ""


def other_view(who=""):
    """他对你的态度视图（只读 mindreading）。"""
    try:
        from aqi.social import mindreading
        m = mindreading.model(who) or {}
        return {"model": m, "brief": mindreading.brief(who) or ""}
    except Exception:
        return {"model": {}, "brief": ""}


def practice_view(message="", addressed=False, group_id="", other=None):
    """这一轮的做法：choose 读 + 非安静时 note_pending 显式写。"""
    try:
        from aqi.social import practices, affect
        from aqi.mind import selfstate
        qm = str((selfstate.load() or {}).get("qq") or "")
        valence = 0.0
        try:
            valence = float((affect.current() or {}).get("valence") or 0)
        except Exception:
            pass
        text = str(message or "")
        mv = practices.choose(text, addressed=bool(addressed), other=other or {},
                              valence=valence,
                              has_question=any(k in text for k in ("？", "?", "吗", "怎么", "为什么")),
                              group_mood=("轻松" if "轻松" in qm else ""))
        if mv.get("move") and mv["move"] != "安静":
            practices.note_pending(mv["move"], group_id)
        return mv
    except Exception:
        return {"move": "安静", "why": ""}


def recent_game_view(n=3):
    try:
        from aqi.mind import selfstate
        return list(selfstate.recent_game(int(n)) or [])
    except Exception:
        return []


def card_view():
    try:
        from aqi.mind import card
        return {"register": card.register() or "",
                "summary": card.summary(2) or "",
                "examples": card.examples() or ""}
    except Exception:
        return {"register": "", "summary": "", "examples": ""}


def style_view(n=2):
    try:
        from aqi.social import style
        return style.block(int(n)) or ""
    except Exception:
        return ""


def memory_latest(world="mud", n=1):
    try:
        from aqi.memory import memories
        return list(memories.latest(world=world, n=int(n)) or [])
    except Exception:
        return []


def group_note(group_id):
    if not group_id:
        return ""
    try:
        from aqi.social import group_memory
        b = group_memory.get(group_id)
        if b and b.get("summary"):
            return "【群里的前情】" + str(b["summary"])[:120]
    except Exception:
        pass
    return ""
