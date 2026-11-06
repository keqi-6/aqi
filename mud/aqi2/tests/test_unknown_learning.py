"""AQI-LIFE-20261102：未知不奖不罚，混合批次按逐命令证据学习。"""
import os
from pathlib import Path
import sys
import tempfile
import unittest
from contextlib import ExitStack
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from aqi.core import runtime, store
from aqi.game import learning, context_learning, progress, result


def row(cmd, ok=False, known=False, raw=""):
    return {"cmd": cmd, "ok": ok, "known": known, "raw": raw, "loc": "测试房间"}


class UnknownLearningTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="aqi-unknown-")
        self.addCleanup(tmp.cleanup)
        self.mocks = {}
        for guard in (patch.object(runtime, "BASE", tmp.name),
                      patch.object(store, "DB", str(Path(tmp.name) / "store.db")),
                      patch.dict(os.environ, AQI_RUNTIME=tmp.name, AQI_EMBED_DISABLED="1")):
            guard.start()
            self.addCleanup(guard.stop)
        targets = {
            "behavior": "aqi.mind.behavior.record", "lesson": "aqi.memory.lessons.record",
            "current": "aqi.mind.intentions.current", "touch": "aqi.mind.intentions.touch",
            "complete": "aqi.mind.intentions.complete", "fail": "aqi.mind.intentions.fail",
            "toward": "aqi.mind.outcome.progress_toward", "food": "aqi.mind.outcome.learn_food",
            "satisfy": "aqi.mind.needs.satisfy", "sip": "aqi.body.containers.learn_sip_gain",
            "effects": "aqi.mind.effects.observe", "visit": "aqi.mind.explore.visit",
            "people": "aqi.social.people.touch", "habit": "aqi.mind.habits.learn",
            "confirm": "aqi.memory.knowledge.confirm", "contradict": "aqi.memory.knowledge.contradict",
            "predict": "aqi.mind.predict.update", "appraise": "aqi.mind.appraise.outcome",
            "apply": "aqi.mind.appraise.apply", "feel": "aqi.social.affect.feel",
            "growth": "aqi.mind.growth.note", "parse": "aqi.mind.understand.parse",
            "affordance": "aqi.mind.affordance.learn", "shop": "aqi.mind.worldmap.get_shop",
            "promise": "aqi.social.commitments.match_action",
            "intents": "aqi.mind.autonomy.intents", "close": "aqi.mind.autonomy.close_intent",
            "quest": "aqi.mind.questflow.note_action", "bus": "bus.push",
        }
        for key, target in targets.items():
            guard = patch(target)
            self.mocks[key] = guard.start()
            self.addCleanup(guard.stop)
        self.mocks["current"].return_value = {"id": "i1", "goal": "喝水", "next": "drink hulu", "progress": 0.85}
        self.mocks["toward"].return_value = 1.0
        self.mocks["shop"].return_value = []
        self.mocks["parse"].return_value = None
        self.mocks["intents"].return_value = [{"text": "drink hulu"}]
        self.before = {"location": "测试房间", "hp_num": {"food": 80, "water": 80}}
        self.after = dict(self.before)

    def effects(self, cmds, rows):
        learning.learn_action_effects({}, self.before, self.after, True, cmds, "",
                                      progress_ok=True, results=rows)

    def context(self, cmds, rows, world=None):
        world = world if world is not None else {"kb_hints": ["测试知识"]}
        reg = MagicMock()
        context_learning.learn_context(world, self.before, self.after, True,
                                       " → ".join(cmds), cmds, "", "测试房间", reg,
                                       results=rows)
        return world, reg

    def test_unknown_sequence_does_not_learn_or_finish(self):
        self.effects(["drink hulu", "north"], [row("drink hulu"), row("north")])
        for key in ("behavior", "lesson", "satisfy", "touch", "complete", "fail", "sip"):
            self.mocks[key].assert_not_called()

    def test_mixed_success_only_satisfies_confirmed_action(self):
        self.effects(["eat jitui", "drink hulu"],
                     [row("eat jitui", True, True), row("drink hulu")])
        self.mocks["satisfy"].assert_called_once_with("food", 0.5)
        self.mocks["behavior"].assert_not_called()
        self.mocks["sip"].assert_not_called()
        self.mocks["complete"].assert_not_called()
        self.assertEqual([c.args[0] for c in self.mocks["toward"].call_args_list], ["eat jitui"])
        self.assertEqual(self.mocks["touch"].call_args.kwargs["next_step"], "drink hulu")

    def test_known_failure_does_not_blame_unknown_first_command(self):
        self.effects(["drink hulu", "north"],
                     [row("drink hulu"), row("north", False, True, "你不能进去")])
        self.mocks["lesson"].assert_called_once_with("north", "你不能进去", "测试房间")
        self.mocks["fail"].assert_not_called()
        self.mocks["complete"].assert_not_called()

    def test_explicit_empty_or_misaligned_results_do_not_fallback(self):
        for rows in ([], [row("eat jitui", True, True)]):
            with self.subTest(rows=rows):
                self.effects(["drink hulu"], rows)
                self.mocks["satisfy"].assert_not_called()
                self.mocks["touch"].assert_not_called()

    def test_confirmed_sequence_still_learns(self):
        self.effects(["fill hulu", "drink hulu"],
                     [row("fill hulu", True, True), row("drink hulu", True, True)])
        self.mocks["behavior"].assert_called_once()
        self.mocks["satisfy"].assert_called_once_with("water", 0.4)
        self.mocks["complete"].assert_called_once()

    def test_unknown_context_has_no_success_or_failure_rewards(self):
        for cmd in ("drink hulu", "ask helper about 水", "wear coat", "buy sword"):
            with self.subTest(cmd=cmd):
                world, reg = self.context([cmd], [row(cmd, True, False)])
                for key in ("people", "habit", "confirm", "appraise", "apply", "predict", "feel"):
                    self.mocks[key].assert_not_called()
                reg.dispatch.assert_not_called()
                self.assertNotIn("dressed", world)
                self.assertNotIn("shop_fail", world)

    def test_confirmed_context_keeps_existing_learning(self):
        self.context(["drink hulu"], [row("drink hulu", True, True)])
        self.mocks["habit"].assert_called_once()
        self.mocks["confirm"].assert_called_once()
        self.mocks["appraise"].assert_called_once()

    def test_unknown_progress_does_not_complete_promises_or_quests(self):
        world = {"quest": {"has_task": True, "action": "drink hulu"}, "jq_ts": 123}
        progress.record_progress(world, self.before, self.after, True, "drink hulu",
                                 ["drink hulu"], "", results=[row("drink hulu")])
        for key in ("promise", "close", "quest"):
            self.mocks[key].assert_not_called()
        self.assertEqual(world["jq_ts"], 123)
        self.assertNotIn("notices", world)

    def test_mixed_progress_only_forwards_confirmed_commands(self):
        progress.record_progress({}, self.before, self.after, True, "fill → drink",
                                 ["fill hulu", "drink hulu"], "",
                                 results=[row("fill hulu", True, True), row("drink hulu")])
        self.mocks["promise"].assert_called_once_with(["fill hulu"], "测试房间")
        self.mocks["close"].assert_not_called()

    def test_unknown_ok_is_not_success_in_display_or_appraisal(self):
        unknown = row("look", True, False)
        self.assertEqual(result.status_word(unknown), "结果未知")
        learning.learn_appraisal({}, [unknown], True, True)
        self.mocks["feel"].assert_not_called()

    def test_old_interface_and_missing_tail_are_distinct(self):
        self.effects(["drink hulu"], None)
        self.mocks["satisfy"].assert_called_once_with("water", 0.4)
        self.mocks["satisfy"].reset_mock()
        self.effects(["fill hulu", "drink hulu"], [row("fill hulu", True, True)])
        self.mocks["satisfy"].assert_not_called()
        rows = result.learning_results(["a", "b"], [None, row("b", True, False)])
        self.assertTrue(all(not r["known"] and not r["ok"] for r in rows))

    def test_unknown_does_not_hide_a_real_failure_in_appraisal(self):
        learning.learn_appraisal({}, [row("drink hulu"), row("north", False, True)], True, True)
        systems = [call.args[0] for call in self.mocks["feel"].call_args_list]
        self.assertEqual(systems, ["panic", "fear"])

    def test_empty_appraisal_results_do_not_reward_or_punish(self):
        learning.learn_appraisal({}, [], True, True)
        learning.learn_appraisal({}, [], False, False)
        self.mocks["feel"].assert_not_called()

    def test_missing_body_or_old_death_does_not_generate_new_distress(self):
        self.after = {"location": "测试房间", "hp_num": {}, "body_fresh": True}
        self.context(["drink hulu"], [row("drink hulu")], {"dead": True})
        self.mocks["feel"].assert_not_called()
        self.after["hp_num"]["water"] = 0
        self.context(["drink hulu"], [row("drink hulu")])
        self.mocks["feel"].assert_called_once_with("fear", 0.10, "身体撑不住")

    def record(self, rows, cmd="drink hulu", raw="", after=None):
        import brain
        world = {"last_command_results": [row("old", True, True)]}
        if rows is not None:
            world["turn_results"] = rows
        with ExitStack() as stack:
            for target in (
                "brain._save_world", "aqi.game.learning.learn_supply", "aqi.game.learning.learn_move",
                "aqi.game.feedback_learning.learn_results", "aqi.mind.selfstate.tick",
                "aqi.mind.selfstate.brief", "aqi.mind.inner.mark_action", "aqi.mind.workspace.offer",
            ):
                stack.enter_context(patch(target, return_value=None))
            stack.enter_context(patch.object(brain, "REG", MagicMock()))
            stack.enter_context(patch.object(brain.objectives, "pending", return_value=[{"id": "o1", "text": cmd}]))
            close = stack.enter_context(patch.object(brain.objectives, "close"))
            remember = stack.enter_context(patch("aqi.memory.facade.remember_action", return_value=1))
            brain._record(world, self.before, after or self.after, True, cmd, [cmd], raw, True, "")
            return world, close, remember

    def test_brain_unknown_flows_through_real_consumers(self):
        world, close, remember = self.record([row("drink hulu", True, False)])
        self.assertTrue(world["turn_ok"])  # 保留“无已知失败”的契约。
        self.assertFalse(world["progress_ok"])
        self.assertFalse(world["log"][-1]["ok"])
        self.assertFalse(world["last_result"]["known"])
        close.assert_not_called()
        self.assertFalse(remember.call_args.kwargs["known"])
        self.assertFalse(remember.call_args.kwargs["ok"])
        for key in ("satisfy", "touch", "complete", "fail", "habit", "feel", "promise", "people"):
            self.mocks[key].assert_not_called()
        messages = [c.args[2] for c in self.mocks["bus"].call_args_list if c.args[1] == "act"]
        self.assertEqual(messages, ["drink hulu -> 结果未知"])

    def test_brain_fallback_judge_preserves_unknown(self):
        world, close, remember = self.record(None, cmd="look", raw="测试房间\n> ")
        self.assertFalse(world["progress_ok"])
        self.assertFalse(world["log"][-1]["ok"])
        close.assert_not_called()
        self.assertFalse(remember.call_args.kwargs["known"])
        self.mocks["feel"].assert_not_called()
        self.mocks["promise"].assert_not_called()

    def test_brain_explicit_empty_results_cannot_reuse_old_success(self):
        world, close, remember = self.record([])
        self.assertEqual(world["last_command_results"][0]["cmd"], "drink hulu")
        self.assertFalse(world["log"][-1]["ok"])
        close.assert_not_called()
        self.mocks["satisfy"].assert_not_called()

    def test_brain_confirmed_fallback_still_completes(self):
        after = {"location": "测试房间", "hp_num": {"food": 80, "water": 100}}
        world, close, remember = self.record(None, after=after)
        self.assertTrue(world["log"][-1]["ok"])
        close.assert_called_once_with("o1", "做完了")
        self.assertTrue(remember.call_args.kwargs["known"])
        self.mocks["satisfy"].assert_called_once_with("water", 0.4)

    def test_planned_unknown_ok_cannot_advance(self):
        from aqi.game import turn
        from aqi.mind import plan
        world = {"plan": {"steps": ["north", "east"], "i": 0, "goal": "去探索", "source": "mind"}}
        state = {"location": "A", "exits": ["north"]}
        with patch("aqi.game.action_runner.run_commands", return_value=(state, "", [row("north", True, False)])), \
                patch.object(plan, "advance") as advance:
            turn.take(state, world, {}, "", "", "", "", MagicMock(), MagicMock())
        advance.assert_not_called()


if __name__ == "__main__":
    unittest.main()
