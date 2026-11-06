"""观察来源记录与动作后的事件发布：复用同一情景记忆库。"""
from aqi.memory import facade
from aqi.core import presence, runtime
import hashlib, json, time
from uuid import uuid4


def remember_task_receipt(receipt):
    """任务查询原文先落库；提示展示和任务完成判断仍由原消费者负责。"""
    raw = str(receipt.get("raw") or "")
    if not raw:
        return None
    receipt.setdefault("event_id", uuid4().hex)
    receipt.setdefault("received_at", time.time())
    try:
        memory_id = facade.remember_event(
            "任务查询回显（混合来源，未分类）：" + raw,
            world="mud", source="mud.task_query", kind="receipt",
            meta={"raw": raw, "cmd": "jq", "evidence_kind": "task_query_receipt",
                  "source_kind": "mixed_unclassified"},
            event_id=receipt["event_id"], ts=receipt["received_at"])
    except Exception as error:
        if presence.active():
            raise presence.RunStopped("storage_fault", type(error).__name__) from error
        raise
    receipt["memory_id"] = memory_id
    return memory_id


def task_receipt_source(receipt, hint):
    """仅复用与当前展示提示绑定的回执；旧缓存不按同文猜来源。"""
    if not receipt or not hint:
        return None
    try:
        from aqi.core import store
        from aqi.mind.hint import query_text
        if receipt.get("hint") != hint:
            return None
        if type(receipt.get("memory_id")) is not int:
            raise ValueError("invalid task receipt id")
        row = store.get(receipt["memory_id"])
        if (not row or row["ns"] != "events" or row["kind"] != "receipt"
                or row["world"] != "mud" or row["source"] != "mud.task_query"
                or row["status"] != "active" or not row["event_id"]
                or row["event_id"] != receipt.get("event_id")
                or row["meta"].get("evidence_kind") != "task_query_receipt"
                or row["meta"].get("observed_at") != receipt.get("received_at")):
            raise ValueError("task receipt reference differs from persisted source")
        if query_text(row["meta"]["raw"]) != hint:
            raise ValueError("task hint differs from persisted receipt text")
        return {k: receipt[k] for k in ("memory_id", "event_id", "received_at")}
    except Exception as error:
        # refresh的旧外层兼容异常处理不能把来源损坏吞成无任务。
        raise presence.RunStopped("storage_fault", type(error).__name__) from error


def _task_completion_identity(q):
    return "quest-completion:" + hashlib.sha256(q["source"]["event_id"].encode()).hexdigest()


def remember_task_completion(q, conn=None):
    """解析所得完成记录引用原回执；独立身份只保证这条记忆重投不双写。"""
    source = q["source"]
    identity = _task_completion_identity(q)
    try:
        return facade.remember_event(
            f"完成了一次任务：{q.get('name')}", world="mud", source="mud.quest_completion",
            importance=0.75, refs=[source["memory_id"]], event_id=identity,
            ts=source["received_at"],
            meta={"evidence_kind": "task_completion_interpretation", "source_kind": "derived",
                  "interpretation_kind": q["interpretation_kind"], "hint": q["raw"],
                  "task_name": q.get("name") or ""}, conn=conn)
    except Exception as error:
        raise presence.RunStopped("storage_fault", type(error).__name__) from error


def _validate_task_record(record):
    if (not isinstance(record, dict) or record.get("version") != 1
            or record.get("type") != "quest_completion" or record.get("consumer") != runtime.TASK_COMPLETION):
        raise ValueError("invalid task completion record")
    q = record["quest"]
    if (not isinstance(q, dict) or not q.get("finished") or not q.get("has_task")
            or q.get("provenance_status") != "linked"
            or q.get("interpretation_kind") not in ("model", "fallback")):
        raise ValueError("invalid completed task interpretation")
    return q


def _persist_task_record(record):
    q = _validate_task_record(record)
    source = task_receipt_source(dict(q["source"], hint=q["raw"]), q["raw"])
    if not source:
        raise ValueError("task completion requires a query source")
    c = runtime._db()
    try:
        c.execute("BEGIN IMMEDIATE")
        previous = runtime.find_projection(runtime.TASK_COMPLETION, [source["memory_id"]], conn=c)
        if previous is None:
            if c.execute("SELECT 1 FROM docs WHERE ns='events' AND world='mud' AND event_id=?",
                         (_task_completion_identity(q),)).fetchone():
                raise runtime.ProjectionConflict("legacy completion has no recoverable consumer record")
            previous = runtime.enqueue_projection(runtime.TASK_COMPLETION, [source["memory_id"]],
                                                  record, created=record["created"], conn=c)
        c.commit()
        return previous
    except BaseException:
        c.rollback()
        raise
    finally:
        c.close()


