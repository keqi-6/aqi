"""活体人格层：注入近况/心境/长期倾向；并支持一句话让她去江湖走走。"""
import asyncio, json, os, re, subprocess, time, urllib.request

from astrbot.api import logger
from astrbot.api.event import AstrMessageEvent, filter
from astrbot.api.provider import ProviderRequest
from astrbot.api.star import Context, Star
import sys as _sys
if "/opt/qqbot/mud" not in _sys.path:
    _sys.path.insert(0, "/opt/qqbot/mud")

STATE = "/opt/qqbot/mud/state.json"
JOURNAL = "/opt/qqbot/legacy/journal.jsonl"
AGENT = "/opt/qqbot/mud/brain.py"


import llmcfg

SELF_NOTE_SYS = """读阿栖刚说的一句话。判断她有没有从中对自己产生新的认识——
关于她怎么说话、在群里怎么跟人相处、喜欢或不喜欢什么、想变成什么样。
有就输出一句第一人称的话（不超过 40 字，像自己给自己写备注）。
没有就只输出：没有。不要解释。"""

SYS_GROUP = """你判断群里的阿栖此刻要不要开口。
她是群里一个普通人，不是客服：大多数时候只看不说，偶尔插一句。

【她在这里的身份】她是在 QQ 群里，用键盘打字。游戏里那个身体在另一个世界，两边不通。
- 不能约群里的人"一起去某地"，也不能向群里问路（他们不在她的世界里）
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
"""


def group_tics(n=120, top=6):
    """群里反复出现的口头禅（排除'的了吗'这类虚词组合）。"""
    try:
        import re
        from collections import Counter
        rows = []
        for line in open("/opt/qqbot/mud/bus.jsonl", encoding="utf-8"):
            try: r = json.loads(line)
            except Exception: continue
            if r.get("source") == "qq" and r.get("kind") == "in":
                rows.append(str(r.get("text") or ""))
        rows = rows[-n:]
        cnt = Counter()
        stop = set("的了是在我你他她它们这那有和与就不都也还很更最一个些什么怎么可以没有")
        for t in rows:
            for m in re.findall(r"[\u4e00-\u9fa5]{2,4}", t):
                if any(ch in stop for ch in m): continue
                cnt[m] += 1
        return [w for w, c in cnt.most_common(top * 3) if c >= 3][:top]
    except Exception:
        return []


def recent_group_block(minutes=10, limit=5):
    """刚才群里的消息，带年龄。目的：让她知道"现在"到哪儿为止。"""
    try:
        import time
        now = time.time()
        rows = []
        for line in open("/opt/qqbot/mud/bus.jsonl", encoding="utf-8"):
            try: r = json.loads(line)
            except Exception: continue
            if r.get("source") == "qq" and r.get("kind") == "in":
                rows.append(r)
        out = []
        for r in rows[-limit:]:
            age = now - r.get("ts", now)
            if age > minutes * 60: continue
            who = str(r.get("who") or "")[:10]
            txt = str(r.get("text") or "")[:60]
            mark = "刚刚" if age < 120 else f"{int(age/60)}分钟前"
            out.append(f"[{mark}] {who}: {txt}")
        return "\n".join(out)
    except Exception:
        return ""


