"""AQI-LIFE-20261102 1f-2b-1: source-to-consumer crash recovery."""
from concurrent.futures import ThreadPoolExecutor
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from aqi.core import presence, runtime, store
from aqi.game import events
from aqi.social import people

MUD = Path(__file__).resolve().parents[2]


class SocialInputRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="aqi-social-input-")
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "data").mkdir(); (self.root / "runtime").mkdir()
        for guard in (patch.object(runtime, "INSTANCE", str(self.root)),
                      patch.object(runtime, "BASE", str(self.root / "runtime")),
                      patch.object(store, "DB", str(self.root / "data/store.db")),
                      patch.object(presence, "LIFECYCLE", str(self.root / "runtime/lifecycle.json"))):
            guard.start(); self.addCleanup(guard.stop)

    def rows(self, identity="first", known=True):
        return [dict(event_id=identity, observed_at=1000, cmd="ask npc about water",
                     known=known, ok=known, changes={}, raw="回显", loc="测试房间")]

    def child(self, code):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("AQI_", "AQI2_"))}
        env.update(AQI_ROOT=str(MUD.parent), AQI_MUD=str(MUD), AQI_INSTANCE=str(self.root),
                   AQI_DATA=str(self.root / "data"), AQI_RUNTIME=str(self.root / "runtime"),
                   AQI_EMBED_DISABLED="1", PYTHONDONTWRITEBYTECODE="1", PYTHONPATH=str(MUD))
        script = self.root / "child.py"
        script.write_text(code)
        return subprocess.run([sys.executable, str(script)], env=env, cwd=MUD.parent,
                              capture_output=True, text=True, timeout=20)

    def tables(self):
        c = runtime._db()
        try:
            return {name: c.execute("SELECT * FROM " + name + " ORDER BY 1").fetchall()
                    for name in ("docs", "state_projections", "state_projection_sources", "runtime_state")}
        finally:
            c.close()

    def crash(self, point):
        code = '''import os
from types import SimpleNamespace
from unittest.mock import patch
from aqi.core import runtime, presence
from aqi.game import events
world = {}
rows = [dict(event_id="child-event", observed_at=1000, cmd="ask npc about water",
             known=True, ok=True, changes={}, raw="回显", loc="测试房间")]
st = {"hp_num":{"food":30,"water":30},"location":"测试房间"}
after = {"hp_num":{"food":40,"water":40},"location":"测试房间"}
plugin = SimpleNamespace(name="affect_react",enabled=True,manifest={"hooks":["on_action"]})
reg = SimpleNamespace(plugins=[plugin])
'''
        if point == "before_enqueue":
            code += 'runtime.enqueue_projection = lambda *a, **k: os._exit(37)\n'
        elif point == "second_enqueue":
            code += '''original = runtime.enqueue_projection
calls = 0
def enqueue(*a, **k):
    global calls
    calls += 1
    if calls == 2: os._exit(38)
    return original(*a, **k)
runtime.enqueue_projection = enqueue
'''
        elif point == "after_commit":
            code += 'events.replay_social = lambda: os._exit(39)\n'
        elif point == "between_consumers":
            code += '''original = events._apply_social
calls = 0
def apply(payload):
    global calls
    calls += 1
    if calls == 2: os._exit(40)
    return original(payload)
events._apply_social = apply
'''
        elif point == "after_apply":
            code += '''original = presence.checkpoint
calls = 0
def checkpoint():
    global calls
    calls += 1
    if calls == 2: os._exit(41)
    original()
presence.checkpoint = checkpoint
'''
        code += '''with presence.run_scope(world, lambda: runtime.save("world",world)), \
        patch("aqi.mind.intentions.current",return_value={"goal":"找水"}):
    events.remember_social_action(world,st,after,"找水",[rows[0]["cmd"]],"你死了", "测试房间",reg,rows)
'''
        result = self.child(code)
        self.assertEqual(result.returncode, {
            "before_enqueue":37, "second_enqueue":38, "after_commit":39,
            "between_consumers":40, "after_apply":41}[point], result.stderr)

    def restart(self):
        result = self.child('''import json
from unittest.mock import patch
from aqi.core import runtime, presence
from aqi.game import events
world = runtime.load("world")
with patch("aqi.mind.intentions.current",side_effect=AssertionError("current goal read")), \
        patch("aqi.core.llmcfg.chat",side_effect=AssertionError("model called")), \
        patch("aqi2.cli.send",side_effect=AssertionError("game called")), \
        presence.run_scope(world,lambda: runtime.save("world",world)):
    first = events.resume_social_record(world)
    assert events.resume_social_record(world) == 0
    assert events.replay_social() == 0
print(json.dumps({"first":first,"pending":runtime.pending_projections()}))
''')
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_source_write_and_all_consumer_registrations_roll_back_together(self):
        for point in ("before_enqueue", "second_enqueue"):
            with self.subTest(point=point):
                self.crash(point)
                self.assertTrue(runtime.load("world")["social_record_pending"])
                self.assertTrue(all(not rows for rows in self.tables().values()))
                self.assertEqual(self.restart(), {"first":4,"pending":[]})
                self.assertEqual(people.get("npc")["count"], 1)
                # 下一反例用全新的事件/数据库，避免用成功路径替代崩溃检查。
                for name in ("store.db", "store.db-journal"):
                    (self.root / "data" / name).unlink(missing_ok=True)

    def test_after_atomic_source_commit_all_four_consumers_are_recoverable(self):
        self.crash("after_commit")
        state = self.tables()
        self.assertEqual(len(state["docs"]), 1)
        self.assertEqual(len(state["state_projections"]), 4)
        self.assertEqual(state["runtime_state"], [])
        self.assertEqual(self.restart(), {"first":4,"pending":[]})
        self.assertEqual(people.get("npc")["count"], 1)

    def test_between_consumers_restart_does_not_reapply_first(self):
        self.crash("between_consumers")
        self.assertEqual(len(runtime.pending_projections()), 3)
        self.assertEqual(self.restart(), {"first":3,"pending":[]})
        self.assertEqual(people.get("npc")["count"], 1)
        state = runtime.load("affect")
        self.assertEqual(runtime.load("last_appraisal")["dims"]["相关"], 1.0)
        self.assertGreater(state["play"], .3)

    def test_after_apply_stale_world_checkpoint_does_not_repeat_state(self):
        self.crash("after_apply")
        before = self.tables()
        self.assertIn("social_record_pending", runtime.load("world"))
        self.assertEqual(self.restart(), {"first":0,"pending":[]})
        self.assertEqual(self.tables(), before)
        self.assertNotIn("social_record_pending", runtime.load("world"))

    def test_fixed_context_ignores_new_goal_world_and_clock(self):
        rows, world = self.rows(), {"drives": {"curiosity":.2}}
        with patch("aqi.mind.intentions.current", return_value={"goal":"找水"}), \
                patch.object(runtime.time, "time", return_value=1000), \
                patch.object(events, "replay_social", side_effect=OSError("after commit")):
            with self.assertRaises(presence.RunStopped):
                events.remember_social_action(world, {}, {}, "找水", [rows[0]["cmd"]], "", "测试房间", None, rows)
        world.update(drives={"fear":1}, last_surprise=1, quest={"finished":True})
        with patch("aqi.mind.intentions.current", side_effect=AssertionError("new goal read")), \
                patch.object(runtime.time, "time", return_value=999999):
            self.assertEqual(events.resume_social_record(world), 2)
        ap = runtime.load("last_appraisal")
        self.assertEqual(ap["dims"]["相关"], 1.0)
        self.assertEqual(ap["dims"]["新颖"], 0.0)
        self.assertEqual(ap["emotions"]["play"], .08)
        self.assertEqual(runtime.load("affect")["ts"], 1000)

    def test_unknown_observation_has_no_reward_or_relationship(self):
        with patch("aqi.mind.intentions.current", side_effect=AssertionError("unknown appraisal")):
            events.remember_social_action({}, {}, {}, "观察", ["ask npc about water"], "", "测试房间", None,
                                          self.rows(known=False))
        self.assertEqual(self.tables()["runtime_state"], [])
        self.assertEqual(runtime.pending_projections(), [])

    def test_same_event_concurrent_consumers_apply_once(self):
        def apply(_):
            return events.project_social_input(self.rows(), "mud.action.appraisal.v1",
                                               {"turn_ok":True,"progress_ok":True})
        with ThreadPoolExecutor(max_workers=6) as pool:
            ids = list(pool.map(apply, range(6)))
        self.assertEqual(len(set(ids)), 1)
        self.assertEqual(len(self.tables()["docs"]), 1)
        self.assertEqual(runtime.load("affect")["play"], .23)

    def test_overlapping_source_group_rolls_back_new_source(self):
        rows = self.rows()
        inputs = {"turn_ok":True,"progress_ok":True}
        events.project_social_input(rows, "mud.action.appraisal.v1", inputs)
        before = self.tables()
        with self.assertRaises(presence.RunStopped):
            events.project_social_input(rows + self.rows("second"), "mud.action.appraisal.v1", inputs)
        self.assertEqual(self.tables(), before)

    def test_corrupt_pending_checkpoint_fails_closed(self):
        for value in ({}, {"version":999}, "bad"):
            with self.subTest(value=value), self.assertRaises(presence.RunStopped):
                events.resume_social_record({"social_record_pending":value})
        self.assertEqual(self.tables()["docs"], [])

    def test_checkpoint_failure_never_commits_sources(self):
        world = {}
        def failed_save():
            raise OSError("injected checkpoint failure")
        with presence.run_scope(world, failed_save), self.assertRaises(presence.RunStopped):
            events.remember_social_action(world, {}, {}, "观察", ["ask npc about water"], "", "测试房间", None,
                                          self.rows(known=False))
        self.assertEqual(self.tables()["docs"], [])

    def test_brain_startup_resumes_checkpoint_before_loop(self):
        import brain
        self.crash("second_enqueue")
        def loop(steps, world):
            self.assertEqual(steps, 0)
            self.assertNotIn("social_record_pending", world)
            self.assertEqual(people.get("npc")["count"], 1)
            self.assertEqual(runtime.pending_projections(), [])
        with patch.object(brain, "INSTANCE", str(self.root)), patch.object(brain, "_run_loop", side_effect=loop), \
                patch.object(brain, "_save_world", side_effect=lambda w: runtime.save("world",w)), \
                patch("aqi.mind.intentions.current", side_effect=AssertionError("new goal read")):
            brain.main(0)

    def test_brain_registers_social_input_before_feedback_changes_goal(self):
        import brain
        goal = {"goal":"找水"}
        world = {"turn_results":self.rows()}
        def feedback(*a, **k):
            self.assertEqual(len(self.tables()["state_projections"]), 2)
            goal["goal"] = "练剑"
        with patch("aqi.mind.intentions.current", side_effect=lambda: goal), \
                patch("aqi.game.feedback_learning.learn_results", side_effect=feedback), \
                patch("aqi.game.learning.learn_appraisal", side_effect=presence.RunStopped("test_stop")), \
                patch.object(brain, "REG", None), self.assertRaises(presence.RunStopped):
            brain._record(world, {}, {}, True, "找水", ["ask npc about water"], "", False, "")
        self.assertEqual(goal["goal"], "练剑")
        self.assertEqual(runtime.load("last_appraisal")["dims"]["相关"], 1.0)

    def test_old_projection_and_new_fixed_input_share_fifo_recovery(self):
        rows = self.rows()
        events.remember_results({}, rows)
        runtime.enqueue_projection("old", [rows[0]["memory_id"]],
                                   {"version":1,"ops":[{"op":"affect","args":{"dv":.1}}]})
        events.project_social_input(self.rows("second"), "mud.action.appraisal.v1",
                                    {"turn_ok":True,"progress_ok":True})
        self.assertEqual(runtime.pending_projections(), [])
        self.assertEqual(runtime.load("affect")["valence"], .1)

    def test_input_and_result_snapshot_do_not_alias_later_mutations(self):
        world, rows = {}, self.rows()
        with patch.object(events, "replay_social", side_effect=OSError("after commit")):
            with self.assertRaises(presence.RunStopped):
                events.remember_social_action(world, {}, {}, "问路", [rows[0]["cmd"]], "", "测试房间", None, rows)
        pending = copy.deepcopy(world["social_record_pending"])
        rows[0]["raw"] = "changed later"
        self.assertEqual(world["social_record_pending"], pending)
        events.resume_social_record(world)
        self.assertEqual(people.get("npc")["count"], 1)

    def test_later_plugin_enablement_does_not_add_consumer_to_old_event(self):
        from types import SimpleNamespace
        world, rows = {}, self.rows()
        st, after = {"hp_num":{"water":30}}, {"hp_num":{"water":40}}
        plugin = SimpleNamespace(name="affect_react",enabled=False,manifest={"hooks":["on_action"]})
        reg = SimpleNamespace(plugins=[plugin])
        events.remember_social_action(world, st, after, "喝水", [rows[0]["cmd"]], "", "测试房间", reg, rows)
        before = self.tables()
        plugin.enabled = True
        events.remember_social_context(world, st, after, "喝水", [rows[0]["cmd"]], "", "测试房间", reg, rows)
        events.project_social_input(rows, "mud.plugin.affect_react.v1",
                                    {"pre":st["hp_num"],"post":after["hp_num"],"ok":True})
        self.assertEqual(self.tables(), before)

    def test_database_uses_exact_checkpoint_snapshot(self):
        world, rows = {}, self.rows()
        def save_then_mutate_caller():
            runtime.save("world", world)
            rows[0]["raw"] = "caller changed after checkpoint"
        with presence.run_scope(world, save_then_mutate_caller):
            events.remember_social_action(world, {}, {}, "问路", [rows[0]["cmd"]], "", "测试房间", None, rows)
        saved = store.get(rows[0]["memory_id"])
        self.assertEqual(saved["meta"]["raw"], "回显")

    def test_known_failure_is_not_rewarded_or_recorded_as_relationship_success(self):
        from types import SimpleNamespace
        rows = self.rows()
        rows[0]["ok"] = False
        reg = SimpleNamespace(plugins=[SimpleNamespace(
            name="affect_react",enabled=True,manifest={"hooks":["on_action"]})])
        body = {"hp_num":{"food":30,"water":30}}
        with patch("aqi.mind.intentions.current", return_value={"goal":"找水"}):
            events.remember_social_action({}, body, body, "找水", [rows[0]["cmd"]], "不能回答", "测试房间", reg, rows)
        state = runtime.load("affect")
        self.assertEqual(state["play"], .2)
        self.assertEqual(state["valence"], -.06)
        self.assertEqual(state["fear"], .13)
        self.assertEqual(runtime.load("people",{}), {})

    def test_mixed_unknown_and_failure_only_applies_confirmed_failure_distress(self):
        rows = self.rows(known=False) + self.rows("failed")
        rows[1]["ok"] = False
        events.remember_social_action({}, {}, {}, "尝试", [r["cmd"] for r in rows], "", "测试房间", None, rows)
        state = runtime.load("affect")
        self.assertEqual(state["panic"], .12)
        self.assertEqual(state["fear"], .11)
        self.assertEqual(state["play"], .2)
        self.assertEqual(runtime.load("people",{}), {})

    def test_unknown_action_can_preserve_real_fresh_body_distress(self):
        after = {"body_fresh":True,"hp_num":{"water":0}}
        events.remember_social_action({}, {}, after, "观察", ["ask npc about water"], "", "测试房间", None,
                                      self.rows(known=False))
        self.assertEqual(runtime.load("affect")["fear"], .2)
        self.assertEqual(runtime.load("affect")["play"], .2)

    def test_mismatched_consumer_in_checkpoint_rolls_back_source(self):
        record = {"version":1,"results":self.rows(),"loc":"测试房间","created":1000,
                  "jobs":[["mud.action.appraisal.v1", {"version":2,"consumer":"mud.action.death.v1",
                                                      "input":{"dead":True}}]]}
        with self.assertRaises(presence.RunStopped):
            events.resume_social_record({"social_record_pending":record})
        self.assertEqual(self.tables()["docs"], [])


if __name__ == "__main__":
    unittest.main()