def _apply_task_completion(record):
    from aqi.mind import jqexp
    from aqi.social import affect
    q = _validate_task_record(record)
    remember_task_completion(q, conn=runtime.projection_connection())
    jqexp.on_done()
    affect.feel("play", 0.08, "任务做完了")
    affect.feel("seeking", 0.05, "任务做完了")


def resume_task_record(world):
    """固定输入恢复完成状态及引用通知；不查询游戏、不调用模型。"""
    if not runtime.database_states():
        return 0
    try:
        pending = world.get("quest_record_pending")
        pending_id = _persist_task_record(pending) if "quest_record_pending" in world else None
        replay_social()
        c = runtime._db()
        try:
            rows = c.execute("SELECT id,payload FROM state_projections WHERE consumer=? AND applied=1 ORDER BY id",
                             (runtime.TASK_COMPLETION,)).fetchall()
        finally:
            c.close()
        if pending_id is not None and pending_id not in {row[0] for row in rows}:
            raise ValueError("pending task projection was not applied")
        n = 0
        for projection_id, encoded in rows:
            cursor = int(world.get("quest_completion_cursor") or 0)
            if projection_id <= cursor and projection_id != pending_id:
                continue
            record = json.loads(encoded)
            q = _validate_task_record(record)
            # 由旧快照恢复时也先保存待办；游标已前进而通知未写成时仍可重试。
            if world.get("quest_record_pending") != record:
                world["quest_record_pending"] = record
                presence.checkpoint()
            if projection_id > cursor:
                from aqi.mind import questflow
                questflow.clear(world)
                world["quest"] = q
                world["quest_done"] = int(world.get("quest_done") or 0) + 1
                world.setdefault("notices", []).append(f"任务做完了：{q.get('name')}，可以回去复命")
                world["quest_completion_cursor"] = projection_id
                presence.checkpoint()
                n += 1
            # DB事务已提交；通知身份复用同一完成记忆，不能创建另一份事实。
            from aqi.core import store
            c = store._conn()
            try:
                memory = c.execute("SELECT id FROM docs WHERE ns='events' AND world='mud' AND event_id=?",
                                   (_task_completion_identity(q),)).fetchone()
            finally:
                c.close()
            if not memory:
                raise ValueError("committed task completion memory missing")
            import bus
            bus.push("mud", "quest_done", q.get("name", ""), type="task", salience=0.8,
                     id=_task_completion_identity(q), once=True,
                     refs=[memory[0]], source_refs=[q["source"]["memory_id"]])
            world.pop("quest_record_pending")
            presence.checkpoint()
        if "quest_record_pending" in world:
            world.pop("quest_record_pending")
            presence.checkpoint()
        return n
    except Exception as error:
        raise presence.RunStopped("storage_fault", type(error).__name__) from error


def complete_task(world, q):
    """完成输入先存world检查点，再进入既有队列；已登记来源沿用首次解释。"""
    try:
        resume_task_record(world)
        record = {"version": 1, "type": "quest_completion", "consumer": runtime.TASK_COMPLETION,
                  "quest": q, "created": time.time()}
        world["quest_record_pending"] = json.loads(runtime._json(record))
        presence.checkpoint()
        resume_task_record(world)
        return world["quest"]
    except Exception as error:
        raise presence.RunStopped("storage_fault", type(error).__name__) from error


def remember_observation(state):
    """保存决策前收到的观察帧；混合回显不是已确认的环境事实。

    身份和接收时间留在帧中供序列化后重投；不以文本去重，也不触发动作消费者。
    原始回显独立于Observer回填的状态，look失败时不把旧地点冒充新观测。
    """
    raw = str(state.get("raw") or "")
    if not raw.strip():
        return None
    state.setdefault("observation_event_id", uuid4().hex)
    state.setdefault("observation_received_at", time.time())
    look_ok = bool(state.get("look_ok"))
    meta = {"evidence_kind": "observation_receipt", "source_kind": "mixed_unclassified",
            "raw": raw, "look_ok": look_ok, "body_fresh": bool(state.get("body_fresh")),
            "loc": str(state.get("room") or state.get("location") or "") if look_ok else ""}
    try:
        memory_id = facade.remember_event(
            "观察回显（混合来源，未分类）：" + raw, world="mud", source="mud.observation",
            kind="observation", meta=meta, event_id=state["observation_event_id"],
            ts=state["observation_received_at"])
    except Exception as error:
        if presence.active():
            raise presence.RunStopped("storage_fault", type(error).__name__) from error
        raise
    state["observation_memory_id"] = memory_id
    return memory_id