def group_style(n=80):
    """从最近消息统计群友的说话习惯，作为"参考节奏"注入（照 qq-bridge 的做法）。"""
    try:
        import json, time
        rows = []
        for line in open("/opt/qqbot/mud/bus.jsonl", encoding="utf-8"):
            try: r = json.loads(line)
            except Exception: continue
            if r.get("source") == "qq" and r.get("kind") == "in":
                rows.append(r)
        rows = rows[-n:]
        if len(rows) < 8: return ""
        texts = [str(r.get("text") or "") for r in rows if r.get("text")]
        if not texts: return ""
        avg = sum(len(t) for t in texts) / len(texts)
        short = sum(1 for t in texts if len(t) <= 15) / len(texts)
        qs = sum(1 for t in texts if "？" in t or "?" in t) / len(texts)
        ts = [r.get("ts", 0) for r in rows]
        bursts = sum(1 for a, b in zip(ts, ts[1:]) if b - a < 10) / max(1, len(ts) - 1)
        return (f"群友平均每条 {avg:.0f} 字，{short:.0%} 是短句，{qs:.0%} 带问号，"
                f"{bursts:.0%} 是连发。参考这个节奏，不要比他们长太多")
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
        if d.get("recent"):
            parts.append("【近况】" + d["recent"])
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
        try:
            if not os.path.exists(STATE):
                return
            d = json.load(open(STATE, encoding="utf-8"))
            live_s = ""
            try:
                _lv = json.load(open("/opt/qqbot/mud/world.json", encoding="utf-8")).get("last_state", {})
                _hn = _lv.get("hp_num", {})
                if _lv.get("location"):
                    live_s = f"在{_lv['location']}"
                    if _hn.get("food") is not None:
                        live_s += f"；食物 {_hn.get('food')}/300，饮水 {_hn.get('water')}/300"
            except Exception:
                pass
            rel_s = ""
            try:
                import people as _people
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
                import memories as _mem
                _hits = _mem.recall(event.message_str or "", k=2, world="qq")
                _hits = [h for h in _hits if h["text"][:10] not in (req.system_prompt or "")][:2]
                for h in _hits:
                    d.setdefault("mem", []).append(h["text"][:50])
            except Exception:
                pass
            parts = pick_sections(event.message_str or "", d, live_s, rel_s)
            try:
                import sys as _s2
                if "/opt/qqbot/mud" not in _s2.path: _s2.path.insert(0, "/opt/qqbot/mud")
                import affect as _af
                _m = event.message_str or ""
                if any(w in _m for w in ("厉害", "好看", "喜欢你", "真好", "不错")):
                    _af.apply(0.08, 0.03, "被夸")
                elif any(w in _m for w in ("笨", "蠢", "滚", "烦", "闭嘴")):
                    _af.apply(-0.1, 0.05, "被冒犯")
                parts.append("【你此刻的情绪】" + _af.tone())
            except Exception as _e:
                logger.warning(f"[persona_live] 情绪注入失败: {_e}")
            if d.get("mem"):
                parts.append("【你记得的事】" + "；".join(d["mem"][-2:]))
            if not parts:
                return
            try:
                import selfmodel as _self
                _mine = _self.load()
                if _mine.strip():
                    parts.append("【你给自己写的本子】\n" + _mine[-800:])
            except Exception as _e:
                logger.warning(f"[persona_live] 自我注入失败: {_e}")
            try:
                _cs = open("/opt/qqbot/mud/commonsense.md", encoding="utf-8").read().strip()
                if _cs: parts.append("【常识】" + _cs.replace("# ", "").replace("\n- ", "；")[:400])
            except Exception:
                pass
            try:
                _live = json.load(open("/opt/qqbot/mud/world.json", encoding="utf-8")).get("last_state", {})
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
- 你看不到图片：别人发图，你只能说你看到一张图，不要编内容
- 不要复述自己"做了什么操作"，也不要写"消息已发送"这类汇报
【关于时间】一律以【现在的时间】为准；经历里提到的"深夜/早上"只是当时的情形
【别重复】不要反复使用"……（顿了顿）"「行吧」「嗯？」这类动作和口头禅，最多偶尔一次
【腔调】腔调以底稿为准；近况和心境只影响你说什么，不改变你怎么说
"""
            block = "\n\n" + "\n".join(parts) + "\n" + VOICE_ALWAYS + "\n" + rules + (
                "\n这些是你真实经历过的，可以自然提起，但不要逐字复述，也不要说“根据记录”。"
                "心境和倾向会影响你的语气，但不必直说。"
                "【实况】那段是唯一可靠的事实：没写到的细节不要编（没去过的地方、没见过的人就说记不清或者没留意），"
                "尤其不要编造路上发生的事。")
            req.system_prompt = (req.system_prompt or "") + block
        except Exception as e:
            logger.warning(f"[persona_live] 注入失败: {e}")

    @filter.event_message_type(filter.EventMessageType.GROUP_MESSAGE)
    async def group_live(self, event: AstrMessageEvent):
        """接话时机交给 AngelHeart（两态+巡检）；这里不再自己判断，避免两套抢话。"""
        return
        try:
            msg = (event.message_str or "").strip()
            if not msg:
                return
            import sys as _sys
            if "/opt/qqbot/mud" not in _sys.path:
                _sys.path.insert(0, "/opt/qqbot/mud")
            import bus, people
            gid = str(event.get_group_id())

            # 被点名就让正常链路去回，避免双份
            if re.search(r"阿栖|小栖|ashton", msg, re.I):
                return

            g = {}
            try: g = json.load(open("/opt/qqbot/mud/group_state.json", encoding="utf-8"))
            except Exception: g = {}
            st = g.get(gid, {"last": 0, "hour": "", "count": 0})
            now = time.time()
            hour = time.strftime("%Y%m%d%H")
            _addressed = bool(re.search(r"阿栖|小栖|ashton", msg, re.I)) or str(event.get_sender_id()) == "1234567890"
            if not _addressed:
                if now - st.get("last", 0) < 150:
                    return
                if st.get("hour") == hour and st.get("count", 0) >= 6:
                    return
            hour_now = int(time.strftime("%H"))
            if 0 <= hour_now < 7:
                return

            recent = [r for r in bus.recent(180, "qq") if r["kind"] == "in"][-6:]
            if not recent:
                return  # 三分钟内没人说话，不硬搭茬
            _last_age = time.time() - max(r.get("ts", 0) for r in recent)
            if not _addressed and _last_age > 300:
                return  # 话题已经凉了，别硬接话（但进行中的话题可以主动插）
            ctx = {"群里的对话": [f"{r['who']}: {r['text'][:60]}" for r in recent],
                   "她此刻": {"心境": "", "在哪": ""}}
            try:
                stj = json.load(open(STATE, encoding="utf-8"))
                ctx["她此刻"] = {"心境": stj.get("mood", ""), "近况": stj.get("recent", "")[:80]}
            except Exception:
                pass

            def _ask():
                return llmcfg.ask_system(SYS_GROUP, json.dumps(ctx, ensure_ascii=False),
                                         temp=0.9, max_tokens=160, module="group_live", timeout=40)

            out = await asyncio.to_thread(_ask)
            try:
                d = json.loads(out[out.find("{"):out.rfind("}") + 1])
            except Exception:
                return
            if not d.get("speak") or not d.get("reply"):
                return
            text = str(d["reply"]).strip()[:120]
            st.update({"last": now, "hour": hour,
                       "count": st.get("count", 0) + 1 if st.get("hour") == hour else 1})
            g[gid] = st
            json.dump(g, open("/opt/qqbot/mud/group_state.json", "w", encoding="utf-8"), ensure_ascii=False)
            bus.push("qq", "out", text)
            event.stop_event()
            yield event.plain_result(text)
        except Exception as e:
            logger.warning(f"[persona_live] 群聊判断失败: {e}")

    @filter.event_message_type(filter.EventMessageType.ALL)
    async def record_msg(self, event: AstrMessageEvent):
        try:
            import bus, people
            bus.push("qq", "in", event.message_str, event.get_sender_id())
            people.touch(event.get_sender_id(), event.get_sender_name() or "", warmth=0.03)
            try:
                import memories as _mem
                if (event.message_str or "").strip():
                    _mem.remember(f"{event.get_sender_name() or event.get_sender_id()}说：{event.message_str}",
                                  importance=0.35, kind="chat", world="qq")
            except Exception:
                pass
        except Exception:
            pass

    @filter.on_llm_response()
    async def fix_period(self, event: AstrMessageEvent, resp):
        """她习惯句末不加句号；只在确实多余时去掉最后一个。"""
        try:
            t = getattr(resp, "completion_text", "") or ""
            if t.endswith("。") and "。" not in t[:-1]:
                resp.completion_text = t[:-1]
        except Exception:
            pass

    @filter.on_llm_response()
    async def capture_intent(self, event: AstrMessageEvent, resp):
        """她答应要出门/去某处时，把意图写进 MUD 管线。"""
        try:
            import re as _re
            text = getattr(resp, "completion_text", "") or ""
            if not text:
                return
            try:
                import bus as _bus
                _bus.push("qq", "out", text)
            except Exception:
                pass
            import threading, objectives as _obj
            threading.Thread(target=_obj.extract, args=(text,), daemon=True).start()
            if __import__("random").random() < 0.2:
                import selfmodel as _self
                def _reflect(t=text):
                    try:
                        import selfmodel as sm
                        out = llmcfg.ask_system(SELF_NOTE_SYS, t[:400], temp=0.8,
                                                max_tokens=80, module="self_note", timeout=30)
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
            if "/opt/qqbot/mud" not in _sys.path: _sys.path.insert(0, "/opt/qqbot/mud")
            import selfmodel, json
            st = {}
            try: st = json.load(open(STATE, encoding="utf-8"))
            except Exception: pass
            w = {}
            try: w = json.load(open("/opt/qqbot/mud/world.json", encoding="utf-8"))
            except Exception: pass
            yield event.plain_result("我现在这样：\n" + selfmodel.report(w, st))
        except Exception as e:
            yield event.plain_result(f"看不清楚自己：{e}")

    @filter.command("记下")
    async def self_note(self, event: AstrMessageEvent, text: str = ""):
        try:
            import sys as _sys
            if "/opt/qqbot/mud" not in _sys.path: _sys.path.insert(0, "/opt/qqbot/mud")
            import selfmodel
            t = selfmodel.add(text)
            yield event.plain_result("记下了" if t else "这句我本来就这么想")
        except Exception as e:
            yield event.plain_result(f"没写进去：{e}")

    @filter.command("忘掉")
    async def forget(self, event: AstrMessageEvent, text: str = ""):
        """她说记住的事可以忘掉。"""
        try:
            import sys as _sys
            if "/opt/qqbot/mud" not in _sys.path: _sys.path.insert(0, "/opt/qqbot/mud")
            import core.store as S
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
        """让她自己去江湖走几步（同一时间只允许一个进程）"""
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
            subprocess.run(["python3", AGENT], env=env, timeout=300,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        try:
            await asyncio.to_thread(run)
            lines = []
            try:
                w = json.load(open("/opt/qqbot/mud/world.json", encoding="utf-8"))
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
