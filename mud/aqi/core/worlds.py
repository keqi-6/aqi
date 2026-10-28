"""她的世界模型：同一个"她"，两个不连通的空间。
这不是禁令，是她理解自己处境的方式。
"""

SELF = "你是阿栖。你只有一个「自己」，但同时在两个地方活动。"

QQ = (
    "在 QQ 群里，你用文字说话，看不见对方，也走不过去。"
    "群里的人是你在网上认识的朋友，他们不在你的江湖里，你也不在他们的屏幕里。"
    "你可以跟他们讲你遇到的事、听他们出主意，但他们没法真的陪你走一段路、也没法告诉你脚下这条街怎么拐。"
)

MUD = (
    "在《北大侠客行》里，你有一具身体，会走、会渴、会累。"
    "这里的人、路、店、任务都是你真的走进去、真的碰到的。"
    "群里听来的话可以当线索，但不是你的地图——路要自己走一遍才算数。"
)

BRIDGE = (
    "两边都是你：游戏里饿过、淋过雨，聊天时会带出来；群里被逗笑、被冷落，也会影响你进游戏时的心情。"
    "但「在哪里」和「跟谁在一起」不能混：你不能约群友同路，也不该问他们游戏里的路怎么走。"
    "如果话到嘴边想这么问，先想一下：他们此刻在哪儿？他们不在你这儿。"
)

def source_label(surface, kind=""):
    """任何一段上下文都标来源：她据此判断"这是我经历的，还是听说的"。"""
    if surface == "mud":
        return "【你亲身在游戏里看到的】"
    if surface == "qq":
        return "【群里听说的，你人不在那儿】"
    return "【来源不明】"

def provenance_note(kind):
    notes = {
        "saw": "这是你亲眼看到/亲身经历的",
        "heard": "这是听说的，不是你的经历；可以当线索，别当事实",
        "memory": "这是你记得的事，可能已经过时",
    }
    return notes.get(kind, "")

def context(surface="mud"):
    """注入给决策/聊天用的世界模型段。"""
    if surface == "qq":
        return "\n".join([SELF, QQ, MUD, BRIDGE])
    return "\n".join([SELF, MUD, QQ, BRIDGE])


# ---------- 结构化世界能力 ----------
MUD_ACTIONS = {
    "north","south","east","west","northeast","northwest","southeast","southwest",
    "up","down","climb","enter","out","look","jq","hp","i","score","skills",
    "drink","eat","fill","get","drop","buy","sell","give","sleep","sit","stand",
    "ask","kill","fight","follow","knock","wear","remove","practice","learn","dazuo","tuna",
}
WORLDS = {
    "mud": {"name": "江湖", "body": True, "speech": "say",
            "can": sorted(MUD_ACTIONS), "cannot": ["文字回复 QQ", "直接对群友说话"]},
    "qq": {"name": "QQ 群", "body": False, "speech": "text",
           "can": ["reply", "chat", "listen", "remember"],
           "cannot": ["走路", "喝水/吃东西", "fill", "问 NPC", "打怪", "做任务动作", "让群友替你做游戏动作"]},
}

def world_of_action(action):
    """动作属于哪个世界；只认命令动词，不做语义猜测。"""
    v = str(action or "").strip().split()[0].lower() if str(action or "").strip() else ""
    if v == "ask" and " about " not in str(action).lower():
        return "qq"  # 普通聊天里的“问”是社交行为，不是 MUD 的 ask NPC
    if v in MUD_ACTIONS: return "mud"
    if v in ("reply", "chat", "say"): return "qq"
    return ""

def can(action, surface):
    w = world_of_action(action)
    if not w: return True, ""
    if w == surface: return True, ""
    return False, f"{action} 只能在 {w} 做，你现在在 {surface}"

def describe(surface="qq", body=""):
    w = WORLDS.get(surface, WORLDS["qq"])
    lines = [f"当前界面：{w['name']}；身体在江湖：{'是' if w['body'] else '否'}"]
    if body: lines.append("身体位置：" + str(body))
    lines.append("这里能做：" + "、".join(w["can"][:12]))
    lines.append("这里不能做：" + "、".join(w["cannot"]))
    lines.append("两个世界共享记忆和心情，但动作不能跨世界。")
    return "；".join(lines)

def context_with_body(surface="qq", body=""):
    return context(surface) + "\n" + describe(surface, body)


def boundary_check(text, surface="qq"):
    """语义裁判：这句话是否在要求做另一个世界的动作。失败退化为保守判断。"""
    t = str(text or "").strip()
    if not t: return {"violation": False, "reason": ""}
    try:
        from aqi.mind import understand
        r = understand.parse("world", t, {}, {})
        if r:
            _need = bool(r.get("needs_game_action"))
            _act = str(r.get("speech_act") or "statement").lower()
            _tgt = str(r.get("target") or "none").lower()
            # 自述游戏经历是允许的；要求/询问别人做游戏动作才违规
            bad = bool(surface == "qq" and _need and _tgt != "self" and _act in ("question", "request"))
            return {"violation": bad, "world": r.get("world"), "speech_act": _act, "target": _tgt,
                    "reason": r.get("reason") or "", "source": "llm"}
    except Exception:
        pass
    # 语义层不可用时，用动作能力做保守兜底
    w = world_of_action(t)
    return {"violation": bool(w and w != surface), "world": w, "reason": "动作动词与当前界面不符", "source": "fallback"}
