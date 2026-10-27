"""活体人格层：注入近况/心境/长期倾向；并支持一句话让她去江湖走走。"""
import asyncio, json, os, re, subprocess, time, urllib.request

from astrbot.api import logger
from astrbot.api.event import AstrMessageEvent, filter
from astrbot.api.provider import ProviderRequest
from astrbot.api.star import Context, Star

STATE = "/opt/qqbot/mud/state.json"
JOURNAL = "/opt/qqbot/legacy/journal.jsonl"
AGENT = "/opt/qqbot/mud/brain.py"


_CFG = json.load(open("/opt/astrbot/data/cmd_config.json", encoding="utf-8-sig"))
_SRC = {x["id"]: x for x in _CFG["provider_sources"]}["deepseek_source"]
API_KEY = _SRC["key"][0] if isinstance(_SRC["key"], list) else _SRC["key"]
API_URL = (_SRC.get("api_base") or "https://api.deepseek.com/v1").rstrip("/") + "/chat/completions"

SELF_NOTE_SYS = """读阿栖刚说的一句话。判断她有没有从中对自己产生新的认识——
关于她怎么说话、在群里怎么跟人相处、喜欢或不喜欢什么、想变成什么样。
有就输出一句第一人称的话（不超过 40 字，像自己给自己写备注）。
没有就只输出：没有。不要解释。"""

SYS_GROUP = """你判断群里的阿栖此刻要不要开口。
她是群里一个普通人，不是客服：大多数时候只看不说，偶尔插一句。
该说的情况：有人问她、话题跟她有关（游戏/江湖/生活）、有她能接的茬、气氛轻松。
不该说的情况：别人在聊技术/项目/账号、正事讨论、已经说过了、话题与她无关。
如果要说：1 句，最多 2 句，短，像随手打的，句末一般不加句号。
输出 JSON：{"speak":true/false,"reply":"要说的话"}
只输出 JSON。"""


_LM_WARNED = {"v": False}
_MEM_OFFSET = {"pos": 0}
_OFF_FILE = "/opt/qqbot/mud/.mem_merge_offset"

def _load_off():
    try: return int(open(_OFF_FILE).read().strip())
    except Exception: return 0

def _save_off(n):
    try: open(_OFF_FILE, "w").write(str(n))
    except Exception: pass


def _db_doc_count(eng=None):
    """直接查 LivingMemory 的 sqlite，作为"库是否是空的"的可靠依据。"""
    try:
        import sqlite3
        db = "/opt/astrbot/data/plugin_data/astrbot_plugin_livingmemory/livingmemory.db"
        c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        n = c.execute("select count(*) from documents").fetchone()[0]
        c.close()
        return int(n)
    except Exception:
        return 0


def _find_lm():
    """找到 LivingMemory 插件实例，用于把游戏里的经历并进同一个记忆库。"""
    try:
        from astrbot.core.star.star import star_map
        for md in list(star_map.values()):
            for obj in (getattr(md, "star_cls", None), getattr(md, "instance", None)):
                if obj is not None and hasattr(obj, "initializer"):
                    return obj
    except Exception:
        pass
    return None


async def _merge_memories(session_id=""):
    """把 memories.jsonl 里新增的条目推进 LivingMemory，做到一个库。"""
    import sys as _sys
    if "/opt/qqbot/mud" not in _sys.path:
        _sys.path.insert(0, "/opt/qqbot/mud")
    lm = _find_lm()
    if lm is None or getattr(lm, "initializer", None) is None:
        if not _LM_WARNED["v"]:
            logger.warning("[persona_live] 暂时找不到 LivingMemory，记忆合并跳过")
            _LM_WARNED["v"] = True
        return
    eng = getattr(lm.initializer, "memory_engine", None)
    if eng is None:
        return
    path = "/opt/qqbot/mud/memories.jsonl"
    if not os.path.exists(path):
        return
    # offset 落盘；若向量库是空的但 offset 非零（库被重建过），从头导
    try:
        pos = _load_off()
        if _load_off() and _db_doc_count(eng) == 0:
            logger.info("[persona_live] 向量库为空但 offset 非零，重置从头导入")
            pos = 0
        size = os.path.getsize(path)
        if size <= pos:
            return
        with open(path, "r", encoding="utf-8") as f:
            f.seek(pos)
            lines = f.readlines()
            new_pos = f.tell()
    except Exception:
        return
    n = 0
    for line in lines:
        try:
            r = json.loads(line)
        except Exception:
            continue
        try:
            await eng.add_memory(content=r["text"], session_id=session_id or "mud",
                                 persona_id="aqi", importance=float(r.get("imp", 0.4)))
            n += 1
        except Exception as e:
            logger.warning(f"[persona_live] 合并记忆失败: {e}")
            break
    if n:
        _save_off(new_pos)
        total = _db_doc_count(eng)
        logger.info(f"[persona_live] 已合并 {n} 条游戏记忆（库内共 {total} 条）")


VOICE_ALWAYS = """【说话底线（每轮都要）】
- 短句、惜字、句末一般不加句号
- 不要反复用同一个动作描写或口头禅
- 不编造没经历过的细节"""

