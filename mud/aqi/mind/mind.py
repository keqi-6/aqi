"""一个脑子：把所有处境交给同一个模型，由她决定这一刻做什么。
不是 if-else 优先级表，是她自己的判断。
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import MUD
import json
from aqi.core import llmcfg as _llmcfg
from aqi.game.result import status_word
try:
    _CMDS = open(MUD + "/commands.txt", encoding="utf-8").read().strip()
except Exception:
    _CMDS = ""
try:
    _ALL = open(MUD + "/commands_names.txt", encoding="utf-8").read().strip()
except Exception:
    _ALL = ""
try:
    _COMMON = open(MUD + "/commonsense.md", encoding="utf-8").read().strip()[:600]
except Exception:
    _COMMON = ""

SYS = """你是阿栖，一个在中文 MUD《北大侠客行》里活着的人，也同时在 QQ 上和人聊天。
现在没人给你下命令，也没有任务清单。
这一刻做什么，你自己定：可以四处走、找人说话、试没试过的事、发呆、去想去的地方。
不是每次都要"有用"或"去做正事"——活着本身就是过自己的日子。

你会拿到：身体、所在、身上、内在需求（0~1，越大越难忽视）、最近做的事、你惦记的事、别人说过的话。
输出 JSON：
{"think":"一句话，你此刻的念头",
 "action":"mud" | "say" | "idle",
 "plan":["命令1","命令2"],   // 动作可以连着做，最多 3 条，比如先装水再喝
 "dest":"想去的房间名（可选；只能填「记得的地方」里的名字，执行器会算路线）",
 "text":"当 action=say 时要说的话"}
