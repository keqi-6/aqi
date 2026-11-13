"""Completion fixtures are synthetic; crashes use real isolated subprocesses."""
from concurrent.futures import ThreadPoolExecutor
import copy
import json
import os
import stat
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

MUD = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(MUD))
from aqi.core import presence, runtime, store
from aqi.game import events, refresh
from aqi.mind import jqexp, understand
from aqi.social import affect
import brain
import bus

RAW = '你已经完成『送信』任务，回去复命。'
SEMANTIC = {'has_task': True, 'finished': True, 'target': '送信', 'action': '', 'tags': []}


class QuestRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='aqi-quest-recovery-')
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.rt = self.root / 'runtime'
        self.rt.mkdir(); (self.root / 'data').mkdir()
        for guard in (patch.object(runtime, 'INSTANCE', str(self.root)),
                      patch.object(runtime, 'BASE', str(self.rt)),
                      patch.object(store, 'DB', str(self.root / 'data/store.db')),
                      patch.object(bus, 'BUS', str(self.rt / 'bus.jsonl')),
                      patch.object(affect, '_now', return_value=1000.0)):
            guard.start(); self.addCleanup(guard.stop)

    def world(self):
        return {'quest': {'has_task': True, 'finished': False, 'name': '送信'},
                'quest_report': True, 'quest_report_action': 'give letter', 'quest_report_ts': 10}

    def frame(self, identity='query-one'):
        frame = {'raw': RAW + '\n> ', 'event_id': identity, 'received_at': 1000.0}
        events.remember_task_receipt(frame)
        return {k: v for k, v in dict(frame, hint=RAW).items() if k != 'raw'}

    def complete(self, world, frame):
        with presence.run_scope(world, lambda: runtime.save('world', world)), \
                patch.object(understand, 'parse', return_value=SEMANTIC):
            return refresh.quest({}, world, lambda: frame)

    def recover(self, world):
        recover = getattr(events, 'resume_task_record', None)
        self.assertTrue(callable(recover), 'task recovery boundary is missing')
        with presence.run_scope(world, lambda: runtime.save('world', world)), \
                patch.object(understand, 'parse', side_effect=AssertionError('reparsed task')), \
                patch.object(brain, 'send_wait', side_effect=AssertionError('game called')), \
                patch('aqi.core.llmcfg.chat', side_effect=AssertionError('model called')):
            return recover(world)

    def snapshot(self):
        c = runtime._db()
        try:
            return {table: c.execute('SELECT * FROM ' + table + ' ORDER BY 1').fetchall()
                    for table in ('docs', 'runtime_state', 'state_projections')}
        finally:
            c.close()

    def assert_once(self, world):
        self.assertEqual(jqexp.load()['done'], 1)
        self.assertEqual(runtime.load('affect')['play'], .28)
        self.assertAlmostEqual(runtime.load('affect')['seeking'], .40)
        self.assertEqual(world['quest_done'], 1)
        self.assertEqual(world['notices'], ['任务做完了：送信，可以回去复命'])
        self.assertNotIn('quest_report', world)
        self.assertNotIn('quest_record_pending', world)
        self.assertEqual([r['kind'] for r in bus.recent()], ['quest_done'])
        self.assertEqual(runtime.pending_projections(), [])
        self.assertEqual(sum(r[5] == 'mud.quest_completion' for r in self.snapshot()['docs']), 1)

    def child(self, code):
        env = {k: v for k, v in os.environ.items() if not k.startswith(('AQI_', 'AQI2_'))}
        env.update(AQI_ROOT=str(MUD.parent), AQI_MUD=str(MUD), AQI_INSTANCE=str(self.root),
                   AQI_DATA=str(self.root / 'data'), AQI_RUNTIME=str(self.rt),
                   AQI_EMBED_DISABLED='1', PYTHONDONTWRITEBYTECODE='1', PYTHONPATH=str(MUD))
        script = self.root / 'child.py'
        script.write_text(code)
        return subprocess.run([sys.executable, str(script)], cwd=MUD.parent, env=env,
                              capture_output=True, text=True, timeout=20)

    def crash(self, point):
        script = '''import os
from unittest.mock import patch
from aqi.core import presence, runtime
from aqi.game import refresh, events
from aqi.mind import understand
from aqi.social import affect
import brain, bus
world = {'quest': {'has_task': True, 'finished': False, 'name': '送信'}}
frame = {'raw': '你已经完成『送信』任务，回去复命。\\n> ', 'event_id': 'crash-query', 'received_at': 1000.0}
events.remember_task_receipt(frame)
frame.pop('raw')
frame['hint'] = '你已经完成『送信』任务，回去复命。'
'''
        if point == 'before_enqueue':
            script += 'runtime.enqueue_projection = lambda *a, **k: os._exit(37)\n'
        elif point == 'after_enqueue':
            script += '''original = events.replay_social
def replay():
    if runtime.pending_projections(): os._exit(37)
    return original()
events.replay_social = replay
'''
        elif point == 'during_transaction':
            script += 'affect.feel = lambda *a, **k: os._exit(37)\n'
        elif point == 'before_world':
            script += 'bus.push = lambda *a, **k: os._exit(37)\n'
        elif point == 'after_bus':
            script += '''original = bus.push
def push(*a, **k):
    original(*a, **k)
    os._exit(37)
bus.push = push
'''
        elif point == 'world_checkpoint':
            script += '''original = presence.checkpoint
calls = 0
def checkpoint():
    global calls
    calls += 1
    if calls == 2: os._exit(37)
    original()
presence.checkpoint = checkpoint
'''
        script += '''with presence.run_scope(world, lambda: brain._save_world(world)), \
     patch.object(understand, 'parse', return_value={'has_task':True,'finished':True,'target':'送信','action':''}), \
     patch.object(affect, '_now', return_value=1000.0):
    refresh.quest({}, world, lambda: frame)
'''
        result = self.child(script)
        self.assertEqual(result.returncode, 37, result.stderr)

    def test_same_source_from_stale_world_does_not_repeat_any_completion_effect(self):
        frame = self.frame()
        first = self.world()
        self.complete(first, frame)
        before = copy.deepcopy(self.snapshot())
        second = self.world()
        self.complete(second, json.loads(json.dumps(frame)))
        self.assert_once(second)
        # Query checks may increase; completion state and memory must not.
        self.assertEqual(len(self.snapshot()['docs']), len(before['docs']))

    def test_jq_experience_migrates_once_and_does_not_reread_old_file(self):
        path = self.rt / 'jq_exp.json'
        path.write_text(json.dumps({'done': 4, 'checks': 2}))
        self.assertEqual(jqexp.load()['done'], 4)
        path.write_text('{"done":99}')
        jqexp.on_done()
        self.assertEqual(jqexp.load()['done'], 5)
        self.assertEqual(json.loads(path.read_text())['done'], 99)

    def test_corrupt_old_experience_is_not_silently_reset(self):
        (self.rt / 'jq_exp.json').write_text('{broken')
        with self.assertRaises(json.JSONDecodeError):
            jqexp.on_done()

    def test_concurrent_experience_increments_are_not_lost(self):
        jqexp.load()
        with ThreadPoolExecutor(max_workers=6) as pool:
            list(pool.map(lambda _: jqexp.on_done(), range(12)))
        self.assertEqual(jqexp.load()['done'], 12)

    def test_transaction_failure_rolls_back_memory_counter_affect_and_marker(self):
        frame, world = self.frame(), self.world()
        with patch.object(affect, 'feel', side_effect=OSError('injected')):
            with self.assertRaises(presence.RunStopped):
                self.complete(world, frame)
        state = self.snapshot()
        self.assertEqual(len(state['docs']), 1)  # only query evidence
        self.assertTrue(runtime.pending_projections())
        self.assertEqual(jqexp.load().get('done', 0), 0)
        self.recover(world)
        self.assert_once(world)

    def test_process_exit_before_enqueue_recovers_saved_input(self):
        self.crash('before_enqueue')
        world = runtime.load('world', {}, strict=True)
        self.assertIn('quest_record_pending', world)
        self.recover(world)
        self.assert_once(world)

    def test_process_exit_after_enqueue_recovers_without_model(self):
        self.crash('after_enqueue')
        world = runtime.load('world', {}, strict=True)
        self.recover(world)
        self.assert_once(world)

    def test_process_exit_during_database_transaction_rolls_back_then_recovers(self):
        self.crash('during_transaction')
        self.assertEqual(len(self.snapshot()['docs']), 1)
        world = runtime.load('world', {}, strict=True)
        self.recover(world)
        self.assert_once(world)

    def test_process_exit_before_world_checkpoint_does_not_repeat_database_effects(self):
        self.crash('world_checkpoint')
        world = runtime.load('world', {}, strict=True)
        self.recover(world)
        self.assert_once(world)

    def test_process_exit_after_world_before_bus_recovers_notice_once(self):
        self.crash('before_world')
        world = runtime.load('world', {}, strict=True)
        self.recover(world)
        self.assert_once(world)

    def test_process_exit_after_bus_does_not_append_duplicate(self):
        self.crash('after_bus')
        before = Path(bus.BUS).read_bytes()
        world = runtime.load('world', {}, strict=True)
        self.recover(world)
        self.assert_once(world)
        self.assertEqual(Path(bus.BUS).read_bytes(), before)

    def test_recovered_database_record_retains_pending_notification_after_write_failure(self):
        self.crash('world_checkpoint')
        # An older world snapshot has no pending field; persisted queue is authoritative.
        world = self.world()
        with patch.object(bus, 'push', side_effect=OSError('notification disk')):
            with self.assertRaises(presence.RunStopped):
                self.recover(world)
        saved = runtime.load('world', {}, strict=True)
        self.assertIn('quest_record_pending', saved)
        self.recover(saved)
        self.assert_once(saved)

    def test_real_world_merge_does_not_resurrect_cleared_pending_or_report_fields(self):
        frame, world = self.frame(), self.world()
        with presence.run_scope(world, lambda: brain._save_world(world)), \
                patch.object(understand, 'parse', return_value=SEMANTIC):
            refresh.quest({}, world, lambda: frame)
        saved = runtime.load('world', {}, strict=True)
        self.assertNotIn('quest_record_pending', saved)
        self.assertNotIn('quest_report', saved)

    def test_brain_startup_recovers_before_new_loop(self):
        self.crash('after_enqueue')
        def loop(steps, world):
            self.assertEqual(steps, 0)
            self.assert_once(world)
        with patch.object(brain, 'INSTANCE', str(self.root)), \
                patch.object(brain, '_run_loop', side_effect=loop), \
                patch.object(brain, 'send_wait', side_effect=AssertionError('game called')):
            brain.main(0)

    def test_legacy_completion_without_projection_is_not_guessed_or_reapplied(self):
        frame = self.frame()
        q = {'source': {k: frame[k] for k in ('memory_id', 'event_id', 'received_at')},
             'name': '送信', 'raw': RAW, 'finished': True, 'has_task': True,
             'interpretation_kind': 'model', 'provenance_status': 'linked'}
        events.remember_task_completion(q)
        world = self.world()
        with self.assertRaises(presence.RunStopped):
            self.complete(world, frame)
        self.assertNotIn('quest_done', world)
        self.assertEqual(jqexp.load().get('done', 0), 0)

    def test_new_identity_with_equal_text_is_a_new_completion(self):
        world = self.world()
        self.complete(world, self.frame())
        world.update(self.world(), jq_ts=0)
        self.complete(world, self.frame('query-two'))
        self.assertEqual(world['quest_done'], 2)
        self.assertEqual(jqexp.load()['done'], 2)
        self.assertEqual(len(bus.recent()), 2)

    def test_corrupt_pending_record_fails_closed(self):
        for value in ({}, {'version': 999}, 'bad'):
            with self.subTest(value=value), self.assertRaises(presence.RunStopped):
                self.recover({'quest_record_pending': value})


class DurableBusTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='aqi-bus-once-')
        self.addCleanup(self.tmp.cleanup)
        self.file = Path(self.tmp.name) / 'bus.jsonl'
        guard = patch.object(bus, 'BUS', str(self.file))
        guard.start(); self.addCleanup(guard.stop)

    def test_stable_id_is_written_once_across_retries_and_threads(self):
        def push(_):
            return bus.push('mud', 'quest_done', '送信', id='stable', once=True, refs=[1])
        with ThreadPoolExecutor(max_workers=6) as pool:
            rows = list(pool.map(push, range(12)))
        self.assertEqual(len(self.file.read_text().splitlines()), 1)
        self.assertTrue(all(row == rows[0] for row in rows))

    def test_stable_id_with_conflicting_payload_is_rejected(self):
        bus.push('mud', 'quest_done', '送信', id='stable', once=True)
        before = self.file.read_bytes()
        with self.assertRaises(ValueError):
            bus.push('mud', 'quest_done', '寻物', id='stable', once=True)
        self.assertEqual(self.file.read_bytes(), before)

    def test_truncated_bus_fails_closed_without_append(self):
        self.file.write_text('{"id":"stable"')
        with self.assertRaises(ValueError):
            bus.push('mud', 'quest_done', '送信', id='stable', once=True)
        self.assertEqual(self.file.read_text(), '{"id":"stable"')

    def test_once_requires_explicit_identity(self):
        with self.assertRaises(ValueError):
            bus.push('mud', 'quest_done', '送信', once=True)

    def check_sync_failure_retry(self, directory):
        original = os.fsync
        def sync(fd):
            if stat.S_ISDIR(os.fstat(fd).st_mode) == directory:
                raise OSError('injected sync failure')
            return original(fd)
        with patch.object(bus.os, 'fsync', side_effect=sync):
            with self.assertRaises(OSError):
                bus.push('mud', 'quest_done', '送信', id='stable', once=True)
            # A visible but unconfirmed append cannot acknowledge a retry.
            with self.assertRaises(OSError):
                bus.push('mud', 'quest_done', '送信', id='stable', once=True)
        row = bus.push('mud', 'quest_done', '送信', id='stable', once=True)
        self.assertEqual(row['id'], 'stable')
        self.assertEqual(len(self.file.read_text().splitlines()), 1)

    def test_failed_file_sync_is_retried_before_acknowledgement(self):
        self.check_sync_failure_retry(directory=False)

    def test_failed_directory_sync_is_retried_before_acknowledgement(self):
        self.check_sync_failure_retry(directory=True)


if __name__ == '__main__':
    unittest.main()
