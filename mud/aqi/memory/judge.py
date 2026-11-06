"""记忆判断：由 LLM 决定这一段经历值不值得记、记住什么、多重要。

程序只做：给材料、校验格式、去重、落库。不再用固定 importance/流水账代替判断。
一手对照：人类不会把每一步操作都写进日记；记住的是去处、人、办法、教训、承诺。
"""
import hashlib
import json

SYS = """你在帮她回忆刚才这一段经历，并判断有没有学到什么。只根据给出的材料，不要编。
输出 JSON：
{"remember":[{"text":"一句第一人称的短记忆","kind":"event|action|lesson|person","importance":0.0-1.0,"why":"为什么值得记"}],
 "learn":[{"cmd":"刚才那条命令","works":true或false,"lesson":"下次该怎么做/别做什么","confidence":0.0-1.0}],
 "skip":"如果都不值得记，一句话为什么"}
remember 最多 3 条，只留以后真的会用上的：去处、人、办法、教训、承诺。
learn 只写这次真的能判断出有效/无效的命令（回显明确），判断不了就不要写。
流水账、"走了几步"、"用了什么命令"不要。没有值得记的就 {"remember":[]}。"""

KINDS = ("event", "action", "lesson", "person")


def _materials(results, loc, allout):
    lines = []
    for r in (results or [])[:6]:
        if not isinstance(r, dict):
            continue
        cmd = str(r.get("cmd") or "")[:40]
        state = "未知" if not r.get("known") else ("成功" if r.get("ok") else "失败")
        lines.append(f"{cmd} -> {state}")
    out = str(allout or "")[-600:]
    return ("地点：" + str(loc or "未知") + "\n命令：" + ("；".join(lines) or "无")
            + "\n回显：\n" + out)


def _linked_inputs(results):
    """新实例只用真实动作重建材料；旧缓存缺引用时不猜补。"""
    from aqi.core import store
    selected = list(results or [])[:6]
    if not selected or any(not isinstance(r, dict) or not all(
            key in r for key in ("memory_id", "event_id", "observed_at")) for r in selected):
        return None
    rows = []
    for r in selected:
        if type(r["memory_id"]) is not int:
            raise ValueError("invalid action reference")
        row = store.get(r["memory_id"])
        meta = (row or {}).get("meta") or {}
        if (not row or row["ns"] != "events" or row["kind"] != "action"
                or row["world"] != "mud" or row["status"] != "active"
                or not row["event_id"] or row["event_id"] != r["event_id"]
                or meta.get("observed_at") != r["observed_at"]
                or meta.get("evidence_kind") != "action_receipt"
                or row["source"] != meta.get("cmd")):
            raise ValueError("reflection requires identified action receipts")
        rows.append(dict(meta, memory_id=row["id"], event_id=row["event_id"]))
    if len({r["memory_id"] for r in rows}) != len(rows):
        raise ValueError("duplicate action reference")
    loc = "；".join(dict.fromkeys(str(r.get("loc") or "未知") for r in rows))
    return rows, loc, "\n".join(str(r.get("raw") or "") for r in rows)


def _remember_linked(results, interpretation=None, **fields):
    """发布派生事件时重新核对来源；检查与写入共享短事务，不锁住模型调用。"""
    from aqi.core import store
    from aqi.memory import facade
    c = store._conn()
    try:
        c.execute("BEGIN IMMEDIATE")
        for r in results:
            row = c.execute("SELECT ns,kind,world,event_id,source,status,meta FROM docs WHERE id=?",
                            (r["memory_id"],)).fetchone()
            snapshot = {k: v for k, v in r.items() if k not in ("memory_id", "event_id")}
            if (not row or row[:6] != ("events", "action", "mud", r["event_id"], r["cmd"], "active")
                    or json.loads(row[6]) != snapshot):
                raise ValueError("reflection source changed before publication")
        if interpretation:
            row = c.execute("SELECT ns,kind,world,event_id,source,status,meta FROM docs WHERE id=?",
                            (interpretation["id"],)).fetchone()
            if (not row or row[:6] != ("events", "reflection", "mud", interpretation["event_id"],
                                      "llm.judge.output", "active")
                    or json.loads(row[6]) != interpretation["meta"]):
                raise ValueError("reflection output changed before publication")
        memory_id = facade.remember_event(conn=c, **fields)
        c.commit()
        return memory_id
    except BaseException:
        c.rollback()
        raise
    finally:
        c.close()


