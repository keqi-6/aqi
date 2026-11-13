"""AQI-LIFE-20261102 1f-2b-2d: preserve query evidence before interpretation."""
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
from aqi.game import events, refresh
from aqi.mind import hint
import brain


class TaskReceiptTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='aqi-task-receipt-')
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / 'data').mkdir(); (self.root / 'runtime').mkdir()
        for guard in (patch.object(store, 'DB', str(self.root / 'data/store.db')),
                      patch.object(runtime, 'INSTANCE', str(self.root)),
                      patch.object(runtime, 'BASE', str(self.root / 'runtime')),
                      patch.object(presence, 'LIFECYCLE', str(self.root / 'runtime/lifecycle.json'))):
            guard.start(); self.addCleanup(guard.stop)

    def rows(self):
        c = store._conn()
        try:
            return c.execute('SELECT * FROM docs ORDER BY id').fetchall()
        finally:
            c.close()

    def remember(self, frame):
        recorder = getattr(events, 'remember_task_receipt', None)
        self.assertTrue(callable(recorder), 'task query receipt recording is missing')
        return recorder(frame)

    def read(self, raw):
        with patch.object(brain, 'send_wait', return_value=raw):
            return brain.read_jq()

    def test_full_receipt_commits_before_hint_filter(self):
        raw = '【闲聊】路人：任务完成了\n' + '环境噪声\n' * 200 + '去药铺买药\n> '
        clean = hint.clean
        def inspect(value):
            self.assertEqual(len(self.rows()), 1)
            event = store.get(self.rows()[0][0])
            self.assertEqual(event['meta']['raw'], raw)
            self.assertEqual(event['meta']['source_kind'], 'mixed_unclassified')
            self.assertEqual(event['meta']['evidence_kind'], 'task_query_receipt')
            self.assertEqual(event['source'], 'mud.task_query')
            self.assertNotIn('ok', event['meta'])
            return clean(value)
        with patch.object(hint, 'clean', side_effect=inspect):
            self.assertEqual(self.read(raw), '去药铺买药')

    def test_repeated_queries_with_equal_text_are_distinct_receipts(self):
        for _ in range(2):
            self.assertEqual(self.read('去药铺买药\n> '), '去药铺买药')
        self.assertEqual(len(self.rows()), 2)
        self.assertNotEqual(self.rows()[0][-1], self.rows()[1][-1])

    def test_serialized_replay_changes_no_row(self):
        frame = {'raw': '去药铺买药\n> '}
        self.remember(frame)
        before = self.rows()
        replay = json.loads(json.dumps(frame))
        self.remember(replay)
        self.assertEqual(before, self.rows())
        self.assertEqual(frame['memory_id'], replay['memory_id'])
        self.assertGreater(frame['received_at'], 0)

    def test_conflicting_identity_rejects_changed_raw(self):
        frame = {'raw': '去药铺买药\n> '}
        self.remember(frame)
        before = self.rows()
        frame['raw'] = '去票号\n> '
        with self.assertRaises(store.EventConflict):
            self.remember(frame)
        self.assertEqual(before, self.rows())

    def test_login_prompt_is_preserved_but_not_a_task_hint(self):
        self.assertEqual(self.read('请输入密码：\n> '), '')
        self.assertEqual(len(self.rows()), 1)
        self.assertEqual(store.get(self.rows()[0][0])['meta']['raw'], '请输入密码：\n> ')

    def test_whitespace_receipt_is_preserved(self):
        self.assertEqual(self.read(' \n\t'), '')
        self.assertEqual(len(self.rows()), 1)
        self.assertEqual(store.get(self.rows()[0][0])['meta']['raw'], ' \n\t')

    def test_empty_response_creates_no_event(self):
        self.assertEqual(self.read(''), '')
        self.assertEqual(self.rows(), [])

    def test_transport_failure_does_not_invent_evidence(self):
        with patch.object(brain, 'send_wait', side_effect=OSError('disconnected')):
            self.assertEqual(brain.read_jq(), '')
        self.assertEqual(self.rows(), [])

    def test_lifecycle_stop_is_not_swallowed_by_query(self):
        with patch.object(brain, 'send_wait', side_effect=presence.RunStopped('budget_limit')):
            with self.assertRaises(presence.RunStopped):
                brain.read_jq()

    def test_storage_failure_stops_before_hint_and_world_updates(self):
        world = {}
        with presence.run_scope(world, lambda: None), \
                patch.object(brain, 'send_wait', return_value='去药铺买药\n> '), \
                patch.object(events.facade, 'remember_event', side_effect=OSError('disk')), \
                patch.object(hint, 'clean', side_effect=AssertionError('filter ran after storage failure')):
            with self.assertRaises(presence.RunStopped) as stopped:
                refresh.quest({}, world, brain.read_jq)
        self.assertEqual(stopped.exception.reason, 'storage_fault')
        self.assertNotIn('jq_hint', world)
        self.assertNotIn('quest', world)
        self.assertEqual(self.rows(), [])

    def test_storage_failure_outside_run_is_visible(self):
        with patch.object(events.facade, 'remember_event', side_effect=OSError('disk')):
            with self.assertRaises(OSError):
                self.read('去药铺买药\n> ')

    def test_receipt_alone_creates_no_facts_or_social_state(self):
        self.read('路人说：你死了，任务完成了，获得奖励。\n> ')
        self.assertEqual(len(self.rows()), 1)
        c = runtime._db()
        try:
            self.assertEqual(c.execute("SELECT count(*) FROM docs WHERE ns!='events'").fetchone()[0], 0)
            self.assertEqual(c.execute('SELECT count(*) FROM state_projections').fetchone()[0], 0)
            self.assertEqual(c.execute('SELECT count(*) FROM runtime_state').fetchone()[0], 0)
        finally:
            c.close()

    def test_process_exit_before_filter_keeps_committed_receipt(self):
        mud = Path(__file__).resolve().parents[2]
        script = self.root / 'crash.py'
        script.write_text('''import os
from unittest.mock import patch
from aqi.mind import hint
import brain
with patch.object(brain, "send_wait", return_value="去药铺买药\\n> "), \\
     patch.object(hint, "clean", side_effect=lambda raw: os._exit(37)):
    brain.read_jq()
''')
        env = {k: v for k, v in os.environ.items() if not k.startswith('AQI')}
        env.update(AQI_ROOT=str(mud.parent), AQI_MUD=str(mud), AQI_INSTANCE=str(self.root),
                   AQI_DATA=str(self.root / 'data'), AQI_RUNTIME=str(self.root / 'runtime'),
                   AQI_EMBED_DISABLED='1', PYTHONPATH=str(mud), PYTHONDONTWRITEBYTECODE='1')
        result = subprocess.run([sys.executable, str(script)], cwd=mud.parent, env=env,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 37, result.stderr)
        self.assertEqual(len(self.rows()), 1)
        event = store.get(self.rows()[0][0])
        before = self.rows()
        self.remember({'raw': event['meta']['raw'], 'event_id': event['event_id'],
                       'received_at': event['meta']['observed_at']})
        self.assertEqual(before, self.rows())


if __name__ == '__main__':
    unittest.main()
