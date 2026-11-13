"""Action reflections are interpretations of identified receipts, not new facts."""
import copy
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from aqi.core import presence, runtime, store
from aqi.game import events
from aqi.memory import facade, judge


class ReflectionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="aqi-reflection-")
        self.addCleanup(self.temp.cleanup)
        self.enter = patch.multiple(runtime, INSTANCE=self.temp.name, BASE=self.temp.name)
        self.enter.start()
        self.addCleanup(self.enter.stop)
        self.db = patch.object(store, "DB", os.path.join(self.temp.name, "data/store.db"))
        self.db.start()
        self.addCleanup(self.db.stop)
        self.calls = []
        self.payload = {"remember": [{"text": "溪边试过装水，下次还要核对回显", "kind": "lesson", "importance": .8}],
                        "learn": []}

    def llm(self, system, material, **kwargs):
        self.calls.append(material)
        return json.dumps(self.payload, ensure_ascii=False)

    def action(self, cmd="fill hulu", known=True, ok=True, raw="你将葫芦装满清水。", identity="a"):
        rows = [{"cmd": cmd, "known": known, "ok": ok, "raw": raw, "loc": "未明谷",
                 "changes": {}, "event_id": identity, "observed_at": 100.0}]
        events.remember_results({}, rows, "未明谷")
        return rows

    def reflect(self, rows, **kwargs):
        return judge.reflect_turn({}, rows, "被污染的房间", "未发生的买剑成功", llm=kwargs.get("llm", self.llm))

    def rows(self, ns="events", source=None):
        c = store._conn()
        try:
            ids = c.execute("SELECT id FROM docs WHERE ns=? ORDER BY id", (ns,)).fetchall()
        finally:
            c.close()
        return [r for r in (store.get(i[0]) for i in ids) if source is None or r["source"] == source]

    def snapshot(self):
        c = store._conn()
        try:
            return c.execute("SELECT * FROM docs ORDER BY id").fetchall()
        finally:
            c.close()

    def test_derived_memory_links_output_and_original_action(self):
        action = self.action()
        out = self.reflect(action)
        row = store.get(out[0]["id"])
        self.assertEqual(row["meta"].get("source_kind"), "derived")
        self.assertEqual(row["meta"].get("source_refs"), [action[0]["memory_id"]])
        interpretation = store.get(row["meta"]["refs"][0])
        self.assertEqual(interpretation["kind"], "reflection")
        self.assertEqual(interpretation["meta"]["refs"], [action[0]["memory_id"]])
        self.assertEqual(json.loads(interpretation["meta"]["raw"]), self.payload)

    def test_materials_are_rebuilt_from_persisted_receipts(self):
        action = self.action()
        action[0].update(raw="假的奖励", cmd="buy sword", known=False, loc="假地点")
        self.reflect(action)
        material = self.calls[0]
        self.assertIn("你将葫芦装满清水", material)
        self.assertIn("fill hulu", material)
        for false_text in ("假的奖励", "buy sword", "假地点", "未发生的买剑", "被污染的房间"):
            self.assertNotIn(false_text, material)

    def test_same_sources_reuse_output_without_model_or_row_changes(self):
        action = self.action()
        first = self.reflect(action)
        before = self.snapshot()
        self.payload["remember"][0]["text"] = "后来模型想编的新故事"
        second = self.reflect(copy.deepcopy(action))
        self.assertEqual(first, second)
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(before, self.snapshot())

    def test_equal_text_new_action_has_separate_interpretation_and_memory(self):
        first = self.reflect(self.action(identity="a"))
        second = self.reflect(self.action(identity="b"))
        self.assertNotEqual(first[0]["id"], second[0]["id"])
        self.assertEqual(len(self.calls), 2)

    def test_missing_source_is_skipped_without_model_or_new_rows(self):
        action = self.action()
        action[0].pop("memory_id")
        before = self.snapshot()
        self.assertIsNone(self.reflect(action))
        self.assertEqual(self.calls, [])
        self.assertEqual(before, self.snapshot())

    def test_identity_mismatch_is_storage_fault(self):
        action = self.action()
        action[0]["event_id"] = "forged"
        with self.assertRaises(presence.RunStopped):
            self.reflect(action)
        self.assertEqual(self.calls, [])

    def test_non_action_source_is_rejected(self):
        action = self.action()
        action[0]["memory_id"] = facade.remember_event("其他模型推测", source="llm.judge", world="mud",
                                                       event_id="a-model", kind="reflection")
        action[0]["event_id"] = "a-model"
        with self.assertRaises(presence.RunStopped):
            self.reflect(action)

    def test_output_storage_failure_blocks_memory_and_learning(self):
        action = self.action()
        self.payload["learn"] = [{"cmd": "fill hulu", "works": True, "lesson": "可装水"}]
        before = self.snapshot()
        with patch.object(facade, "remember_event", side_effect=OSError("disk full")):
            with self.assertRaises(presence.RunStopped):
                self.reflect(action)
        self.assertEqual(before, self.snapshot())

    def test_bad_json_is_archived_without_derived_items_and_not_requeried(self):
        action = self.action()
        calls = []
        def bad(*args, **kw):
            calls.append(1)
            return "not JSON"
        self.assertIsNone(self.reflect(action, llm=bad))
        self.assertEqual(len(self.rows(source="llm.judge.output")), 1)
        self.assertEqual(self.rows(source="llm.judge"), [])
        self.assertIsNone(self.reflect(action, llm=bad))
        self.assertEqual(calls, [1])

    def test_retry_after_memory_failure_uses_saved_output(self):
        action = self.action()
        original = facade.remember_event
        def fail_memory(text, *a, **kw):
            if kw.get("source") == "llm.judge":
                raise OSError("derived write failed")
            return original(text, *a, **kw)
        with patch.object(facade, "remember_event", side_effect=fail_memory):
            with self.assertRaises(presence.RunStopped):
                self.reflect(action)
        out = self.reflect(action)
        self.assertEqual(len(out), 1)
        self.assertEqual(len(self.calls), 1)

    def test_unknown_ok_true_is_not_presented_as_success_or_learned(self):
        action = self.action(cmd="look", known=False, ok=True, raw="未明谷 - 山谷")
        self.payload = {"remember": [], "learn": [{"cmd": "look", "works": True, "lesson": "成功学会"}]}
        self.assertEqual(self.reflect(action), [])
        self.assertIn("look -> 未知", self.calls[0])
        self.assertEqual(self.rows("skills"), [])
        self.assertEqual(self.rows("lessons"), [])

    def test_unknown_cannot_be_learned_as_failure_either(self):
        action = self.action(known=False, ok=False)
        self.payload = {"remember": [], "learn": [{"cmd": "fill hulu", "works": False, "lesson": "失败了"}]}
        self.assertEqual(self.reflect(action), [])
        self.assertEqual(self.rows("skills"), [])

    def test_invented_or_opposite_action_result_is_not_learned(self):
        action = self.action(known=True, ok=False, raw="你不能这样做。")
        self.payload = {"remember": [], "learn": [{"cmd": "buy sword", "works": True},
                                                   {"cmd": "fill hulu", "works": True}]}
        self.assertEqual(self.reflect(action), [])
        self.assertEqual(self.rows("skills"), [])

    def test_truthy_string_is_not_a_boolean_outcome(self):
        action = self.action()
        self.payload = {"remember": [], "learn": [{"cmd": "fill hulu", "works": "false"}]}
        self.assertEqual(self.reflect(action), [])
        self.assertEqual(self.rows("skills"), [])

    def test_known_success_and_failure_keep_evidence_links(self):
        for index, ok in enumerate((True, False)):
            action = self.action(cmd="test action " + str(index), ok=ok, identity=str(index))
            self.payload = {"remember": [], "learn": [{"cmd": action[0]["cmd"], "works": ok,
                                                        "lesson": "明确结果" + str(index)}]}
            self.assertEqual(self.reflect(action)[0]["works"], ok)
        self.assertEqual(len(self.rows("skills")), 2)
        self.assertEqual(len(self.rows("lessons")), 2)
        for row in self.rows("skills") + self.rows("lessons"):
            self.assertTrue(row["meta"].get("refs"))
            self.assertTrue(row["meta"].get("source_refs"))

    def test_conflicting_repetitions_of_command_do_not_claim_one_outcome(self):
        action = self.action(identity="a") + self.action(ok=False, raw="你不能这样做。", identity="b")
        self.payload = {"remember": [], "learn": [{"cmd": "fill hulu", "works": True}]}
        self.assertEqual(self.reflect(action), [])
        self.assertEqual(self.rows("skills"), [])

    def test_hidden_seventh_command_cannot_supply_learning(self):
        action = []
        for i in range(7):
            action += self.action(cmd="test " + str(i), identity=str(i))
        self.payload = {"remember": [], "learn": [{"cmd": "test 6", "works": True}]}
        self.assertEqual(self.reflect(action), [])
        self.assertEqual(self.rows("skills"), [])

    def test_production_round_end_uses_identified_last_results(self):
        import brain
        action = self.action()
        world = {"last_command_results": action, "last_state": {"location": "假地点"}, "last_out": "假奖励"}
        with patch("aqi.core.llmcfg.ask_system", side_effect=self.llm), patch.object(brain, "_save_world"):
            brain._run_loop(0, world)
        row = store.get(world["memory_judge"][0]["id"])
        self.assertEqual(row["meta"]["source_refs"], [action[0]["memory_id"]])
        self.assertNotIn("假奖励", self.calls[0])

    def test_invalidated_source_is_not_reused_or_resurrected(self):
        action = self.action()
        facade.invalidate(action[0]["memory_id"])
        with self.assertRaises(presence.RunStopped):
            self.reflect(action)
        self.assertEqual(self.calls, [])
        self.assertEqual(store.get(action[0]["memory_id"])["status"], "invalid")

    def test_invalidated_output_is_not_reused_or_resurrected(self):
        action = self.action()
        self.reflect(action)
        output = self.rows(source="llm.judge.output")[0]
        facade.invalidate(output["id"])
        before = self.snapshot()
        with self.assertRaises(presence.RunStopped):
            self.reflect(action)
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(before, self.snapshot())

    def test_wrong_receipt_time_is_rejected(self):
        action = self.action()
        action[0]["observed_at"] += 1
        with self.assertRaises(presence.RunStopped):
            self.reflect(action)
        self.assertEqual(self.calls, [])

    def test_model_failure_does_not_create_output_or_new_memories(self):
        action = self.action()
        before = self.snapshot()
        def unavailable(*args, **kw):
            raise RuntimeError("no model configured")
        self.assertIsNone(self.reflect(action, llm=unavailable))
        self.assertEqual(before, self.snapshot())

    def test_legacy_interface_preserves_memories_but_unknown_learning_is_blocked(self):
        self.payload["learn"] = [{"cmd": "look", "works": True}]
        with patch.object(runtime, "INSTANCE", ""):
            out = self.reflect([{"cmd": "look", "known": False, "ok": True}])
        self.assertEqual(len(out), 1)
        self.assertEqual(self.rows("skills"), [])
        self.assertEqual(self.rows(source="llm.judge.output"), [])

    def test_model_action_kind_cannot_become_a_real_action_projection_source(self):
        self.payload["remember"][0]["kind"] = "action"
        out = self.reflect(self.action())
        self.assertEqual(out[0]["kind"], "action")
        with self.assertRaises(ValueError):
            runtime.enqueue_projection("mud.action.appraisal.v1", [out[0]["id"]],
                                       {"version": 2, "input": {"turn_ok": True}})

    def test_source_invalidated_during_model_call_blocks_output_and_memories(self):
        action = self.action()
        def invalidates(system, material, **kw):
            facade.invalidate(action[0]["memory_id"])
            return self.llm(system, material, **kw)
        with self.assertRaises(presence.RunStopped):
            self.reflect(action, llm=invalidates)
        self.assertEqual(self.rows(source="llm.judge.output"), [])
        self.assertEqual(self.rows(source="llm.judge"), [])

    def test_output_invalidated_before_memory_publish_blocks_new_memory(self):
        action = self.action()
        original = store.get
        def invalidates(memory_id):
            row = original(memory_id)
            if row and row["source"] == "llm.judge.output":
                facade.invalidate(memory_id)
            return row
        with patch.object(store, "get", side_effect=invalidates):
            with self.assertRaises(presence.RunStopped):
                self.reflect(action)
        self.assertEqual(self.rows(source="llm.judge"), [])


if __name__ == "__main__":
    unittest.main()