def _reflection_output(results, text, llm):
    """同一有序来源组沿用首次模型输出；输出保存失败时不继续消费。"""
    from aqi.core import store
    refs = [r["memory_id"] for r in results]
    key = json.dumps([r["event_id"] for r in results], ensure_ascii=False)
    identity = "action-reflection:v1:" + hashlib.sha256(key.encode()).hexdigest()
    expected = {"refs": refs, "material": text, "source_kind": "derived",
                "provenance_status": "linked", "evidence_kind": "action_reflection_interpretation"}
    c = store._conn()
    try:
        previous = c.execute("SELECT id FROM docs WHERE ns='events' AND world='mud' AND event_id=?",
                             (identity,)).fetchone()
    finally:
        c.close()
    if previous:
        row = store.get(previous[0])
        if (row["kind"] != "reflection" or row["source"] != "llm.judge.output" or row["status"] != "active"
                or any(row["meta"].get(k) != v for k, v in expected.items())
                or not isinstance(row["meta"].get("raw"), str)):
            raise ValueError("conflicting reflection identity")
    else:
        try:
            out = llm(SYS, text, temp=0.4, max_tokens=400, module="memory_judge")
        except Exception:
            return None
        memory_id = _remember_linked(
            results, text="动作后的记忆判断（模型解释）", world="mud", kind="reflection", source="llm.judge.output",
            refs=refs, event_id=identity, meta=dict(expected, raw=str(out)))
        row = store.get(memory_id)
    return row


def reflect_turn(world, results, loc="", allout="", llm=None):
    """模型失败不写条目；新实例来源/存储故障显式停止，不吞成无事发生。"""
    from aqi.core import presence, runtime
    linked = runtime.database_states()
    try:
        if linked:
            inputs = _linked_inputs(results)
            if inputs is None:
                return None
            results, loc, allout = inputs
        return _reflect_turn(results, loc, allout, llm, linked)
    except Exception as error:
        if linked:
            raise presence.RunStopped("storage_fault", type(error).__name__) from error
        raise


def _reflect_turn(results, loc, allout, llm, linked):
    if llm is None:
        from aqi.core import llmcfg
        llm = llmcfg.ask_system
    text = _materials(results, loc, allout)
    if len(text.strip()) < 20:
        return None
    interpretation = None
    if linked:
        interpretation = _reflection_output(results, text, llm)
        if interpretation is None:
            return None
        out = interpretation["meta"]["raw"]
    else:
        try:
            out = llm(SYS, text, temp=0.4, max_tokens=400, module="memory_judge")
        except Exception:
            return None
    try:
        d = json.loads(str(out)[str(out).find("{"):str(out).rfind("}") + 1])
    except Exception:
        return None
    items = d.get("remember") if isinstance(d, dict) else None
    if not isinstance(items, list):
        return None
    from aqi.memory import facade
    provenance = ({"refs": [interpretation["id"]], "source_refs": [r["memory_id"] for r in results],
                   "source_kind": "derived", "provenance_status": "linked"} if interpretation else {})
    wrote = []
    for index, it in enumerate(items):
        if len(wrote) >= 3:
            break
        if not isinstance(it, dict):
            continue
        t = " ".join(str(it.get("text") or "").split())
        if not (4 <= len(t) <= 120):
            continue
        try:
            imp = max(0.0, min(1.0, float(it.get("importance"))))
        except Exception:
            imp = 0.5
        kind = str(it.get("kind") or "event")
        if kind not in KINDS:
            kind = "event"
        meta = {"why": str(it.get("why") or "")[:80], "loc": str(loc or "")[:40],
                "judge": "llm"}
        if interpretation:
            meta.update(provenance, evidence_kind="action_reflection_memory", judged_kind=kind)
            i = _remember_linked(
                results, interpretation, text=t, kind="reflection", meta=meta, source="llm.judge", importance=imp, world="mud",
                event_id=interpretation["event_id"] + ":remember:" + str(index),
                ts=interpretation["meta"]["observed_at"])
        else:
            i = facade.put("events", t, kind=kind, meta=meta, source="llm.judge",
                           importance=imp, world="mud")
        if i:
            wrote.append({"id": i, "text": t, "importance": imp, "kind": kind})
    learned = _learn_items(d, list(results or [])[:6], provenance)
    if learned:
        wrote.extend(learned)
    return wrote or []


