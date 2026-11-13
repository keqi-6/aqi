"""Task interpretations retain query evidence. Completion fixtures are synthetic."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from aqi.core import presence, runtime, store
from aqi.game import events, refresh
from aqi.mind import understand
from aqi.social import affect
import brain
import bus

DONE = '你已经完成『送信』任务，回去复命。'
SEMANTIC = {'has_task': True, 'finished': True, 'target': '送信', 'action': '',
            'goal': '回去复命', 'tags': []}


class QuestProvenanceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='aqi-quest-provenance-')
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        (root / 'runtime').mkdir()
        for guard in (patch.object(store, 'DB', str(root / 'data/store.db')),
                      patch.object(runtime, 'INSTANCE', str(root)),
                      patch.object(runtime, 'BASE', str(root / 'runtime')),
                      patch.object(bus, 'BUS', str(root / 'runtime/bus.jsonl')),
                      patch.object(affect, '_now', return_value=1000.0)):
            guard.start(); self.addCleanup(guard.stop)

    def world(self):
        return {'quest': {'has_task': True, 'finished': False, 'name': '送信'}}

    def frame(self, hint=DONE, raw=None):
        frame = {'raw': raw if raw is not None else hint + '\n> '}
        events.remember_task_receipt(frame)
        return {k: v for k, v in dict(frame, hint=hint).items() if k != 'raw'}

    def run_refresh(self, world, frame=None, semantic=SEMANTIC):
        def read():
            if frame is None:
                self.fail('cached hint should not send a query')
            return frame
        with patch.object(understand, 'parse', return_value=semantic):
            return refresh.quest({}, world, read)

    def completions(self):
        c = store._conn()
        try:
            ids = [r[0] for r in c.execute("SELECT id FROM docs WHERE source='mud.quest_completion'")]
        finally:
            c.close()
        return [store.get(i) for i in ids]

    def assert_linked(self, world, frame, method):
        q = world.get('quest', {})
        self.assertEqual(q.get('provenance_status'), 'linked')
        self.assertEqual(q['source']['memory_id'], frame['memory_id'])
        self.assertEqual(q['source']['event_id'], frame['event_id'])
        self.assertEqual(q['interpretation_kind'], method)
        rows = self.completions()
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row['meta']['refs'], [frame['memory_id']])
        self.assertEqual(row['meta']['evidence_kind'], 'task_completion_interpretation')
        self.assertEqual(row['meta']['source_kind'], 'derived')
        self.assertEqual(row['meta']['interpretation_kind'], method)
        self.assertEqual(row['meta']['hint'], DONE)
        self.assertEqual(store.get(frame['memory_id'])['meta']['source_kind'], 'mixed_unclassified')
        notice = bus.recent()[0]
        self.assertEqual(notice['refs'], [row['id']])
        self.assertEqual(notice['source_refs'], [frame['memory_id']])
        self.assertNotIn('intentions', world)

    def test_structured_read_keeps_default_string_interface(self):
        with patch.object(brain, 'send_wait', return_value=DONE + '\n> '):
            self.assertEqual(brain.read_jq(), DONE)
            frame = brain.read_jq(with_receipt=True)
        self.assertEqual(frame['hint'], DONE)
        self.assertEqual(store.get(frame['memory_id'])['event_id'], frame['event_id'])
        self.assertNotIn('raw', frame)  # raw belongs to the source record

    def test_brain_refresh_passes_receipt_to_task_consumer(self):
        world = self.world()
        with patch.object(brain, 'send_wait', return_value=DONE + '\n> '), \
                patch.object(brain.REG, 'dispatch'), patch.object(brain.cogloop, 'run'), \
                patch.object(refresh, 'context'), patch.object(refresh, 'social', return_value=([], [])), \
                patch.object(understand, 'parse', return_value=SEMANTIC):
            brain._refresh({}, world)
        self.assertEqual(world['quest'].get('provenance_status'), 'linked')
        self.assertEqual(len(self.completions()), 1)

    def test_semantic_completion_links_full_unfiltered_receipt(self):
        frame = self.frame(raw='【闲聊】甲：别处任务完成了\n' + '噪声\n' * 250 + DONE + '\n> ')
        world = self.world()
        self.assertEqual(self.run_refresh(world, frame), DONE)
        self.assert_linked(world, frame, 'model')

    def test_fallback_completion_keeps_its_interpretation_label(self):
        frame = self.frame()
        world = self.world()
        self.run_refresh(world, frame, semantic=None)
        self.assert_linked(world, frame, 'fallback')

    def test_saved_cache_reuses_source_without_query_or_duplicate_memory(self):
        frame = self.frame()
        world = self.world()
        self.run_refresh(world, frame)
        before = copy.deepcopy(self.completions())
        runtime.save('world', world)
        saved = runtime.load('world', {}, strict=True)
        self.run_refresh(saved)
        self.assert_linked(saved, frame, 'model')
        self.assertEqual(self.completions(), before)
        self.assertEqual(saved['quest_done'], 1)

    def test_manual_hint_change_cannot_reuse_cached_source(self):
        frame = self.frame('去药铺买药')
        world = {'jq_hint': DONE, 'jq_ts': time.time(), 'jq_receipt': frame}
        self.run_refresh(world)
        self.assertEqual(world['quest'].get('provenance_status'), 'legacy_unlinked')
        self.assertNotIn('source', world['quest'])

    def test_changed_cache_cannot_resurrect_source_when_text_is_changed_back(self):
        frame = self.frame()
        world = {'jq_hint': '去药铺买药', 'jq_ts': time.time(), 'jq_receipt': frame}
        self.run_refresh(world, semantic=None)
        world['jq_hint'] = DONE
        self.run_refresh(world)
        self.assertEqual(world['quest']['provenance_status'], 'legacy_unlinked')
        self.assertNotIn('source', world['quest'])

    def test_tampered_structured_hint_cannot_claim_unrelated_real_receipt(self):
        frame = self.frame('去药铺买药')
        frame['hint'] = DONE
        world = self.world()
        with self.assertRaises(presence.RunStopped) as stopped:
            self.run_refresh(world, frame)
        self.assertEqual(stopped.exception.reason, 'storage_fault')
        self.assertNotIn('quest_done', world)
        self.assertEqual(runtime.load('jq_exp', {}).get('done', 0), 0)
        self.assertEqual(self.completions(), [])
        self.assertEqual(bus.recent(), [])

    def test_new_legacy_callback_cannot_inherit_previous_query_source(self):
        old = self.frame()
        world = {'jq_hint': DONE, 'jq_ts': 0, 'jq_receipt': old}
        self.run_refresh(world, DONE)
        self.assertEqual(world['quest'].get('provenance_status'), 'legacy_unlinked')
        self.assertNotIn('source', world['quest'])
        self.assertNotIn('jq_receipt', world)

    def test_legacy_finished_cache_is_not_reconstructed_by_matching_text(self):
        self.frame()
        world = self.world()
        world.update(jq_hint=DONE, jq_ts=time.time())
        self.run_refresh(world)
        self.assertEqual(world['quest'].get('provenance_status'), 'legacy_unlinked')
        self.assertEqual(self.completions(), [])
        self.assertEqual(world['quest_done'], 1)

    def test_equal_text_new_queries_keep_distinct_completion_evidence(self):
        frames = [self.frame(), self.frame()]
        for frame in frames:
            self.run_refresh(self.world(), frame)
        rows = self.completions()
        self.assertEqual(len(rows), 2)
        self.assertNotEqual(rows[0]['event_id'], rows[1]['event_id'])
        self.assertEqual([r['meta']['refs'] for r in rows], [[f['memory_id']] for f in frames])

    def test_same_source_replayed_from_old_world_deduplicates_memory_only(self):
        frame = self.frame()
        self.run_refresh(self.world(), frame)
        before = copy.deepcopy(self.completions())
        self.run_refresh(self.world(), json.loads(json.dumps(frame)))
        self.assertEqual(len(before), 1)
        self.assertEqual(self.completions(), before)
        # jq_exp, affect, world and bus recovery deliberately belongs to the next stage.

    def test_invalid_source_stops_before_completion_effects(self):
        frame = self.frame()
        frame['event_id'] = 'another-receipt'
        world = self.world()
        with self.assertRaises(presence.RunStopped) as stopped:
            self.run_refresh(world, frame)
        self.assertEqual(stopped.exception.reason, 'storage_fault')
        self.assertEqual(runtime.load('jq_exp', {}).get('done', 0), 0)
        self.assertNotIn('quest_done', world)
        self.assertEqual(bus.recent(), [])

    def test_completion_memory_failure_stops_before_state_effects(self):
        frame = self.frame()
        world = self.world()
        with patch.object(events.facade, 'remember_event', side_effect=OSError('disk')):
            with self.assertRaises(presence.RunStopped):
                self.run_refresh(world, frame)
        self.assertEqual(runtime.load('jq_exp', {}).get('done', 0), 0)
        self.assertNotIn('quest_done', world)
        self.assertEqual(affect.current()['play'], .2)
        self.assertEqual(bus.recent(), [])

    def test_empty_and_login_responses_have_no_task_interpretation_source(self):
        for raw in ('', '请输入密码：\n> ', ' \n\t'):
            with self.subTest(raw=raw), patch.object(brain, 'send_wait', return_value=raw):
                frame = brain.read_jq(with_receipt=True)
                world = {}
                self.run_refresh(world, frame, semantic=None)
                self.assertNotIn('source', world.get('quest', {}))
                self.assertNotIn('quest_done', world)
        self.assertEqual(self.completions(), [])


if __name__ == '__main__':
    unittest.main()
