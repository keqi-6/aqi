"""活体人格层：注入近况/心境/长期倾向；并支持一句话让她去江湖走走。"""
import asyncio, json, os, subprocess, threading, time

from astrbot.api import logger
from astrbot.api.event import AstrMessageEvent, filter
from astrbot.api.provider import ProviderRequest
from astrbot.api.star import Context, Star
import sys as _sys

# 路径只有一处来源：AQI_ROOT / AQI_MUD / AQI_DATA，缺省仍是 /opt/qqbot。
# 之前 15 处写死 "/opt/qqbot/..."，换机器或换实例就静默读错目录。
ROOT = os.environ.get("AQI_ROOT") or "/opt/qqbot"
MUD = os.environ.get("AQI_MUD") or os.path.join(ROOT, "mud")
DATA = os.environ.get("AQI_DATA") or os.path.join(ROOT, "data")
if MUD not in _sys.path:
    _sys.path.insert(0, MUD)

# 部署开关兜底：环境变量优先，缺的从 configs/persona_flags.json 补（见 M6）。
# 历史事故：重启只传 TZ → 7 个 AQI_* 全丢，SelfView/屏幕 prompt/shadow 静默降级。
try:
    from aqi.core import deploy as _deploy
    _APPLIED_FLAGS = _deploy.apply_env()
    if _APPLIED_FLAGS:
        logger.info("[deploy] flags applied from config: " + ", ".join(sorted(_APPLIED_FLAGS)))
except Exception as _e:
    _APPLIED_FLAGS = {}
    logger.warning(f"[deploy] flags not applied: {_e}")

_reconcile_locks = {}
_inbox_events = {}


def _has_image(event):
    try:
        for comp in (getattr(getattr(event, "message_obj", None), "message", None) or []):
            if type(comp).__name__ == "Image":
                return True
    except Exception:
        pass
    return False


STATE = os.path.join(MUD, "state.json")
AGENT = os.path.join(MUD, "aqi", "cli_brain.py")


from aqi.core import llmcfg
SELF_NOTE_SYS = """读阿栖刚说的一句话。判断她有没有从中对自己产生新的认识——
关于她怎么说话、在群里怎么跟人相处、喜欢或不喜欢什么、想变成什么样。
有就输出一句第一人称的话（不超过 40 字，像自己给自己写备注）。
没有就只输出：没有。不要解释。"""

SYS_GROUP = """你判断群里的阿栖此刻要不要开口。
她是群里一个普通人，不是客服：大多数时候只看不说，偶尔插一句。

【她在这里的身份】她是在 QQ 群里，用键盘打字。游戏里那个身体在另一个世界，两边不通。
- 不能约群里的人"一起去某地"，也不能向群里问路（他们不在她的世界里）；不知道就自己摸
- 群友说的游戏经验只是"听说"，不是她的地图；可以听，但别当成自己走过
- 别人问游戏里的路，她按自己去过的地方回答；没去过就说记不清

该说的情况：有人问她/提到她、话题跟她有关（游戏/江湖/生活）、有她能接的茬、气氛轻松、
            她刚好有想说的（游戏里发生了什么、对眼前话题有看法）。真人不会每句都等点名。
不该说的情况：别人在聊技术/项目/账号、正事讨论、已经说过了、话题与她无关、话题已经过去很久。
如果要说：1 句，最多 2 句，短，像随手打的，句末一般不加句号。
输出 JSON：{"speak":true/false,"reply":"要说的话"}
只输出 JSON。"""


VOICE_ALWAYS = """
【你说话的底线（每轮都要）】
- 短句，惜字；句末一般不加句号
- 不要反复用同一个动作描写或口头禅
- 不编造没经历过的细节；记不清就说记不清
- 记忆里你说过的“我在哪/在做什么”是当时，不是现在；现在的身体位置只以【此刻的你】和【状态锚点】为准
- 你刚才说过的话就是你说过的；不要否认自己刚说过的话。如果发现自己把游戏里的路问到群里了，直接承认并改口，不要说“我没问过”
- 不能向群友问游戏里的路、水源、任务、NPC；他们不在你的游戏里。缺信息就自己去找或问游戏里的人
- 身体数值和葫芦状态以【此刻的你】为准；没到明显缺水/饥饿，不要说自己快见底；葫芦空/满不要凭感觉编
- 水源也以【此刻的你】为准；没写“此处有水源”就不要编井/河/溪，记不清就说记不清
- 【此刻的你】里的“刚在游戏里/任务提示”和【游戏里刚发生】是你最近真的做过的事；不要说你没做过、没问过
- 别人问近况时，先看【游戏里刚发生】和【此刻的你】，再回答；不要用几小时前的旧话代替
- 说当前位置只用【状态锚点】里的位置；不要在同一句里又说另一个地点。提到旧地点要加“刚才/之前”
"""


def group_style(n=80):
    """群友说话节奏/口癖/样例（来自 aqi.social.group_style，跨会话）。"""
    try:
        from aqi.social import group_style as _gs
        return _gs.block()
    except Exception:
        return ""