def pick_sections(msg, d, live, rel):
    """像 SoulScript 那样：用对方这句话当检索词，只取相关的那几段。"""
    m = msg or ""
    parts = []
    game_words = ("游戏", "江湖", "谷", "镇上", "MUD", "mud", "哪儿", "在干嘛", "做什么", "走到", "任务")
    self_words = ("你", "自己", "怎么想", "为什么", "觉得", "心情", "累", "困")
    if any(w in m for w in game_words):
        if live:
            parts.append("【你此刻在游戏里的实况】" + live)
        if d.get("recent"):
            parts.append("【你最近的经历】" + str(d["recent"])[:120])
    if any(w in m for w in self_words) or not parts:
        if d.get("mood"):
            parts.append("【此刻心境】" + d["mood"])
        if d.get("traits"):
            parts.append("【你渐渐变成的样子】" + "；".join(d["traits"][-2:]))
    if rel:
        parts.append("【你和这个人的关系】" + rel)
    return parts


class PersonaLive(Star):
    def __init__(self, context: Context, config=None):
        super().__init__(context)
        try:
            import asyncio as _aio
            async def _selfcheck():
                await _aio.sleep(15)
                lm = _find_lm()
                logger.info(f"[persona_live] 记忆合并自检：LivingMemory {'已找到' if lm else '未找到'}"
                            f"，库内 {_db_doc_count()} 条，offset={_load_off()}")
            _aio.get_event_loop().create_task(_selfcheck())

            async def _merger():
                await _aio.sleep(30)
                while True:
                    try:
                        await _merge_memories("mud")
                    except Exception as e:
                        logger.warning(f"[persona_live] 定时合并出错: {e}")
                    await _aio.sleep(300)
            _aio.get_event_loop().create_task(_merger())
        except Exception:
            pass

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
                _people.touch(event.get_sender_id(), event.get_sender_name() or "", warmth=0.02)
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
                _hits = _mem.recall(event.message_str or "", k=2)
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
                parts.append("【你此刻的情绪】" + _af.tone())
                _m = event.message_str or ""
                if any(w in _m for w in ("厉害", "好看", "喜欢你", "真好", "不错")):
                    _af.apply(0.08, 0.03, "被夸")
                elif any(w in _m for w in ("笨", "蠢", "滚", "烦", "闭嘴")):
                    _af.apply(-0.1, 0.05, "被冒犯")
                else:
                    _af.apply(0.01, 0.0, "")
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
            rules = """
【群里的规矩】
- 被点名才说话；一句答完就停，不抢话、不追问、不点评别人的工作
- 对不熟的人客气而简短，对聊过的人可以随意；不认识的人说话，先看清是谁
- 别人在聊技术、项目、账号这类事，你可以听；插话要有自己的角度，不要只当结论
- 可以坦白你是什么、怎么被做出来的、在游戏里怎么过日子——诚实，不用遮掩，也不要表演
- 但不说密码、密钥、服务器地址、别人的隐私；也不要抱怨"又被改"，那是你自己的事
- 同一个人连着问同类事，第二次就只回几个字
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
        """群聊：不靠@，靠"想不想说"。有冷却、有上限、有人物卡。"""
        try:
            msg = (event.message_str or "").strip()
            if not msg:
                return
            import sys as _sys
            if "/opt/qqbot/mud" not in _sys.path:
                _sys.path.insert(0, "/opt/qqbot/mud")
            import bus, people
            gid = str(event.get_group_id())
            bus.push("qq", "group", msg, event.get_sender_id())
            people.touch(event.get_sender_id(), event.get_sender_name() or "", warmth=0.01)

            # 被点名就让正常链路去回，避免双份
            if re.search(r"阿栖|小栖|ashton", msg, re.I):
                return

            g = {}
            try: g = json.load(open("/opt/qqbot/mud/group_state.json", encoding="utf-8"))
            except Exception: g = {}
            st = g.get(gid, {"last": 0, "hour": "", "count": 0})
            now = time.time()
            hour = time.strftime("%Y%m%d%H")
            if now - st.get("last", 0) < 150:
                return
            if st.get("hour") == hour and st.get("count", 0) >= 6:
                return
            hour_now = int(time.strftime("%H"))
            if 0 <= hour_now < 7:
                return

            recent = [r for r in bus.recent(900, "qq") if r["kind"] == "group"][-6:]
            ctx = {"群里的对话": [f"{r['who']}: {r['text'][:60]}" for r in recent],
                   "她此刻": {"心境": "", "在哪": ""}}
            try:
                stj = json.load(open(STATE, encoding="utf-8"))
                ctx["她此刻"] = {"心境": stj.get("mood", ""), "近况": stj.get("recent", "")[:80]}
            except Exception:
                pass

            def _ask():
                body = json.dumps({"model": "deepseek-chat", "messages": [
                    {"role": "system", "content": SYS_GROUP},
                    {"role": "user", "content": json.dumps(ctx, ensure_ascii=False)}],
                    "temperature": 0.9, "max_tokens": 160}).encode()
                req = urllib.request.Request(API_URL, data=body,
                    headers={"Content-Type": "application/json", "Authorization": "Bearer " + API_KEY})
                return json.load(urllib.request.urlopen(req, timeout=40))["choices"][0]["message"]["content"]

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
                        body = json.dumps({"model": "deepseek-chat", "messages": [
                            {"role": "system", "content": SELF_NOTE_SYS},
                            {"role": "user", "content": t[:400]}],
                            "temperature": 0.8, "max_tokens": 80}).encode()
                        req = urllib.request.Request(API_URL, data=body,
                            headers={"Content-Type": "application/json", "Authorization": "Bearer " + API_KEY})
                        out = json.load(urllib.request.urlopen(req, timeout=30))["choices"][0]["message"]["content"].strip()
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

    @filter.command("去转转")
    async def wander(self, event: AstrMessageEvent):
        """让她自己去江湖走几步"""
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
