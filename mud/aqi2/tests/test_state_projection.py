"""AQI-LIFE-20261102 1f-2a: persisted effects, atomic state, crash replay."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from aqi.core import presence, runtime, store
from aqi.game import events, learning
from aqi.social import affect, people


class StateProjectionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="aqi-projection-")
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.data, self.rt = self.root / "data", self.root / "runtime"
        self.data.mkdir(); self.rt.mkdir()
        for guard in (patch.object(runtime, "INSTANCE", str(self.root)),
                      patch.object(runtime, "BASE", str(self.rt)),
                      patch.object(store, "DB", str(self.data / "store.db")),
                      patch.object(presence, "LIFECYCLE", str(self.rt / "lifecycle.json"))):
            guard.start(); self.addCleanup(guard.stop)

    def source(self, identity="e1", cmd="north", known=True, ok=True):
        rows = [dict(event_id=identity, observed_at=1000, cmd=cmd, known=known, ok=ok,
                     raw="测试回显", loc="测试房间", changes={})]
        events.remember_results({}, rows)
        return rows

    def enqueue(self, rows=None, consumer="test.social.v1", ops=None):
        rows = rows or self.source()
        if ops is None:
            ops = [{"op": "affect", "args": {"dv": 0.2, "da": 0.1}},
                   {"op": "person", "args": {"uid": "npc:one", "warmth": 0.1, "trust": 0.05}}]
        return runtime.enqueue_projection(consumer, [r["memory_id"] for r in rows],
                                          {"version": 1, "ops": ops})

    def raw(self):
        c = runtime._db()
        try:
            return (c.execute("SELECT * FROM runtime_state ORDER BY name").fetchall(),
                    c.execute("SELECT * FROM state_projections ORDER BY id").fetchall())
        finally:
            c.close()

    def child(self, code):
        env = dict({k: v for k, v in os.environ.items() if not k.startswith("AQI_") and not k.startswith("AQI2_")},
                   AQI_INSTANCE=str(self.root), AQI_DATA=str(self.data),
                   AQI_RUNTIME=str(self.rt), AQI_ROOT=str(Path(__file__).resolve().parents[3]),
                   AQI_MUD=str(Path(__file__).resolve().parents[2]), AQI_EMBED_DISABLED="1",
                   PYTHONDONTWRITEBYTECODE="1")
        prefix = "import sys; sys.path.insert(0, " + repr(str(Path(__file__).resolve().parents[2])) + "); "
        return subprocess.run([sys.executable, "-c", prefix + code], env=env,
                              capture_output=True, text=True, timeout=20)

    def test_migrate_once_and_never_read_stale_json_again(self):
        path = self.rt / "affect.json"
        path.write_text(json.dumps({"valence": .4, "arousal": .1, "ts": 1000}))
        self.assertEqual(affect.current()["valence"], .4)
        path.write_text('{"valence": -0.8}')
        self.assertEqual(affect.current()["valence"], .4)
        affect.apply(.1)
        self.assertEqual(affect.current()["valence"], .5)
        self.assertEqual(json.loads(path.read_text())["valence"], -.8)
        self.assertEqual(runtime.load("affect.json"), runtime.load("affect"))

    def test_corrupt_source_is_not_replaced_by_defaults(self):
        path = self.rt / "people.json"
        path.write_text('{broken')
        with self.assertRaises(json.JSONDecodeError):
            people.touch("one")
        self.assertEqual(self.raw()[0], [])
        self.assertEqual(path.read_text(), '{broken')

    def test_all_state_and_marker_commit_together(self):
        i = self.enqueue()
        self.assertTrue(runtime.apply_projection(i, events._apply_social))
        self.assertEqual(affect.current()["valence"], .2)
        self.assertEqual(people.get("npc:one")["count"], 1)
        before = self.raw()
        self.assertFalse(runtime.apply_projection(i, events._apply_social))
        self.assertEqual(self.raw(), before)

    def test_error_between_two_states_rolls_back_both_and_marker(self):
        i = self.enqueue()
        before = self.raw()
        with patch.object(people, "touch", side_effect=OSError("injected")):
            with self.assertRaises(OSError):
                runtime.apply_projection(i, events._apply_social)
        self.assertEqual(self.raw(), before)
        self.assertEqual(events.replay_social(), 1)
        self.assertEqual(affect.current()["valence"], .2)
        self.assertEqual(people.get("npc:one")["count"], 1)

    def test_process_dies_after_first_state_before_commit(self):
        i = self.enqueue()
        before = self.raw()
        result = self.child(f'''from aqi.core import runtime
from aqi.game import events
from aqi.social import people
import os
people.touch = lambda **kw: os._exit(37)
runtime.apply_projection({i}, events._apply_social)
''')
        self.assertEqual(result.returncode, 37, result.stderr)
        self.assertEqual(self.raw(), before)
        replay = self.child('from aqi.game.events import replay_social; print(replay_social())')
        self.assertEqual(replay.returncode, 0, replay.stderr)
        self.assertEqual(replay.stdout.strip(), "1")
        self.assertEqual(people.get("npc:one")["count"], 1)
        self.assertEqual(affect.current()["valence"], .2)

    def test_process_dies_after_commit_replay_does_nothing(self):
        i = self.enqueue()
        result = self.child(f'''from aqi.core import runtime
from aqi.game import events
import os
runtime.apply_projection({i}, events._apply_social)
os._exit(38)
''')
        self.assertEqual(result.returncode, 38, result.stderr)
        before = self.raw()
        replay = self.child('from aqi.game.events import replay_social; print(replay_social())')
        self.assertEqual(replay.returncode, 0, replay.stderr)
        self.assertEqual(replay.stdout.strip(), "0")
        self.assertEqual(self.raw(), before)

    def test_pending_work_blocks_new_mutations_but_allows_reads(self):
        runtime.save("affect", {"valence": .1})
        self.enqueue()
        self.assertEqual(affect.current()["valence"], .1)
        for write in (lambda: affect.feel("fear", .1), lambda: people.touch("new"),
                      lambda: runtime.save("affect", {}),
                      lambda: runtime.update("people", lambda x: x)):
            with self.assertRaises(runtime.PendingProjection):
                write()
        events.replay_social()
        affect.feel("fear", .1)

    def test_fifo_enforced_and_saved_clock_used_on_recovery(self):
        with patch.object(runtime.time, "time", return_value=1000):
            a = self.enqueue(ops=[{"op": "feel", "args": {"system": "fear", "delta": .1}}])
        with patch.object(runtime.time, "time", return_value=2200):
            b = self.enqueue(self.source("second"), ops=[{"op": "feel", "args": {"system": "fear", "delta": .1}}])
        with self.assertRaises(runtime.PendingProjection):
            runtime.apply_projection(b, events._apply_social)
        self.assertEqual(events.replay_social(), 2)
        state = runtime.load("affect")
        self.assertAlmostEqual(state["fear"], .2)
        self.assertEqual(state["ts"], 2200)

    def test_concurrent_replayers_apply_once(self):
        i = self.enqueue()
        barrier = threading.Barrier(6)
        def apply(_):
            barrier.wait(timeout=5)
            return runtime.apply_projection(i, events._apply_social)
        with ThreadPoolExecutor(max_workers=6) as pool:
            self.assertEqual(sum(pool.map(apply, range(6))), 1)
        self.assertEqual(people.get("npc:one")["count"], 1)

    def test_ordinary_state_writes_are_atomic_too(self):
        barrier = threading.Barrier(8)
        def touch(_):
            barrier.wait(timeout=5)
            people.touch("same")
        with ThreadPoolExecutor(max_workers=8) as pool:
            list(pool.map(touch, range(8)))
        self.assertEqual(people.get("same")["count"], 8)

    def test_conflicting_payload_and_overlapping_groups_are_rejected(self):
        rows = self.source()
        i = self.enqueue(rows)
        self.assertEqual(i, self.enqueue(rows))
        with self.assertRaises(runtime.ProjectionConflict):
            self.enqueue(rows, ops=[])
        with self.assertRaises(runtime.ProjectionConflict):
            self.enqueue(rows + self.source("second"))
        self.assertEqual(runtime.pending_projections(), [i])

    def test_missing_unidentified_or_non_action_source_rejected(self):
        from aqi.memory import facade
        other = facade.remember_event("普通事件", event_id="other")
        fact = facade.remember_fact("不是动作回显")
        for source in (999999, other, fact):
            with self.assertRaises(ValueError):
                runtime.enqueue_projection("test", [source], {"version": 1, "ops": []})
        self.assertEqual(runtime.pending_projections(), [])

    def test_unsupported_payload_or_unrelated_file_write_rolls_back(self):
        i = self.enqueue(ops=[{"op": "affect", "args": {"dv": .2}}, {"op": "execute"}])
        before = self.raw()
        with self.assertRaises(ValueError):
            runtime.apply_projection(i, events._apply_social)
        self.assertEqual(self.raw(), before)
        with self.assertRaises(ValueError):
            runtime.apply_projection(i, lambda payload: runtime.save("world", {"bad": True}))
        self.assertFalse((self.rt / "world.json").exists())

    def test_actual_learning_path_deduplicates_and_unknown_is_neutral(self):
        rows = self.source()
        learning.learn_appraisal({}, rows, True, True)
        before = self.raw()
        learning.learn_appraisal({}, rows, True, True)
        self.assertEqual(self.raw(), before)
        state = runtime.load("affect")
        learning.learn_appraisal({}, self.source("unknown", known=False), True, True)
        self.assertEqual(runtime.load("affect"), state)

    def test_context_relation_and_appraisal_replay_together(self):
        from aqi.game.context_learning import learn_context
        rows = self.source(cmd="ask npc about road")
        world = {"drives": {"curiosity": .5}}
        st = {"location": "测试房间", "hp_num": {}}
        # 非社会副作用不属于本次投影；不在该测试中写文件/读模型。
        with patch("aqi.mind.growth.note"), patch("aqi.mind.affordance.learn"), \
                patch("aqi.mind.worldmap.get_shop", return_value=[]), patch("aqi.mind.predict.update"):
            learn_context(world, st, st, True, "问路", [rows[0]["cmd"]], "回答", "测试房间", results=rows)
            before = self.raw()
            learn_context(world, st, st, True, "变了的再次评价", [rows[0]["cmd"]], "回答", "测试房间", results=rows)
        self.assertEqual(self.raw(), before)
        self.assertEqual(people.get("npc")["count"], 1)
        self.assertEqual(runtime.load("affect")["valence"], .03)

    def test_replay_does_not_rebuild_or_call_external_services(self):
        rows = self.source()
        i = self.enqueue(rows, consumer="test")
        build = lambda: self.fail("recomputed effects")
        with patch("aqi.core.llmcfg.chat", side_effect=AssertionError("model called")), \
                patch("aqi2.cli.send", side_effect=AssertionError("game called")):
            events.project_social(rows, "test", build)
        self.assertEqual(runtime.pending_projections(), [])
        self.assertFalse(runtime.apply_projection(i, events._apply_social))

    def test_legacy_runtime_keeps_file_storage(self):
        with patch.object(runtime, "INSTANCE", ""):
            affect.apply(.2)
            self.assertEqual(affect.current()["valence"], .2)
            self.assertTrue((self.rt / "affect.json").exists())
            self.assertFalse((self.data / "store.db").exists())

    def test_new_instance_brain_recovers_before_loop_without_replaying_actions(self):
        import brain
        self.enqueue()
        def loop(steps, world):
            self.assertEqual(runtime.pending_projections(), [])
            self.assertEqual(people.get("npc:one")["count"], 1)
            self.assertEqual(steps, 0)
        with patch.object(brain, "INSTANCE", str(self.root)), \
                patch.object(brain, "_run_loop", side_effect=loop), \
                patch.object(brain, "_save_world", side_effect=lambda w: runtime.save("world", w)), \
                patch("aqi2.cli.send", side_effect=AssertionError("game called")):
            brain.main(0)

    def test_nonfinite_payload_never_enters_pending_queue(self):
        with self.assertRaises(ValueError):
            self.enqueue(ops=[{"op": "affect", "args": {"dv": float("nan")}}])
        self.assertEqual(runtime.pending_projections(), [])

    def test_real_affect_plugin_receives_identity_and_deduplicates(self):
        from aqi.core.registry import Registry
        from aqi.game.context_learning import learn_context
        reg = Registry(str(Path(__file__).resolve().parents[2] / "plugins")).load()
        reg.plugins = [p for p in reg.plugins if p.name == "affect_react"]
        self.assertEqual(len(reg.plugins), 1)
        rows = self.source(cmd="drink hulu")
        before = {"location": "测试房间", "hp_num": {"food": 55, "water": 55}}
        st = {"location": "测试房间", "hp_num": {"food": 45, "water": 45}}
        with patch("aqi.mind.growth.note"), patch("aqi.mind.affordance.learn"), \
                patch("aqi.mind.worldmap.get_shop", return_value=[]), patch("aqi.mind.predict.update"), \
                patch("aqi.mind.habits.learn"):
            learn_context({}, st, before, True, "喝水", ["drink hulu"], "回显", "测试房间", reg, rows)
            saved = self.raw()
            learn_context({}, st, before, True, "喝水", ["drink hulu"], "回显", "测试房间", reg, rows)
        self.assertEqual(self.raw(), saved)
        self.assertAlmostEqual(runtime.load("affect")["valence"], .19)

    def test_death_affect_is_not_repeated_for_same_action(self):
        from aqi.mind import growth
        rows = self.source(known=False)
        with patch("aqi.memory.memories.remember"), patch("bus.push"):
            growth.note("你死了", {}, {}, results=rows)
            before = self.raw()
            growth.note("你死了", {}, {}, results=rows)
        self.assertEqual(self.raw(), before)
        self.assertEqual(runtime.load("affect")["valence"], -.2)


if __name__ == "__main__":
    unittest.main()