def _learn_items(d, results, provenance=None):
    """LLM 判断出的有效/无效行为：写 skills（计数兼容）与 lessons（有教训时）。"""
    from aqi.memory import facade
    out = []
    items = d.get("learn") or []
    for it in (items if isinstance(items, list) else [])[:4]:
        if not isinstance(it, dict):
            continue
        cmd = " ".join(str(it.get("cmd") or "").split())[:40]
        if len(cmd) < 2:
            continue
        works = it.get("works")
        matched = [r for r in results if isinstance(r, dict)
                   and " ".join(str(r.get("cmd") or "").split()) == cmd]
        if (type(works) is not bool or not matched
                or any(r.get("known") is not True or bool(r.get("ok")) != works for r in matched)):
            continue
        try:
            conf = max(0.0, min(1.0, float(it.get("confidence"))))
        except Exception:
            conf = 0.5
        lesson = str(it.get("lesson") or "")[:80]
        meta = {"works": works, "lesson": lesson, "judge": "llm",
                "ok": 1 if works else 0, "fail": 0 if works else 1}
        evidence = dict(provenance or {})
        if evidence:
            evidence["source_refs"] = [r["memory_id"] for r in matched]
            meta.update(evidence)
        facade.put("skills", cmd, kind="llm", meta=meta, source="llm.judge",
              conf=conf, importance=0.6, world="mud")
        out.append({"cmd": cmd, "works": works, "confidence": conf})
        if lesson:
            facade.put("lessons", f"{cmd}：{lesson}", kind="llm",
                  meta=dict(evidence, cmd=cmd, reason=lesson, judge="llm"),
                  source="llm.judge", importance=0.55, world="mud")
    return out


CHAT_SYS = """你在帮她回忆刚才这段群聊/私聊。只根据材料，不要编。
输出 JSON：
{"remember":[{"text":"一句第一人称的短记忆","kind":"event|person","importance":0.0-1.0,"why":"为什么值得记"}],
 "skip":"都不值得记就一句话"}
只记：对某个人的新认识、答应/被答应的事、她自己的经历和感受、以后用得上的信息。
不记：技术/修复/插件话题、别人之间的闲聊、重复的话、客套。最多 2 条。"""


def reflect_chat(lines, group="", private=False, llm=None,
                 source="llm.judge", extra_meta=None):
    """群聊/私聊后的记忆判断；可见性由调用方定，不交给 LLM。"""
    text = "\n".join(str(x) for x in (lines or [])[-8:])
    if len(text.strip()) < 10:
        return None
    if llm is None:
        from aqi.core import llmcfg
        llm = llmcfg.ask_system
    try:
        out = llm(CHAT_SYS, text, temp=0.4, max_tokens=300, module="memory_judge_chat",
                 side="chat")
    except Exception:
        return None
    try:
        d = json.loads(str(out)[str(out).find("{"):str(out).rfind("}") + 1])
    except Exception:
        return None
    items = d.get("remember")
    if not isinstance(items, list):
        return None
    from aqi.core import store as S
    from aqi.memory import facade
    vis = "private" if private else "public"
    wrote = []
    for it in items[:2]:
        if not isinstance(it, dict):
            continue
        t = " ".join(str(it.get("text") or "").split())
        if not (4 <= len(t) <= 120):
            continue
        try:
            imp = max(0.0, min(1.0, float(it.get("importance"))))
        except Exception:
            imp = 0.5
        meta = {"why": str(it.get("why") or "")[:80], "visibility": vis,
                "group_id": group or None, "judge": "llm"}
        if extra_meta:
            meta.update({k: v for k, v in extra_meta.items() if v is not None})
        i = facade.put("events", t, kind=str(it.get("kind") or "event")[:20], meta=meta,
                  source=source, importance=imp, world="qq")
        if i:
            wrote.append({"id": i, "text": t, "importance": imp, "visibility": vis})
    return wrote or []


def reflect_chat_async(lines, group="", private=False, llm=None, spawn=None, on_done=None,
                       source="llm.judge", extra_meta=None):
    """把一次对话后的记忆判断放到后台，不让发送路径等 LLM。

    spawn 可注入（测试里同步执行并回传结果）；默认守护线程，返回线程对象。
    为什么单独立这层：宿主钩子是 awaitable（AstrBot@4.29.3 star_manager.py:1435），
    阻塞调用必须离开事件循环；而调用点历史上被函数内 `import threading` 遮蔽，
    整段记忆写入静默失效（persona_live:778/816）。线程化收在这里，调用点只留一行。
    """
    def _run():
        out = None
        try:
            out = reflect_chat(lines, group=group, private=private, llm=llm,
                               source=source, extra_meta=extra_meta)
        except Exception:
            out = None
        if on_done is not None:
            try:
                on_done(out)
            except Exception:
                pass
        return out

    if spawn is not None:
        return spawn(_run)
    import threading
    th = threading.Thread(target=_run, daemon=True)
    th.start()
    return th