def publish_action(world, ok, what, cmds, loc, allout="", results=None):
    try:
        import bus
        from aqi.game.result import learning_results
        rows = learning_results(cmds, results, ok=ok)
        status = ("结果未知" if not rows or any(not r["known"] for r in rows)
                  else "成功" if all(r["ok"] for r in rows) else "失败")
        bus.push("mud", "act", f"{what} -> {status}", loc, type="action", salience=0.4)
    except Exception:
        pass
    try:
        if what:
            from aqi.mind import workspace
            workspace.offer("mud", what or "在江湖里", 0.5, "mud")
    except Exception:
        pass
def remember_results(world, results, loc="", conn=None):
    """逐命令写情景；旧 publish_action 的整轮聚合写退役，避免双写。

    R1：地点优先用**每条命令自己的** `loc`（执行后的房间），只有没带才退回整批值。
    历史：12:01 `buy Gang jian → east` 把买剑记成了「在集镇小道」。
    """
    n = 0
    for r in (results or []):
        if not isinstance(r, dict):
            continue
        _loc = r.get("loc") or loc
        r["loc"] = _loc
        # 旧结果只有在入口补一次编号；调用方保存这份结果后才能跨进程重投。
        r.setdefault("event_id", uuid4().hex)
        r.setdefault("observed_at", time.time())
        if conn is None:
            presence.checkpoint()
        try:
            memory_id = facade.remember_action(
                    r.get("cmd"), ok=bool(r.get("ok")),
                    known=bool(r.get("known", False)),
                    changes=r.get("changes") or {}, raw=r.get("raw") or "",
                    loc=_loc, event_id=r["event_id"], ts=r["observed_at"],
                    **({"conn": conn} if conn is not None else {}))
            if memory_id:
                r["memory_id"] = memory_id
                n += 1
        except Exception as error:
            if presence.active():
                raise presence.RunStopped("storage_fault", type(error).__name__) from error
            raise
    return n


def _apply_social(payload):
    """解释已保存操作或固定输入；不读当前目标、游戏或模型。"""
    from aqi.social import affect, people
    if payload.get("type") == "quest_completion":
        return _apply_task_completion(payload)
    if payload.get("version") == 2:
        payload = {"version": 1, "ops": _input_ops(payload["consumer"], payload["input"])}
    if payload.get("version") != 1 or not isinstance(payload.get("ops"), list):
        raise ValueError("unsupported social projection")
    for op in payload["ops"]:
        kind = op.get("op")
        args = op.get("args") or {}
        if kind == "feel":
            if args.get("system") not in affect.SYS:
                raise ValueError("unknown affect system")
            affect.feel(**args)
        elif kind == "affect":
            affect.apply(**args)
        elif kind == "person":
            people.touch(**args)
        elif kind == "appraisal":
            runtime.save("last_appraisal", args)
        else:
            raise ValueError("unsupported social operation")


def replay_social():
    """启动时仅补做已保存的社会状态投影；不可重跑旧_record。"""
    if not runtime.database_states():
        return 0
    try:
        return sum(runtime.apply_projection(i, _apply_social) for i in runtime.pending_projections())
    except Exception as error:
        raise presence.RunStopped("storage_fault", type(error).__name__) from error


def _input_ops(consumer, inputs):
    from aqi.game import learning, context_learning
    from aqi.social import affect
    from aqi.mind import growth
    builders = {"mud.action.appraisal.v1": learning.appraisal_ops,
                "mud.action.context.v1": context_learning.social_ops,
                "mud.plugin.affect_react.v1": affect.action_ops,
                "mud.action.death.v1": growth.death_social_ops}
    if consumer not in builders or not isinstance(inputs, dict):
        raise ValueError("unsupported fixed social input")
    return builders[consumer](**inputs)


def _persist_social(results, jobs, loc="", created=None):
    """来源与全部消费任务同事务；调用者只在提交后才能应用状态。"""
    c = runtime._db()
    try:
        c.execute("BEGIN IMMEDIATE")
        remember_results({}, results, loc, conn=c)
        refs = [r["memory_id"] for r in results]
        bundle = runtime.projection_bundle(refs, c)
        ids = []
        for consumer, payload in jobs:
            previous = runtime.find_projection(consumer, refs, conn=c)
            if previous is None:
                if bundle is not None and consumer not in bundle:
                    # 重投不能因为插件后来启用而给旧事件增加消费者。
                    ids.append(None)
                    continue
                # 旧回调接口只兼容原有调用；生产入口均持久化固定输入。
                value = payload() if callable(payload) else payload
                if value.get("version") == 2 and value.get("consumer") != consumer:
                    raise ValueError("fixed input consumer differs from queue consumer")
                previous = runtime.enqueue_projection(consumer, refs, value, conn=c, created=created)
            ids.append(previous)
        c.commit()
        return ids
    except BaseException:
        c.rollback()
        raise
    finally:
        c.close()


