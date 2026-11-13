"""AQI-LIFE-20261102: completion refresh reaches its existing consumers.

Positive completion replies are synthetic fixtures, not live-game evidence.
"""
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from aqi.core import runtime, store
from aqi.game import refresh
from aqi.mind import understand
from aqi.social import affect
import bus


class QuestCompletionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='aqi-quest-completion-')
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / 'runtime').mkdir()
        for guard in (patch.object(runtime, 'BASE', str(self.root / 'runtime')),
                      patch.object(store, 'DB', str(self.root / 'data/store.db')),
                      patch.object(bus, 'BUS', str(self.root / 'runtime/bus.jsonl')),
                      patch.object(affect.time, 'time', return_value=1000.0)):
            guard.start(); self.addCleanup(guard.stop)

    def world(self, raw='你已经完成『送信』任务，回去复命。'):
        return {'jq_hint': raw, 'jq_ts': time.time(),
                'quest': {'has_task': True, 'finished': False, 'name': '送信', 'action': 'give letter'},
                'quest_report': True, 'quest_report_action': 'give letter', 'quest_report_ts': 10}

    def refresh(self, world, semantic=None):
        with patch.object(understand, 'parse', return_value=semantic):
            return refresh.quest({}, world, lambda: self.fail('cached hint should not send jq'))

    def completed_events(self):
        c = store._conn()
        try:
            return c.execute("SELECT text FROM docs WHERE ns='events'").fetchall()
        finally:
            c.close()

    def assert_completed(self, world):
        self.assertTrue(world['quest']['finished'])
        self.assertEqual(world['quest']['name'], '送信')
        self.assertEqual(world['quest_done'], 1)
        self.assertNotIn('quest_report', world)
        self.assertNotIn('quest_report_action', world)
        self.assertNotIn('quest_report_ts', world)
        self.assertEqual(runtime.load('jq_exp')['done'], 1)
        self.assertEqual(affect.current()['play'], .28)
        self.assertEqual(affect.current()['seeking'], .40)
        self.assertEqual(self.completed_events(), [('完成了一次任务：送信',)])
        self.assertEqual([row['kind'] for row in bus.recent()], ['quest_done'])
        self.assertEqual(world['notices'], ['任务做完了：送信，可以回去复命'])
        self.assertNotIn('intentions', world)

    def test_semantic_completion_updates_existing_consumers_and_current_task(self):
        world = self.world()
        semantic = {'has_task': True, 'finished': True, 'target': '送信', 'action': '',
                    'goal': '回去复命', 'tags': []}
        self.refresh(world, semantic)
        self.assert_completed(world)

    def test_fallback_completion_reaches_existing_consumers(self):
        world = self.world()
        self.refresh(world)
        self.assert_completed(world)

    def test_refresh_of_saved_finished_task_does_not_repeat_completion(self):
        world = self.world()
        self.refresh(world)
        self.assert_completed(world)
        runtime.save('world', world)
        saved = runtime.load('world', {})
        self.refresh(saved)
        self.assert_completed(saved)

    def test_unfinished_hint_does_not_create_completion(self):
        raw = '你来到这个陌生的地方，前途未卜，请先用hp命令检查自己的身体情况'
        world = self.world(raw)
        self.refresh(world)
        self.assertFalse(world['quest']['finished'])
        self.assertNotIn('quest_done', world)
        self.assertEqual(runtime.load('jq_exp', {}).get('done', 0), 0)
        self.assertEqual(self.completed_events(), [])
        self.assertEqual(bus.recent(), [])

    def test_different_named_task_does_not_complete_previous_task(self):
        world = self.world('你已经完成『寻物』任务，回去复命。')
        self.refresh(world)
        self.assertEqual(world['quest']['name'], '寻物')
        self.assertTrue(world['quest']['finished'])
        self.assertNotIn('quest_done', world)
        self.assertEqual(runtime.load('jq_exp', {}).get('done', 0), 0)
        self.assertEqual(self.completed_events(), [])
        self.assertEqual(bus.recent(), [])


if __name__ == '__main__':
    unittest.main()
