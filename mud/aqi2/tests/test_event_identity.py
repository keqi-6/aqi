"""AQI-LIFE-20261102 1f-1: identity, not text, deduplicates occurrences.

All writes use a disposable database/runtime; no model or game service.
"""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from aqi.core import presence, runtime, store as S
from aqi.game import events
from aqi.memory import facade as M


class EventIdentityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="aqi-events-")
        self.stack = []
        for obj, name, value in ((S, "DB", self.temp.name + "/store.db"),
                                 (runtime, "BASE", self.temp.name),
                                 (presence, "LIFECYCLE", self.temp.name + "/lifecycle.json")):
            p = patch.object(obj, name, value)
            p.start()
            self.stack.append(p)
        self.embed = patch.dict(os.environ, AQI_EMBED_DISABLED="1")
        self.embed.start()

    def tearDown(self):
        self.embed.stop()
        for p in reversed(self.stack):
            p.stop()
        self.temp.cleanup()

    def rows(self):
        c = S._conn()
        try:
            return c.execute("SELECT * FROM docs ORDER BY id").fetchall()
        finally:
            c.close()

    def test_equal_text_different_occurrences_survive(self):
        a = M.remember_event("在桥头遇见甲", event_id="one", ts=1000)
        b = M.remember_event("在桥头遇见甲", event_id="two", ts=2000)
        self.assertNotEqual(a, b)
        self.assertEqual(len(self.rows()), 2)
        self.assertEqual(S.get(b)["meta"]["observed_at"], 2000)

    def test_calls_without_id_are_new_occurrences(self):
        self.assertNotEqual(M.remember_event("同样的回显"), M.remember_event("同样的回显"))

    def test_replay_keeps_entire_row_unchanged_and_does_not_resurrect(self):
        a = M.remember_event("在桥头遇见甲", event_id="one")
        M.forget(a)
        before = self.rows()
        self.assertEqual(M.remember_event("在桥头遇见甲", event_id="one", importance=0.9), a)
        self.assertEqual(before, self.rows())

    def test_same_id_changed_content_rejected(self):
        M.remember_event("听到甲说有水", source="甲", event_id="one", ts=123)
        before = self.rows()
        for kw in ({"text": "亲眼看到有水"}, {"source": "乙"}, {"ts": 124},
                   {"meta": {"claim": "changed"}}, {"kind": "inference"}):
            args = dict(text="听到甲说有水", source="甲", event_id="one", ts=123)
            args.update(kw)
            with self.assertRaises(S.EventConflict):
                M.remember_event(**args)
        self.assertEqual(before, self.rows())

    def test_scope_and_privacy(self):
        a = M.remember_event("同样的内容", event_id="one", world="mud")
        b = M.remember_event("同样的内容", event_id="one", world="qq",
                             meta={"visibility": "private"})
        self.assertNotEqual(a, b)
        with self.assertRaises(ValueError):
            M.remember_event("不该进入游戏", event_id="bad", world="mud",
                             meta={"visibility": "private"})

    def test_concurrent_first_open_and_replay(self):
        ready = threading.Barrier(8)
        def write(_):
            ready.wait(timeout=5)
            return M.remember_event("同一回显并发投递", event_id="parallel", ts=1000)
        with ThreadPoolExecutor(max_workers=8) as pool:
            ids = list(pool.map(write, range(8)))
        self.assertEqual(len(set(ids)), 1)
        self.assertEqual(len(self.rows()), 1)

    def test_old_schema_migration_preserves_legacy_rows(self):
        c = sqlite3.connect(S.DB)
        c.execute("""CREATE TABLE docs(id INTEGER PRIMARY KEY AUTOINCREMENT,
          ns TEXT NOT NULL,kind TEXT,text TEXT NOT NULL,meta TEXT,source TEXT,conf REAL,
          importance REAL,created REAL,updated REAL,access TEXT,status TEXT,
          supersedes INTEGER,embedding TEXT,world TEXT)""")
        c.execute("INSERT INTO docs VALUES(1,'events','event','旧经历','{}','old',.6,.5,1,1,'[]','active',0,'','mud')")
        c.commit()
        before = c.execute("SELECT * FROM docs").fetchall()
        c.close()
        self.assertIsNone(S.get(1)["event_id"])
        self.assertEqual(self.rows()[0][:-1], before[0])
        new = M.remember_event("旧经历", event_id="new")
        self.assertNotEqual(new, 1)

    def test_facts_keep_legacy_dedup_and_cannot_mutate_identified_events(self):
        a = M.remember_fact("井里有水")
        self.assertEqual(a, M.remember_fact("井里有水"))
        e = M.remember_event("同文事件", event_id="one", ts=1000)
        before = S.get(e)
        old = M.put("events", "同文事件", world="mud")
        self.assertNotEqual(old, e)
        self.assertEqual(S.get(e), before)

    def test_unknown_preserves_full_raw_and_identity_in_retrieval_export(self):
        raw = "原始回显\n" * 250
        e = M.remember_action("drink hulu", known=False, ok=True, raw=raw,
                              event_id="receipt", ts=0)
        g = S.get(e)
        self.assertEqual(g["meta"]["raw"], raw)
        self.assertFalse(g["meta"]["ok"])
        self.assertFalse(g["meta"]["known"])
        self.assertEqual(g["meta"]["observed_at"], 0)
        self.assertEqual(M.recall("drink hulu")[0]["event_id"], "receipt")
        path = self.temp.name + "/export.jsonl"
        S.export_jsonl(path)
        exported = json.loads(Path(path).read_text())
        self.assertEqual(exported["event_id"], "receipt")
        self.assertEqual(exported["world"], "mud")

    def test_result_replay_from_saved_json_is_idempotent(self):
        rows = [{"cmd": "look", "known": False, "raw": "未明谷\n> ", "loc": "未明谷"}]
        events.remember_results({}, rows)
        before = self.rows()
        runtime.save("world", {"last_command_results": rows})
        recovered = runtime.load("world")["last_command_results"]
        events.remember_results({}, recovered)
        self.assertEqual(self.rows(), before)

    def test_transaction_failure_before_commit_rolls_back(self):
        real = S._conn
        class FailingCommit:
            def __init__(self): self.c = real()
            def __getattr__(self, name): return getattr(self.c, name)
            def commit(self): raise OSError("injected disk failure")
        with patch.object(S, "_conn", FailingCommit):
            with self.assertRaises(OSError):
                M.remember_event("提交前中断", event_id="crash")
        self.assertEqual(self.rows(), [])
        M.remember_event("提交前中断", event_id="crash")
        self.assertEqual(len(self.rows()), 1)

    def test_commit_succeeds_but_ack_is_lost_replay_does_not_duplicate(self):
        real = S._conn
        class LostAck:
            def __init__(self): self.c = real()
            def __getattr__(self, name): return getattr(self.c, name)
            def commit(self):
                self.c.commit()
                raise OSError("lost acknowledgement")
        with patch.object(S, "_conn", LostAck):
            with self.assertRaises(OSError):
                M.remember_event("提交后确认丢失", event_id="crash")
        before = self.rows()
        M.remember_event("提交后确认丢失", event_id="crash")
        self.assertEqual(self.rows(), before)
        self.assertEqual(len(before), 1)

    def test_controlled_memory_error_stops_instead_of_silent_loss(self):
        rows = [{"cmd": "look", "raw": "回显"}]
        with presence.run_scope({}, lambda: None), patch.object(M, "remember_action", side_effect=OSError):
            with self.assertRaises(presence.RunStopped) as error:
                events.remember_results({}, rows)
        self.assertEqual(error.exception.reason, "storage_fault")

    def test_action_identity_exists_before_send_and_survives_checkpoint(self):
        from aqi.game.action_runner import run_commands
        world, seen = {}, []
        raw = "未明谷\n" * 250
        def send(cmd):
            saved = runtime.load("world")["last_command_results"][-1]
            self.assertEqual(saved["stage"], "prepared")
            seen.append(saved["event_id"])
            return raw
        def observe(full=False):
            return {"location": "未明谷"}, ""
        with presence.run_scope(world, lambda: runtime.save("world", world)), \
                patch.object(presence, "boundary"):
            _, _, results = run_commands(["look", "look"], {}, world, send, observe)
        self.assertEqual([r["event_id"] for r in results], seen)
        self.assertNotEqual(seen[0], seen[1])
        self.assertTrue(all(r["raw"] == raw for r in results))
        saved = runtime.load("world")["last_command_results"]
        self.assertEqual(saved, json.loads(json.dumps(results)))

    def test_interruption_after_receipt_keeps_identity_and_full_raw(self):
        from aqi.game.action_runner import run_commands
        world = {}
        raw = "未完成的真实回显\n" * 100
        def stop(full=False):
            raise presence.RunStopped("budget_paused")
        with presence.run_scope(world, lambda: runtime.save("world", world)), \
                patch.object(presence, "boundary"):
            with self.assertRaises(presence.RunStopped):
                run_commands(["look"], {}, world, lambda cmd: raw, stop)
        saved = runtime.load("world")["last_command_results"][0]
        self.assertTrue(saved["event_id"])
        self.assertEqual(saved["stage"], "received")
        self.assertEqual(saved["raw"], raw)
        self.assertFalse(saved["known"])

    def test_invalid_identity_rejected(self):
        for identity in ("", " ", 123, "x" * 201):
            with self.assertRaises(ValueError):
                M.remember_event("有效内容", event_id=identity)
        with self.assertRaises(ValueError):
            M.remember_event("有效内容", event_id="one", meta={"event_id": "two"})
        self.assertEqual(self.rows(), [])

    def test_legacy_metadata_id_is_accepted_without_second_identity(self):
        i = M.remember_event("已有调用方编号", meta={"event_id": "legacy"})
        self.assertEqual(i, M.remember_event("已有调用方编号", event_id="legacy"))
        self.assertEqual(S.get(i)["event_id"], "legacy")
        self.assertNotIn("event_id", S.get(i)["meta"])


if __name__ == "__main__":
    unittest.main()