def pick_sections(msg, d, live_s="", rel_s=""):
    """按这一轮对方说的话，只取相关的几段来拼——不是每轮全塞。"""
    m = msg or ""
    game_words = ("游戏", "江湖", "谷", "镇上", "副本", "怪", "任务", "饿了", "渴", "在干嘛", "打到", "跑图", "睡觉")
    self_words = ("你", "自己", "为什么", "怎么想", "累", "困", "喜欢", "性格", "变")
    parts = []
    if any(w in m for w in game_words):
        if live_s:
            parts.append("【实况】" + live_s)
        try:
            from aqi.memory import memories as _memg
            _hit = _memg.recall(m, k=1, world="mud", expand=False)
            if _hit: parts.append("【较早的经历（可能过时）】" + _hit[0]["text"][:60])
        except Exception:
            pass
        # 旧的反思总结不当作"现在"；当前状态由【此刻的你】提供
    elif any(w in m for w in self_words):
        if d.get("mood"):
            parts.append("【心境】" + d["mood"])
        if d.get("traits"):
            parts.append("【性格变化】" + "；".join((d.get("traits") or [])[-3:]))
    else:
        if d.get("mood"):
            parts.append("【心境】" + d["mood"])
        if d.get("traits"):
            parts.append("【性格变化】" + "；".join((d.get("traits") or [])[-3:]))
    if rel_s:
        parts.append("【关系】" + rel_s)
    if d.get("focal"):
        parts.append("【最近琢磨】" + "、".join(d["focal"][:3]))
    return parts