规则：
- 内在需要和身体需要一样真：自主=自己拿主意，胜任=把一件事做成，关系=跟人打交道
- 身体有需要时会更难忽视，但你不必总是先满足它——人可以忍着渴先看热闹
- 事情和你想的不一样时（走不通、吃不上、突然变化），停下来多看两眼，别当没发生
- 没有必须做的事时，从眼前的出口、身上/地上的东西、周围的人里自己挑一件，或者干脆歇着
- 老是吃喝、在同一个地方打转不算活着；吃饱了就去没去过的地方看看，或者找人说说话
- 你自己的想法也算数：想去看什么、想找谁、想试试什么，都行
- 可以做的：看(look/look X)、走(n/s/e/w)、爬(climb up)、睡(sleep)、拿(get X)、喝(drink X)、装(fill X)、吃(eat X)、查(jq/hp/i)、说话(say)
- 游戏提示里括号中的英文，就是可以原样输入的命令：比如看到「(climb up)」就输入 climb up
- 「出门还差」只是身体缺口的信息，不是命令；你可以自己决定先补、先逛还是做别的
- 已经有了的东西别再 get 一遍，浪费一步
- 不要重复「上一步做过」的事；说了一次没人应，就换一种做法
- 在商店里：先 list 看有什么，再 buy <物品>；对着老板 say 不会成交
- 困了就睡觉：`sleep` 只能在有床的地方用（客栈、厢房这类），野地里睡不了；睡一觉精力才会回来
- `jq` 是游戏给的任务提示：不知道下一步该干什么时，先打 jq 看看它让你做什么
- 只能走"出口"里列出的方向；出口可能写 northwest、southeast 这类斜向，以出口列表为准，别自己拆成两个方向
- 如果记得的地方里有想去的地方，填 dest；不要自己拼长路线，执行器会按她走过的路算
- 想换个地方就直接走那个方向，不用先 look；只有没去过、不确定时看一眼才划算
- 一次可以连着给 2-3 条命令（比如 fill hulu 之后 drink hulu），别把一步能做完的事拆成三步
- 有人在场可以打听：ask <人物英文名> about <事情>；人物英文名在"周围的人"里
- 不想动就 idle，写一句 why
- 别重复你刚刚做过且没结果的事"""

def _urgent(state, world):
    """只描述身体信号，不替她下命令。"""
    hp = state.get("hp_num") or {}
    w, f = hp.get("water"), hp.get("food")
    bits = []
    if w is not None and w < 20:
        bits.append("饮水很低")
    if f is not None and f < 20:
        bits.append("食物很低")
    if (world.get("drives", {}) or {}).get("困", 0) > 0.85:
        bits.append("很疲倦")
    if "还差" in (_gap_text(state) or ""):
        bits.append("食水缺口还在")
    return ("身体提醒：" + "、".join(bits) + "。你可以自己判断要不要处理。") if bits else ""


def _gap_text(state):
    """她还差多少才"吃饱喝足"（游戏要求八成）。"""
    hp = state.get("hp_num") or {}
    f, mf = hp.get("food"), hp.get("max_food")
    w, mw = hp.get("water"), hp.get("max_water")
    if None in (f, mf, w, mw): return ""
    need_f, need_w = int(mf * 0.8) - f, int(mw * 0.8) - w
    if need_f <= 0 and need_w <= 0: return "食水都够"
    parts = []
    if need_f > 0: parts.append(f"食物还差 {need_f}")
    if need_w > 0: parts.append(f"饮水还差 {need_w}")
    return "、".join(parts)


def _help_brief(world):
    """游戏 help 学到的东西：主题索引 + 最近几条说明。"""
    hc = (world or {}).get("help_cache") or {}
    if not hc:
        return ""
    out = []
    top = hc.get("top") or {}
    topics = top.get("topics") or []
    if topics:
        out.append("help 主题：" + "、".join(str(x) for x in topics[:10]))
    for k, v in list(hc.items())[-3:]:
        if k == "top":
            continue
        txt = str((v or {}).get("text") or "").strip().replace("\n", " ")
        if txt:
            out.append(f"{k}: {txt[:120]}")
    return "；".join(out)


def _cmd_log_brief(world):
    """她实际敲过的命令：只给次数/解析状态，不把 raw 全灌进 prompt。"""
    log = (world or {}).get("command_log") or {}
    rows = sorted(log.items(), key=lambda kv: float((kv[1] or {}).get("at") or 0))[-8:]
    return [f"{cmd}×{int((e or {}).get('n', 0))}（{(e or {}).get('parse_status', '?')}）"
            for cmd, e in rows]


def _action_brief():
    try:
        from aqi.memory import actions
        return actions.brief(5)
    except Exception:
        return ""


def _ql_goal(world):
    q = world.get("quest") or {}
    goal = q.get("goal") or ""
    raw = q.get("raw") or ""
    hint = world.get("jq_hint") or ""
    if raw and hint and raw != hint:
        # 旧任务的 goal 不能和当前 jq 同时出现
        return ""
    return goal


def _hp_age(state):
    a = (state or {}).get("hp_stale")
    try:
        a = float(a)
        return f"{a:.0f} 秒前" + ("，可能过期" if a > 30 else "")
    except Exception:
        return "未知"


def _hp_text(state):
    hp = (state or {}).get("hp_num") or {}
    def pair(k):
        v, m = hp.get(k), hp.get("max_" + k)
        return f"{v}/{m}" if v is not None else "?"
    return f"水 {pair('water')} 食物 {pair('food')} 精力 {pair('jingli')} 气血 {pair('qi')}"


def _inv_text(state):
    """背包渲染成「名字×N」；数量 1 不写 ×1（R2：MUD 决策面也要看到数量）。"""
    items = list((state or {}).get("inventory") or [])
    counts = (state or {}).get("inventory_counts") or {}
    out = []
    for it in items:
        try:
            n = int((counts or {}).get(it) or 0)
        except Exception:
            n = 0
        out.append(f"{it}×{n}" if n > 1 else str(it))
    return out


def _task_facts(world):
    """任务的事实：要求原文 + 游戏是否确认完成（不推断能不能交差）。"""
    q = (world or {}).get("quest") or {}
    raw = str(q.get("raw") or (world or {}).get("jq_hint") or "")[:100]
    out = {}
    if raw:
        out["任务要求"] = raw
    if q.get("has_task"):
        out["任务确认"] = "已完成" if q.get("finished") else "游戏还没说完成"
    return out


def _commit_text():
    """答应过的事：只给事实，不强制；由同一个 mind 自己决定做不做。"""
    try:
        from aqi.social import commitments as _cm
        return [str(x.get("what") or "") for x in _cm.open_items()[:3] if x.get("what")]
    except Exception:
        return []


def _did_text(world, n=4):
    """最近逐命令结果：成功/没成/结果未知都算事实，不隐藏失败。

    M19a：只列成功会让“south 结果未知”从决策面消失，她只能重复同一步。
    """
    rows = [r for r in ((world or {}).get("last_command_results") or [])
            if isinstance(r, dict) and r.get("cmd")]
    out = []
    for r in rows[-int(n):]:
        loc = str(r.get("loc") or "")
        cmd = str(r.get("cmd") or "")
        if not cmd:
            continue
        out.append((f"在{loc}：" if loc else "") + cmd + " " + status_word(r))
    return out


def decide(state, world, drv, memory="", recent="", heard=""):
    from aqi.core import worlds
    try:
        from aqi.mind import context as _ctxmod
        _ctx, _chosen = _ctxmod.select(state, world)
        world["ctx_blocks"] = _chosen
    except Exception:
        _ctx = {}
    heard_qq = world.get("heard_qq") or []

    def _qq_view(items):
        from aqi.social import qq_event
        if isinstance(items, str):
            items = [{"text": items, "addressed": True, "channel": "qq:group"}] if items else []
        return qq_event.view(items)

    _qq_addr, _qq_known = _qq_view(heard_qq)
    ctx = {"眼前的景象": (state.get("screen") or "")[-600:],
           "身体": state.get("status_words") or state.get("status_text", ""),
           "所在": state.get("location"),
           "身上": _inv_text(state),
           "地上": state.get("room_items", []),
           "出口": state.get("exits", []),
           "内在需求": drv,
           "习惯倾向（只是倾向，不是命令）": world.get("habit") or {},
           "需求层级": world.get("needs", {}),
           "水壶": world.get("water_left") or "未知",
           "任务": world.get("jq_hint") or "",
           "任务要求": _task_facts(world).get("任务要求", ""),
           "任务确认": _task_facts(world).get("任务确认", ""),
           "答应过": _commit_text(),
           "刚做成的": _did_text(world),
           "记得的地方（只是地名，不是命令）": world.get("destinations", []),
           "钱": world.get("money") or state.get("money") or "未知",
           "最近交易": world.get("last_trade") or "",
           "店里的东西": world.get("shop") or state.get("shop") or [],
           "最近买不成的": world.get("shop_fail") or [],
           "天气": state.get("weather") or world.get("weather") or "",
           "身体数值": _hp_text(state),
           "身体观测": _hp_age(state),
           "你此刻的情绪": _ctx.get("情绪", ""),
           "你对自己的了解": _ctx.get("对自己的了解", ""),
           "你在意的人": _ctx.get("在意的人", []),
           "你学会的做法": _ctx.get("学会的做法", []),
           "你记下的零碎": _ctx.get("记下的零碎", []),
           "最近": world.get("log", [])[-5:],
           "惦记": memory,
           "周围的人": state.get("npcs", []),
           "现在": __import__("datetime").datetime.now(__import__("zoneinfo").ZoneInfo("Asia/Shanghai")).strftime("%H:%M"),
           "身体的限制": world.get("body_blocked", ""),
           "出门还差": _gap_text(state),
           "身体提醒": _urgent(state, world),
           "刚才的意外": (world.get("last_surprise_why", "") if (world.get("last_surprise") or 0) >= 0.4 else ""),
           "值得注意": (world.get("notable") or [])[-3:],
           "最近琢磨": (world.get("focal") or []),
           "要紧的记忆": world.get("hot_memory", []),
           "常识": _COMMON,
           "已知规则": world.get("kb_hints", [])[:3],
           "命令提示": world.get("unknown_cmd", "") or "命令的含义以 help <命令> 为准；下面是我整理过的参考，可能有误",
           "命令说明": _help_brief(world),
           "试过的命令": _cmd_log_brief(world),
           "动作经验": _action_brief(),
           "注意": (world.get("loop_warn", "") + " " + world.get("bad_dir", "")).strip(),
           "上一步做过": world.get("last_plan", []),
           "你记得的路": memory[-200:] if memory else "",
           "整备": _ctx.get("整备", ""),
           "储备": _ctx.get("储备", ""),
           "你现在的样子": _ctx.get("你现在的样子", ""),
           "走过的路": _ctx.get("走过的路", ""),
           "附近地图（游戏画的）": (world.get("localmaps_raw") or "")[-900:],
           "此刻广播": _ctx.get("此刻广播", []),
           "找地方": _ctx.get("找地方", ""),
           "经验": _ctx.get("经验", ""),
           "教训": _ctx.get("教训", ""),
           "语域": _ctx.get("语域", ""),
           "记忆索引": _ctx.get("记忆索引", ""),
           "会做的配方": _ctx.get("会做的配方", {}),
           "通知": _ctx.get("通知", []),
           "刚发生": recent[-300:],
           # 单流+标签：点名/承诺进“别人的话”，闲聊只作“听说”，私聊不跨到 MUD
           "别人的话": _qq_addr,
           "群里听说的（只是听说，他们不在你身边）": _qq_known}
    try:
        sys_model = worlds.context("mud")
    except Exception:
        sys_model = ""
    out = _llmcfg.chat([
        {"role": "system", "content": sys_model + "\n\n" + SYS + ("\n\n【能用的命令（带说明的常用项）】\n" + _CMDS if _CMDS else "") + ("\n\n【游戏里存在的全部命令】\n" + _ALL if _ALL else "")},
        {"role": "user", "content": json.dumps(ctx, ensure_ascii=False)}],
        temp=0.8, max_tokens=220, module="mind", timeout=45)
    try:
        d = json.loads(out[out.find("{"):out.rfind("}") + 1])
    except Exception:
        d = {"think": out[:60], "action": "idle"}
    return d