def project_social_input(results, consumer, inputs, loc=""):
    """独立消费者也在一个事务中保存来源和可恢复输入。"""
    if not results:
        return None
    try:
        payload = {"version": 2, "consumer": consumer, "input": inputs}
        projection_id = _persist_social(results, [(consumer, payload)], loc)[0]
        replay_social()
        return projection_id
    except Exception as error:
        raise presence.RunStopped("storage_fault", type(error).__name__) from error


def project_social(results, consumer, build_ops, loc=""):
    """兼容已保存操作的旧调用方；来源/入队共享一个提交。"""
    if not results:
        return None
    try:
        projection_id = _persist_social(results, [(consumer, lambda: {
            "version": 1, "ops": build_ops()})], loc)[0]
        replay_social()
        return projection_id
    except Exception as error:
        raise presence.RunStopped("storage_fault", type(error).__name__) from error


def _context_jobs(world, st, after, what, cmds, raw, reg, results):
    from aqi.game.context_learning import social_input
    from aqi.mind.growth import DEATH
    inputs = social_input(world, st, after, what, cmds, results)
    jobs = []
    if any(k in str(raw or "") for k in DEATH):
        jobs.append(("mud.action.death.v1", {"dead": True}))
    # 冻结事件发生时是否启用该插件；恢复不加载插件或执行on_start。
    if inputs["known"] and reg is not None and any(
            p.name == "affect_react" and p.enabled and "on_action" in (p.manifest.get("hooks") or [])
            for p in reg.plugins):
        jobs.append(("mud.plugin.affect_react.v1", {
            "pre": st.get("hp_num") or {}, "post": after.get("hp_num") or {}, "ok": inputs["ok"]}))
    jobs.append(("mud.action.context.v1", inputs))
    return jobs


def _remember_social(world, results, jobs, loc):
    if not results:
        return
    try:
        # 编号及输入先存既有world检查点，覆盖同库提交前的真实进程中断。
        for row in results:
            row.setdefault("event_id", uuid4().hex)
            row.setdefault("observed_at", time.time())
            row["loc"] = row.get("loc") or loc
        bundle = [consumer for consumer, _ in jobs]
        payloads = [(consumer, {"version": 2, "consumer": consumer, "input": inputs, "bundle": bundle})
                    for consumer, inputs in jobs]
        record = {"version": 1, "results": results, "jobs": payloads,
                  "loc": loc, "created": time.time()}
        # JSON往返切断world/身体字典的可变引用，同时拒绝NaN。
        record = json.loads(runtime._json(record))
        world["social_record_pending"] = record
        presence.checkpoint()
        _persist_social(record["results"], record["jobs"], loc, record["created"])
        for original, saved in zip(results, record["results"]):
            original["memory_id"] = saved["memory_id"]
        replay_social()
        world.pop("social_record_pending", None)
        presence.checkpoint()
    except Exception as error:
        raise presence.RunStopped("storage_fault", type(error).__name__) from error


def remember_social_action(world, st, after, what, cmds, raw, loc, reg, results):
    """_record第一写入边界：一次登记基础评价及全部社会消费者。"""
    from aqi.game.turn import turn_status
    try:
        status = turn_status(results)
        jobs = [("mud.action.appraisal.v1", {
            "turn_ok": not status["failures"], "progress_ok": status["progress_ok"]})]
        jobs.extend(_context_jobs(world, st, after, what, cmds, raw, reg, results))
        _remember_social(world, results, jobs, loc)
    except Exception as error:
        raise presence.RunStopped("storage_fault", type(error).__name__) from error


def remember_social_context(world, st, after, what, cmds, raw, loc, reg, results):
    """上下文入口独立使用时，同样先登记全部社会副作用。"""
    try:
        _remember_social(world, results, _context_jobs(world, st, after, what, cmds, raw, reg, results), loc)
    except Exception as error:
        raise presence.RunStopped("storage_fault", type(error).__name__) from error


def resume_social_record(world):
    """仅恢复已存的社会记录检查点；不重跑_record或发送动作。"""
    record = world.get("social_record_pending")
    if record is None:
        return 0
    try:
        if (not isinstance(record, dict) or record.get("version") != 1
                or not record.get("results") or not record.get("jobs")):
            raise ValueError("invalid pending social record")
        _persist_social(record["results"], record["jobs"], record["loc"], record["created"])
        n = replay_social()
        world.pop("social_record_pending")
        presence.checkpoint()
        return n
    except Exception as error:
        raise presence.RunStopped("storage_fault", type(error).__name__) from error