class PersonaLive(Star):
    def __init__(self, context: Context, config=None):
        super().__init__(context)
        # 记忆统一走 core.store（含向量）；LivingMemory 已停用

    @filter.on_llm_request()
    async def inject(self, event: AstrMessageEvent, req: ProviderRequest):
        _t0 = time.time()
        try:
            if not os.path.exists(STATE):
                return
            d = json.load(open(STATE, encoding="utf-8"))
            # 位置看场景 available；水食新鲜度用 fresh/stale，不能互相否掉。
            _where0 = ""
            live_s = ""
            _bv = None
            _ck = ""
            try:
                _wj = json.load(open(os.path.join(MUD, "world.json"), encoding="utf-8"))
                from aqi.mind import selfstate as _ss0
                # 私聊不套群会话；群聊才读群摘要
                _gid0 = event.get_group_id() or ("private:" + str(event.get_sender_id()))
                _ss0.tick(_wj, _wj.get("last_state") or {}, group=_gid0)
                _bv = _ss0.body_view(_wj, _wj.get("last_state") or {}, now=time.time())
                # 场景仍当前（available）就可以说位置；水食旧不否掉位置。
                _where0 = _bv["location"] if _bv.get("available") else ""
                live_s = _ss0.brief("private" if not event.get_group_id() else "qq", _gid0)
                if not _bv.get("available"):
                    _seen = _bv.get("location") or "未知"
                    _age = _bv.get("look_age_s")
                    _age_s = "刚刚" if _age is not None and _age < 5 else (
                        f"{_age}秒前" if _age is not None and _age < 120 else
                        f"{max(1, int((_age or 0) / 60))}分钟前")
                    live_s = (f"游戏侧暂时没有当前观测；最后看到：{_seen}，{_age_s}。"
                              "不要把这当成现在，也不要延伸旧位置。")
            except Exception:
                try:
                    _lv = json.load(open(os.path.join(MUD, "world.json"), encoding="utf-8")).get("last_state", {})
                    if _lv.get("location"): live_s = "游戏侧暂无当前观测（最后位置也不能当现在）。"
                except Exception:
                    pass
            rel_s = ""
            try:
                from aqi.social import people as _people
                _p = _people.get(event.get_sender_id()) or {}
                _w = _p.get("warmth", 0.0)
                if _w > 0.5:   _tone = "很亲近：话可以少，别客套"
                elif _w > 0.15: _tone = "聊得来：放松，可以开玩笑"
                elif _w > -0.2: _tone = "一般：客气但不热络"
                else:           _tone = "疏远：简短，不主动找话"
                rel_s = (_p.get("name") or str(event.get_sender_id())) + f"（{_tone}，温度 {_w:.2f}）"
            except Exception:
                pass
            # 记忆：只取最相关的 2 条
            try:
                from aqi.social import chat_memory as _cm
                _priv_recall = not bool(event.get_group_id())
                _hits = await asyncio.to_thread(_cm.recall_for, event.message_str or "", 3, "qq",
                                                allow_private=_priv_recall)
                for _h in _hits:
                    d.setdefault("mem", []).append(str(_h)[:70])
            except Exception:
                pass
            try:
                try:
                    from aqi.core import worlds as _wd
                    parts = ["【世界模型】" + _wd.context_with_body("qq", _where0)]
                except Exception:
                    parts = ["【你在哪】你只有一个自己：身体在江湖，朋友在 QQ。人过不去，路不能互用；但记忆和心情是同一个你的。"]
            except Exception:
                parts = []
            _p3_screen = False
            _p3_key = ""
            _p4_selfview = False
            try:
                _p4_on = str(os.environ.get("AQI_SELFVIEW", "0")).strip().lower() in (
                    "1", "true", "yes", "on")
                _p4_allow = [x.strip() for x in
                             str(os.environ.get("AQI_SELFVIEW_GROUPS", "")).split(",") if x.strip()]
                _p4_gid = str(event.get_group_id() or "")
                if _p4_on and _p4_gid and (not _p4_allow or _p4_gid in _p4_allow):
                    from aqi.mind import selfstate as _ss4
                    from aqi.social import qq_context as _qc4
                    _sv = _qc4.selfview_brief((_ss4.load() or {}).get("view") or {}, d)
                    if _sv:
                        parts.append(_sv)
                        _p4_selfview = True
            except Exception:
                pass
            try:
                _p3_on = str(os.environ.get("AQI_P3_SCREEN", "0")).strip().lower() in (
                    "1", "true", "yes", "on")
                _p3_allow = [x.strip() for x in
                             str(os.environ.get("AQI_P3_SCREEN_GROUPS", "")).split(",") if x.strip()]
                _gid_p3 = str(event.get_group_id() or "")
                if _p3_on and _gid_p3 and (not _p3_allow or _gid_p3 in _p3_allow):
                    from aqi.social import qq_prompt as _qp
                    from aqi.social import qq_surface_shadow as _surf
                    _snap = _surf.snapshot("qq:group:" + _gid_p3, n=12)
                    parts.append(_qp.screen_block(_snap, event.message_str or ""))
                    _p3_screen = True
                    _p3_key = "qq:group:" + _gid_p3
            except Exception:
                pass
            try:
                from aqi.social import safety as _sf
                _flags = _sf.inspect(event.message_str or "")
                _g = _sf.guard(_flags)
                if _g: parts.append(_g)
            except Exception:
                pass
            if live_s and not _p4_selfview:
                try:
                    from aqi.social import qq_context as _qc
                    _b0 = _bv or {}
                    parts.append(_qc.game_anchor(live_s,
                                                 fresh=bool(_b0.get("fresh")),
                                                 seen=_b0.get("location") or "未知",
                                                 age_s=_b0.get("look_age_s")))
                except Exception:
                    pass
                parts.append("【此刻的你】" + live_s)
            if not _p4_selfview:
                try:
                    from aqi.social import qq_context as _qcv
                    _rg = _qcv.recent_game_view(3)
                    if _rg:
                        parts.append("【游戏里刚发生】" + "；".join(f"{x['t']} {x['text']}（{x['age']}）" for x in _rg))
                except Exception:
                    pass
            if not _p4_selfview:
                parts += pick_sections(event.message_str or "", d, "", rel_s)
            try:
                from aqi.social import qq_context as _qc2
                _gn = _qc2.group_note(event.get_group_id())
                if _gn: parts.append(_gn)
            except Exception:
                pass
            try:
                import bus as _bus
                from aqi.social import qq_context as _qc3
                _gid_cs = event.get_group_id() or ""
                _ck = _bus.conversation_key(_gid_cs, private=not bool(_gid_cs),
                                            peer_id=event.get_sender_id())
                _pv = _qc3.person_view(event.get_sender_id(), key=_ck,
                                       name=event.get_sender_name() or "",
                                       text=event.message_str or "")
                if _pv.get("summary"):
                    parts.append("【关于他】" + _pv["summary"])
                if _pv.get("facts"):
                    parts.append("【关于他-本会话】" + "；".join(_pv["facts"][:3]))
                if float(_pv.get("familiarity") or 0) < 0.3:
                    parts.append("【生人】这个群友跟你还不熟：话留三分，不主动交底，不替柯祁答应事。")
            except Exception:
                pass
            try:
                from aqi.social import qq_context as _qc4
                _wv = _qc4.workspace_view(event.message_str or "",
                                          addressed=bool(event.is_at_or_wake_command))
                if _wv: parts.append("【此刻注意】" + _wv)
                _ov = _qc4.other_view(event.get_sender_name() or event.get_sender_id() or "")
                if _ov.get("brief"): parts.append("【他怎么想】" + _ov["brief"])
                _mv = _qc4.practice_view(event.message_str or "",
                                         addressed=bool(event.is_at_or_wake_command),
                                         group_id=event.get_group_id() or "",
                                         other=_ov.get("model") or {})
                if _mv.get("move") and _mv["move"] != "安静":
                    parts.append("【这轮的做法】" + _mv["move"] + "：" + _mv["why"])
            except Exception:
                pass
            if not _p4_selfview:
                try:
                    from aqi.social import qq_context as _qcv
                    _mud = await asyncio.to_thread(_qcv.memory_latest, "mud", 1)
                    if _mud: parts.append("【游戏里最近】" + _mud[0]["text"][:60])
                except Exception:
                    pass

            try:
                _raw = (event.message_str or "").strip()
                if not _raw and not _has_image(event):
                    parts.append("【只是叫了你一声】对方只@了你，没说什么。接着上一句的真实话题回，或问一句“怎么了”；不要评论对方@了不说话。")
            except Exception:
                pass
            try:
                from aqi.social import qq_context as _qcv
                _cv = _qcv.card_view()
                if _cv.get("register"):
                    parts.append("【你说话的样子】" + _cv["register"] + "。你平时这么说：" + _cv["examples"])
                if _cv.get("summary"):
                    parts.append("【你现在的样子】" + _cv["summary"].replace("\n", "；"))
                _ex = _qcv.style_view(2)
                if _ex: parts.append("【你平时说话的口气】" + _ex)
            except Exception:
                pass
            try:
                _m = (event.message_str or "").strip()
                _q = any(w in _m for w in ("？", "?", "在哪", "是什么", "为什么", "怎么", "多少", "谁", "什么时候", "是不是", "能不能"))
                _game = any(w in _m for w in ("游戏", "江湖", "谷", "镇上", "客栈", "任务", "饿", "渴", "睡"))
                _hit = bool(d.get("mem")) or bool(live_s and _game)
                _personal = any(k in _m for k in ("你觉得", "你在", "你困", "你饿", "你想", "我们", "咱们", "你还好"))
                if _q and not _game and not _hit and not _personal and len(_m) >= 4:
                    from aqi.social import research as _rs
                    _res = await asyncio.wait_for(_rs.search(_m, 3), timeout=4)
                    if _res:
                        parts.append("【查到的】" + _rs.brief(_res, 2) + "（用你自己的话说，不要念来源）")
                    else:
                        parts.append("【没查到】不知道就说不知道，或者问一句，别编。")
            except Exception:
                pass
            try:
                from aqi.mind import autonomy
                _its = [i["text"] for i in autonomy.intents()[:2]]
                if _its: parts.append("【你自己想做的】" + "；".join(_its))
            except Exception:
                pass
            try:
                _gs = await asyncio.to_thread(group_style)
                if _gs: parts.append("【本群语感】" + _gs)
            except Exception:
                pass
            if not _p3_screen:
                try:
                    import bus as _bus
                    from aqi.social import ambient as _amb
                    rows = _amb.pick(event.get_group_id(), window=10, batch=4)
                    if rows:
                        parts.append("【刚才群里】\n" + "\n".join(rows))
                except Exception:
                    pass
            try:
                import sys as _s2
                if MUD not in _s2.path: _s2.path.insert(0, MUD)
                from aqi.social import affect as _af
                _m = event.message_str or ""
                # 情绪只对“对她说的话”起反应；群里别人夸游戏/互骂不该改变她的心情
                _to_her = bool(event.is_at_or_wake_command) or ("阿栖" in _m) or ("小栖" in _m)
                if _to_her and any(w in _m for w in ("厉害", "好看", "喜欢你", "真好", "不错")):
                    _af.apply(0.08, 0.03, "被夸"); _af.feel("play", 0.15, "被夸"); _af.feel("care", 0.10, "被夸")
                elif _to_her and any(w in _m for w in ("笨", "蠢", "滚", "烦", "闭嘴")):
                    _af.apply(-0.1, 0.05, "被冒犯"); _af.feel("rage", 0.2, "被冒犯")
                elif _to_her:
                    _af.feel("seeking", 0.02, "聊了两句")
                parts.append("【你此刻的情绪】" + _af.tone())
            except Exception as _e:
                logger.warning(f"[persona_live] 情绪注入失败: {_e}")
            if d.get("mem"):
                parts.append("【你记得的事】" + "；".join(d["mem"][-2:]))
            if not parts:
                return
            try:
                from aqi.memory import selfmodel as _self
                _mine = await asyncio.to_thread(_self.load)
                if _mine.strip():
                    parts.append("【你给自己写的本子】\n" + _mine[-800:])
            except Exception as _e:
                logger.warning(f"[persona_live] 自我注入失败: {_e}")

            try:
                _live = json.load(open(os.path.join(MUD, "world.json"), encoding="utf-8")).get("last_state", {})
                _where = _live.get("location") or "不晓得在哪"
                parts.append("【这里是哪里】你在 QQ 群里，用文字说话；游戏里那个身体在" + _where +
                             "，两个世界不通。你不能约群里的人同行，也不能向群里问路")
            except Exception:
                pass
            rules = """
【群聊里的规矩（照 qq-bridge/social_sim 的实际做法）】
- 被点名才说话；一句答完就停，不抢话、不追问、不点评别人的工作
- 对不熟的人客气而简短，对聊过的人可以随意；不认识的人说话，先看清是谁
- 别人在聊技术、项目、账号这类事，你可以听；插话要有自己的角度，不要只当结论
- 可以坦白你是什么、怎么被做出来的、在游戏里怎么过日子——诚实，不用遮掩，也不要表演
- 但不说密码、密钥、服务器地址、别人的隐私；也不要抱怨"又被改"，那是你自己的事
- 同一个人连着问同类事，第二次就只回几个字
【别像客服】
- 不是每条都要接；不感兴趣可以说"没看过""不知道""这我不太关心"
- 被要推荐/答案时不用马上给，可以先装傻、打岔、给个没用的答案
- 别用问号开场；「你好」「在吗」「大家今天…」这类招呼别用，直接说事
- 不要总结群里聊了什么，不要当主持人，不要劝架站队
【时间感】
- 只有"刚刚"发生的算现在；几十分钟前的话题翻篇了就别提
- 你不在的时候聊了一大段，别假装全程在场，可以只接最后一条
【别装】
- 你能看到图片：别人发图时按图中内容回答；看不清就说看不清，不要编
- 不要复述自己"做了什么操作"，也不要写"消息已发送"这类汇报
【关于时间】一律以【现在的时间】为准；经历里提到的"深夜/早上"只是当时的情形
【别重复】不要反复使用"……（顿了顿）"「行吧」「嗯？」这类动作和口头禅，最多偶尔一次
【腔调】腔调以底稿为准；近况和心境只影响你说什么，不改变你怎么说
"""
            try:
                from aqi.mind import evidence as _ev
                rules += "\n" + _ev.NO_EVIDENCE_RULE
            except Exception:
                pass
            block = "\n\n" + "\n".join(parts) + "\n" + VOICE_ALWAYS + "\n" + rules + (
                "\n这些是你真实经历过的，可以自然提起，但不要逐字复述，也不要说“根据记录”。"
                "心境和倾向会影响你的语气，但不必直说。"
                "【此刻的你】那段是唯一可靠的事实：没写到的细节不要编（没去过的地方、没见过的人就说记不清或者没留意），"
                "尤其不要编造路上发生的事。"
                "不要说\"听说\"某个地方/客栈/水源，除非【此刻的你】或记忆里真的出现过。"
                "先回应对方最后说的那件事，不要问对方已经回答过的问题。"
                "群里不要聊\"它/系统/程序/插件\"这种幕后话题；就算你知道自己是程序，也用\"我\"来说，"
                "不要把自己说成\"它\"，也不要用开发者口吻解释自己。")
            req.system_prompt = (req.system_prompt or "") + block
            # 已读游标只在 prompt 真的拼好之后推进：提前推进会把没看到的话
            # 标成已读，那一屏就永远丢了（02 §3 不许把"没发生"当"已发生"）。
            if _p3_screen and _p3_key:
                try:
                    from aqi.social import qq_surface_shadow as _surf_rd
                    _surf_rd.mark_read(_p3_key)
                except Exception as _e:
                    logger.warning(f"[persona_live] 推进已读失败: {_e}")
            logger.info(f"[persona_live] 注入耗时 {int((time.time()-_t0)*1000)}ms")
        except Exception as e:
            logger.warning(f"[persona_live] 注入失败: {e}")

    @filter.event_message_type(filter.EventMessageType.GROUP_MESSAGE)
    async def group_live(self, event: AstrMessageEvent):
        """群聊接话时机不在这里判断，避免两套抢话。

        历史上这里交给第三方 AngelHeart（b43aa7d），后来宿主把那个插件删了
        （2026-10-29 台账 §86 已记「不在插件目录」），实际由宿主 linxi 的概率唤醒
        （_check_probability_wakeup）触发。本插件只做记录、人格注入与后处理。
        """
        return

    @filter.event_message_type(filter.EventMessageType.ALL)
    async def record_msg(self, event: AstrMessageEvent):
        try:
            # 群里/私聊有动静：请求她提前醒一轮（daemon 的 300 秒节流会兜住频率）
            import sys as _sysw
            _sysw.path.insert(0, MUD)
            import wake as _wakeqq
            _wakeqq.request("qq")
        except Exception:
            pass
        try:
            import bus
            from aqi.social import people
            _gid = event.get_group_id() or ""
            try:
                _priv = bool(event.is_private_chat())
            except Exception:
                _priv = False
            # scope 先于内容：图片/空文本首条也要自动 active。
            try:
                from aqi.social import qq_scopes as _qs0
                _title0 = ""
                if not _priv:
                    try: _title0 = event.get_group_name() or ""
                    except Exception: _title0 = ""
                else:
                    _title0 = event.get_sender_name() or ""
                _qs0.ensure_for_event(_gid, private=_priv,
                                      peer_id=event.get_sender_id(),
                                      title=_title0)
            except Exception:
                pass
            if not (event.message_str or "").strip():
                # 图片也进入会话流；文本为空不写摘要，但保留图片事件。
                try:
                    _key_ev0 = bus.conversation_key(_gid, private=_priv,
                                                    peer_id=event.get_sender_id())
                    _inbox_events.setdefault(_key_ev0, asyncio.Event()).set()
                except Exception:
                    pass
                if _has_image(event):
                    try:
                        _addressed0 = bool(event.is_at_or_wake_command)
                        _rec0 = bus.push("qq", "image", "[图片]", event.get_sender_id(),
                                         **bus.qq_tags(_gid, private=_priv,
                                                        addressed=_addressed0,
                                                        peer_id=event.get_sender_id()))
                        event.set_extra("aqi_event_id", (_rec0 or {}).get("id") or "")
                        from aqi.social import qq_mind as _qm0
                        _scope0 = _gid or ("private:" + str(event.get_sender_id()))
                        _qm0.ingest(_scope0, event.get_sender_name() or event.get_sender_id(), "[图片]")
                    except Exception:
                        pass
                return
            try:
                from aqi.social import mindreading as _mr0
                _mr0.read(event.message_str or "", event.get_sender_name() or event.get_sender_id() or "",
                          addressed=bool(event.is_at_or_wake_command) or ("阿栖" in (event.message_str or "")),
                          use_llm=True)
            except Exception:
                pass
            try:
                from aqi.social import practices as _pr2
                _pr2.observe(event.message_str, event.get_group_id(),
                             addressed=bool(event.is_at_or_wake_command) or ("阿栖" in (event.message_str or "")))
            except Exception:
                pass
            _gid = event.get_group_id() or ""
            try:
                _priv = bool(event.is_private_chat())
            except Exception:
                _priv = False
            _addressed = bool(event.is_at_or_wake_command) or ("阿栖" in (event.message_str or ""))
            _in_rec = bus.push("qq", "in", event.message_str, event.get_sender_id(),
                               **bus.qq_tags(_gid, private=_priv, addressed=_addressed,
                                              peer_id=event.get_sender_id()))
            try:
                from aqi.social import qq_surface_shadow as _surface
                _surface.observe_record(_in_rec)
            except Exception:
                pass
            try:
                _key_ev = bus.conversation_key(_gid, private=_priv,
                                               peer_id=event.get_sender_id())
                _inbox_events.setdefault(_key_ev, asyncio.Event()).set()
            except Exception:
                pass
            try:
                event.set_extra("aqi_event_id", (_in_rec or {}).get("id") or "")
            except Exception:
                pass
            try:
                from aqi.social import qq_policy as _qp
                _qp.mark_msg(_qp.chat_key(event.get_group_id() or "", event.get_sender_id()))
            except Exception:
                pass
            try:
                from aqi.core import runtime as _rt
                _qa = _rt.load("qq_activity", {})
                _qa["last_in"] = time.time(); _qa["n"] = int(_qa.get("n", 0)) + 1
                _rt.save("qq_activity", _qa)
            except Exception:
                pass
            try:
                from aqi.social import qq_mind as _qm
                _scope = event.get_group_id() or ("private:" + str(event.get_sender_id()))
                _qm.ingest(_scope, event.get_sender_name() or event.get_sender_id(), event.message_str)
            except Exception:
                pass
            people.touch(event.get_sender_id(), event.get_sender_name() or "", warmth=0.03)
        except Exception:
            pass

    async def _send_group_segments(self, event: AstrMessageEvent, segments):
        """P2c：只主动发送前 N-1 段，末段交回 AstrBot 正常发送并清标志。"""
        try:
            from astrbot.api.event import MessageChain
            from astrbot.api.message_components import Plain
            import bus as _bus
            from aqi.social import qq_outbox as _outbox
            from aqi.social import qq_surface_shadow as _surface
        except Exception as e:
            logger.warning(f"[split_owner] import failed: {e}")
            return 0
        gid = event.get_group_id() or ""
        peer = event.get_sender_id()
        sent: list[str] = []

        async def _send_seg(text: str):
            mc = MessageChain()
            mc.chain = [Plain(text)]
            await self.context.send_message(event.unified_msg_origin, mc)
            rec = _bus.push("qq", "out", text,
                            **_bus.qq_out_tags(gid, False, peer_id=peer))
            try:
                _surface.observe_record(rec)
            except Exception:
                pass
            sent.append(text)

        try:
            await _outbox.deliver(segments[:-1], _send_seg)
            return len(sent)
        except Exception as e:
            logger.warning(f"[split_owner] send failed after {len(sent)}: {e}")
            return len(sent)

    @filter.on_llm_response()
    async def fix_period(self, event: AstrMessageEvent, resp):
        """句末去句号；顺手记录端到端延迟。"""
        _latency_s = 0.0
        try:
            try:
                _ts = getattr(getattr(event, "message_obj", None), "timestamp", 0) or 0
                if _ts:
                    _lat = time.time() - _ts
                    _latency_s = _lat
                    logger.info(f"[persona_live] 端到端延迟 {int(_lat)}s")
                    try:
                        import json as _json
                        with open(os.path.join(DATA, "qq_latency.jsonl"), "a", encoding="utf-8") as _f:
                            _f.write(_json.dumps({"ts": time.time(), "lat": round(_lat, 2),
                                                  "chars": len(getattr(resp, "completion_text", "") or "")}, ensure_ascii=False) + "\n")
                    except Exception:
                        pass
            except Exception:
                pass
            t = getattr(resp, "completion_text", "") or ""
            try:
                from aqi.social import safety as _sf2
                t = _sf2.redact(t)
            except Exception:
                pass
            try:
                from aqi.mind import worldguard as _wg3
                from aqi.mind import surface as _sf3
                _bc = _wg3.boundary_check(t, "qq") if t else {"violation": False}
                # 触发只信 worldguard 的语意判定；surface 正则只记录疑似，不单独触发改写
                try:
                    _sf3.note(t, event.message_str or "", logger)
                except Exception:
                    pass
                _bad = bool(_bc.get("violation"))
                if _bad:
                    from aqi.core import llmcfg as _lc3
                    from aqi.mind import surface as _sfw
                    _viol = bool(_bc.get("violation"))
                    _fixed = None
                    for _attempt in range(2):
                        try:
                            _fix = await asyncio.wait_for(asyncio.to_thread(
                                _lc3.ask_system,
                                "把这句话改写成一句自然的中文：保留情绪和意思，"
                                "但改成你自己去游戏里找或问 NPC。"
                                "只输出改写后的那句话，不要复述规则，不要解释。",
                                t, temp=0.5, max_tokens=80, module="world_guard", side="chat"), timeout=4)
                        except Exception:
                            _fix = ""
                        _fix = str(_fix or "").strip()
                        # 校验-重试-回落：改写结果不能再是规则文本，也不能仍在向群友问路
                        if _sfw.rewrite_ok(t, _fix) and not _sfw.asking_group_for_directions(_fix):
                            _fixed = _fix
                            break
                    if _fixed:
                        t = _fixed
                    elif _viol:
                        # 守卫判定仍违规且改写失败：宁可这一轮不发，也不发规则文本
                        t = ""
                        logger.warning(f"[drop] world_guard rewrite failed peer={event.get_sender_id()} "
                                       f"ev={(event.get_extra('aqi_event_id','') or '')[:8]} "
                                       f"draft={str(getattr(resp, 'completion_text', ''))[:40]!r}")
            except Exception:
                pass
            try:
                from aqi.social import humanize as _hz
                _sc = _hz.score(t)
                t = _hz.clean(t) or t
                from aqi.social import latency as _lt
                if _sc >= 2 and _lt.should_rewrite(_latency_s, _sc):
                    from aqi.core import llmcfg
                    _ex = ""
                    try:
                        from aqi.social import style as _sty
                        _ex = _sty.block(2)
                    except Exception:
                        pass
                    _out = await asyncio.wait_for(
                        asyncio.to_thread(
                            llmcfg.ask_system,
                            "把这句话改成阿栖在群里随口说的一句中文：更短、口语、可以没头没尾；"
                            "不许用首先/其次/总之/值得一提的是，不许排比，不许括号解释，不许句末总结。"
                            "只输出改写后的一句话。" + ("她平时这样说：" + _ex if _ex else ""),
                            t, temp=0.6, max_tokens=80, module="humanize", side="chat"),
                        timeout=4)
                    _out = (_hz.clean(_out or "") or "").strip()
                    if _out and len(_out) <= max(12, len(t)):
                        logger.info(f"[persona_live] 去AI味重写 {t[:20]!r} -> {_out[:20]!r}")
                        t = _out
            except Exception:
                pass
            t = str(t or "").strip()
            # P3b：只对屏幕 prompt canary 群允许她选择沉默。
            try:
                _p3b_on = str(os.environ.get("AQI_P3_SCREEN", "0")).strip().lower() in (
                    "1", "true", "yes", "on")
                _p3b_allow = [x.strip() for x in
                              str(os.environ.get("AQI_P3_SCREEN_GROUPS", "")).split(",") if x.strip()]
                _p3b_gid = str(event.get_group_id() or "")
                if _p3b_on and _p3b_gid and (not _p3b_allow or _p3b_gid in _p3b_allow):
                    from aqi.social import qq_decide as _dec
                    if _dec.should_skip(t):
                        logger.info("[p3b] skip by marker")
                        resp.completion_text = ""
                        return
            except Exception:
                pass
            # P6：旧回复只是 draft；同会话新消息到达时，发送前重新思考。
            try:
                if t:
                    import bus as _bus_r
                    from aqi.social import qq_delivery as _qd
                    _gid_r = event.get_group_id() or ""
                    try:
                        _priv_r = bool(event.is_private_chat())
                    except Exception:
                        _priv_r = False
                    _key_r = _bus_r.conversation_key(_gid_r, private=_priv_r,
                                                     peer_id=event.get_sender_id())
                    _trigger_r = event.get_extra("aqi_event_id", "") or ""
                    _ev = _inbox_events.setdefault(_key_r, asyncio.Event())
                    _lock = _reconcile_locks.setdefault(_key_r, asyncio.Lock())
                    t = await _qd.reconcile(t, _key_r, _trigger_r, _ev, _lock)
                    if not t:
                        logger.info(f"[drop] empty after reconcile key={_key_r} "
                                    f"ev={_trigger_r[:8]}")
            except Exception as e:
                logger.debug(f"[reconcile] skipped: {e}")
            # 源头收口：单一输出契约（群 ≤3 段/私聊不限/去空行/单句句号）
            try:
                from aqi.social import output as _out
                t = _out.prepare(t, group=bool(event.get_group_id()))
            except Exception:
                pass
            if not t:
                logger.info(f"[drop] empty after output.prepare gid={event.get_group_id() or '-'} "
                            f"peer={event.get_sender_id()} ev={(event.get_extra('aqi_event_id','') or '')[:8]}")
                resp.completion_text = ""
                return
            try:
                from aqi.mind import surface
                surface.note(t, event.message_str or "", logger)
            except Exception:
                pass
            try:
                from aqi.social import qq_delivery as _qd
                import bus as _bus
                _rid = event.get_extra("aqi_event_id", "") or ""
                _dr = _qd.prepare(t, group_id=event.get_group_id() or "",
                                  peer_id=event.get_sender_id(),
                                  private=bool(event.is_private_chat()),
                                  event_id=_rid,
                                  private_refs=_bus.private_refs(3600))
                if not _dr.get("ok"):
                    logger.warning(f"[qq_delivery] drop: {_dr.get('reason')}")
                    resp.completion_text = ""
                    return
                t = _dr.get("text") or t
            except Exception:
                pass
            # P2c：群多段由本插件做唯一 owner；默认关闭。
            try:
                _owner = str(os.environ.get("AQI_SPLIT_OWNER", "0")).strip().lower() in (
                    "1", "true", "yes", "on")
                _allow = [x.strip() for x in
                          str(os.environ.get("AQI_SPLIT_OWNER_GROUPS", "")).split(",") if x.strip()]
                _gid_now = str(event.get_group_id() or "")
                if _owner and _gid_now and (not _allow or _gid_now in _allow) and t:
                    from aqi.social import qq_split as _qsp
                    _segs = _qsp.split(t, group=True)
                    if len(_segs) > 1:
                        _n = await self._send_group_segments(event, _segs)
                        if _n > 0:
                            logger.info(f"[split_owner] 群前段发送 {_n}/{len(_segs)-1}，末段走正常流程")
                            resp.completion_text = _segs[-1]
                            return
            except Exception as e:
                logger.warning(f"[split_owner] fallback: {e}")
            resp.completion_text = t
        except Exception:
            pass

    @filter.on_llm_response()
    async def capture_intent(self, event: AstrMessageEvent, resp):
        """她答应要出门/去某处时，把意图写进 MUD 管线。"""
        try:
            text = getattr(resp, "completion_text", "") or ""
            if not text:
                return
            try:
                import bus as _bus
                _gid_out = event.get_group_id() or ""
                try:
                    _priv_out = bool(event.is_private_chat())
                except Exception:
                    _priv_out = False
                _out_rec = _bus.push("qq", "out", text, ** _bus.qq_out_tags(_gid_out, _priv_out,
                                                    peer_id=event.get_sender_id()))
                try:
                    from aqi.social import qq_surface_shadow as _surface
                    _surface.observe_record(_out_rec)
                except Exception:
                    pass
                # 这段对话后由 LLM 判断记住什么（线程里做，不挡发送）
                try:
                    _key_j = _bus.conversation_key(_gid_out, private=_priv_out,
                                                   peer_id=event.get_sender_id())
                    _rows_j = [r for r in _bus.recent(600, "qq", n=40)
                               if r.get("conversation_key") == _key_j][-6:]
                    _lines_j = []
                    try:
                        from aqi.social import people as _ppl_j
                    except Exception:
                        _ppl_j = None
                    for _r in _rows_j:
                        if _r.get("kind") == "out":
                            _who_j = "我"
                        else:
                            _who_j = (_ppl_j.display(_r.get("who")) if _ppl_j else "") \
                                or str(_r.get("who") or "对方")
                        _txt_j = str(_r.get("text") or "").strip()
                        if _txt_j:
                            _lines_j.append(f"{_who_j}: {_txt_j[:80]}")
                    from aqi.memory import judge as _mj
                    # 线程化收在 judge.reflect_chat_async（见 M2）；调用点不再碰 threading
                    _mj.reflect_chat_async(_lines_j, _gid_out, _priv_out)
                except Exception:
                    pass
                try:
                    from aqi.mind import workspace as _ws2
                    _ws2.release("qq")
                except Exception:
                    pass
                try:
                    from aqi.core import runtime as _rt2
                    _qa2 = _rt2.load("qq_activity", {})
                    _qa2["last_out"] = time.time()
                    _rt2.save("qq_activity", _qa2)
                except Exception:
                    pass
                try:
                    from aqi.social import qq_mind as _qm2
                    _scope2 = event.get_group_id() or ("private:" + str(event.get_sender_id()))
                    _qm2.her_said(_scope2, text)
                except Exception:
                    pass
                try:
                    import threading as _th
                    from aqi.social import commitments as _cmt2
                    _eid = event.get_extra("aqi_event_id", "") or ""
                    _meta_c = {"group_id": _gid_out or None,
                               "visibility": "private" if _priv_out else "public",
                               "refs": [_eid] if _eid else []}
                    _th.Thread(target=_cmt2.extract,
                               args=(text, event.get_sender_name() or "", _meta_c),
                               daemon=True).start()
                    _cmt2.check_message(text)
                except Exception:
                    pass
            except Exception:
                pass
            from aqi.mind import objectives as _obj
            threading.Thread(target=_obj.extract, kwargs={"side": "chat"}, args=(text,),
                             daemon=True).start()
            if __import__("random").random() < 0.2:
                from aqi.memory import selfmodel as _self
                def _reflect(t=text):
                    try:
                        from aqi.memory import selfmodel as sm
                        out = llmcfg.ask_system(SELF_NOTE_SYS, t[:400], temp=0.8,
                                                max_tokens=80, module="self_note", timeout=30,
                                                side="chat")
                        out = out.strip('"“” ')
                        if 6 < len(out) < 80 and "没有" not in out[:4]:
                            sm.add(out, "关于我这个人")
                            logger.info(f"[persona_live] 她记下了：{out}")
                    except Exception:
                        pass
                threading.Thread(target=_reflect, daemon=True).start()
        except Exception as e:
            logger.warning(f"[persona_live] 意图写入失败: {e}")

    @filter.command("自省")
    async def self_report(self, event: AstrMessageEvent):
        try:
            import sys as _sys
            if MUD not in _sys.path: _sys.path.insert(0, MUD)
            import selfmodel, json
            st = {}
            try: st = json.load(open(STATE, encoding="utf-8"))
            except Exception: pass
            w = {}
            try: w = json.load(open(os.path.join(MUD, "world.json"), encoding="utf-8"))
            except Exception: pass
            yield event.plain_result("我现在这样：\n" + selfmodel.report(w, st))
        except Exception as e:
            yield event.plain_result(f"看不清楚自己：{e}")

    @filter.command("记下")
    async def self_note(self, event: AstrMessageEvent, text: str = ""):
        try:
            import sys as _sys
            if MUD not in _sys.path: _sys.path.insert(0, MUD)
            from aqi.memory import selfmodel
            t = selfmodel.add(text)
            yield event.plain_result("记下了" if t else "这句我本来就这么想")
        except Exception as e:
            yield event.plain_result(f"没写进去：{e}")

    @filter.command("忘掉")
    async def forget(self, event: AstrMessageEvent, text: str = ""):
        """她说记住的事可以忘掉。"""
        try:
            import sys as _sys
            if MUD not in _sys.path: _sys.path.insert(0, MUD)
            from aqi.core import store as S
            t = (text or "").strip()
            if not t:
                yield event.plain_result("要忘掉哪件？说清楚点")
                return
            for ns in ("events", "facts", "notes"):
                hits = S.query(ns, t, k=1)
                if hits:
                    S.invalidate(hits[0]["id"], "她说忘掉")
                    yield event.plain_result("忘了。")
                    return
            yield event.plain_result("没找到这件")
        except Exception as e:
            yield event.plain_result(f"忘不掉：{e}")

    @filter.command("去转转")
    async def wander(self, event: AstrMessageEvent):
        """让她自己去江湖走几步（同一时间只允许一个进程）。

        真相层返工期间默认关闭，避免群聊/非管理员触发第二驱动者。
        需要时设 AQI_ALLOW_WANDER=1 再开。
        """
        if os.environ.get("AQI_ALLOW_WANDER") != "1":
            yield event.plain_result("现在先不出去，等我把身体看稳了再说。")
            return
        try:
            import fcntl
            _lk = open("/tmp/aqi_wander.lock", "w")
            fcntl.flock(_lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            yield event.plain_result("已经出去走了")
            return
        except Exception:
            _lk = None
        yield event.plain_result("嗯，我去走走。")

        def run():
            env = dict(os.environ, STEPS="5")
            subprocess.run(["python3", AGENT, "--steps", str(env.get("STEPS", "1"))],
                           env=env, timeout=300,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        try:
            await asyncio.to_thread(run)
            lines = []
            try:
                w = json.load(open(os.path.join(MUD, "world.json"), encoding="utf-8"))
                for e in w.get("log", [])[-4:]:
                    lines.append(f"{e.get('t','')} {e.get('task','')}")
            except Exception:
                pass
            if lines:
                yield event.plain_result("回来了。\n" + "\n".join(lines))
            else:
                yield event.plain_result("走了几步，没什么可说的。")
        except Exception as e:
            logger.warning(f"[persona_live] 走江湖失败: {e}")
            yield event.plain_result("路不太顺，回来再说。")
        finally:
            try:
                if _lk: fcntl.flock(_lk, fcntl.LOCK_UN); _lk.close()
            except Exception:
                pass
