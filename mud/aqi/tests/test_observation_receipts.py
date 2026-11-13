"""AQI-LIFE-20261102 1f-2b-2b: observation ingress preserves evidence."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from aqi.core import presence, runtime, store
from aqi.game import events
from aqi.body.body import Body
import brain


class ObservationReceiptTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='aqi-observation-')
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / 'data').mkdir(); (self.root / 'runtime').mkdir()
        for guard in (patch.object(store, 'DB', str(self.root / 'data/store.db')),
                      patch.object(runtime, 'INSTANCE', str(self.root)),
                      patch.object(runtime, 'BASE', str(self.root / 'runtime')),
                      patch.object(presence, 'LIFECYCLE', str(self.root / 'runtime/lifecycle.json'))):
            guard.start(); self.addCleanup(guard.stop)

    def state(self, raw='未明谷 - ★\n路人说道：你死了，任务完成了。\n> '):
        return {'raw': raw, 'room': '未明谷', 'location': '未明谷', 'look_ok': True,
                'hp_num': {}, 'body_fresh': False, 'observed_at': 10}

    def rows(self):
        c = store._conn()
        try:
            return c.execute('SELECT * FROM docs ORDER BY id').fetchall()
        finally:
            c.close()

    def ingress(self, st, dispatch=None, world=None, body=None):
        reg = SimpleNamespace(ctx={}, dispatch=dispatch or (lambda *a: None))
        observation = (patch.object(brain, 'BODY', body) if body is not None else
                       patch.object(brain, 'observe', return_value=(st, st.get('raw', ''))))
        with observation, \
                patch.object(brain, 'REG', reg), \
                patch('aqi.game.learning.confirm_pending', return_value=[]), \
                patch.object(brain.worldmap, 'load', return_value={}), \
                patch.object(brain.memory_os, 'working', return_value=[]):
            return brain._observe_ctx(world if world is not None else {}, {})

    def test_ingress_commits_full_receipt_before_observation_plugins(self):
        raw = '环境噪声\n' * 200 + '路人说道：你死了，任务完成了。\n> '
        st = self.state(raw)
        def dispatch(hook, ctx, state, world):
            self.assertEqual(hook, 'on_observe')
            self.assertEqual(len(self.rows()), 1)
            event = store.get(state['observation_memory_id'])
            self.assertEqual(event['meta']['raw'], raw)
            self.assertEqual(event['event_id'], state['observation_event_id'])
            self.assertEqual(event['kind'], 'observation')
            self.assertEqual(event['source'], 'mud.observation')
            self.assertEqual(event['meta']['evidence_kind'], 'observation_receipt')
            self.assertEqual(event['meta']['source_kind'], 'mixed_unclassified')
            self.assertNotIn('ok', event['meta'])
        self.ingress(st, dispatch)
        self.assertGreater(st['observation_received_at'], 10)
        self.assertNotEqual(st['observation_received_at'], st['observed_at'])

    def test_replay_of_serialized_frame_keeps_entire_database_row(self):
        st = self.state()
        self.ingress(st)
        before = self.rows()
        replay = json.loads(json.dumps(st))
        self.ingress(replay)
        self.assertEqual(self.rows(), before)
        self.assertEqual(replay['observation_memory_id'], st['observation_memory_id'])

    def test_equal_raw_in_new_frames_is_not_content_deduplicated(self):
        first, second = self.state(), self.state()
        self.ingress(first); self.ingress(second)
        self.assertEqual(len(self.rows()), 2)
        self.assertNotEqual(first['observation_event_id'], second['observation_event_id'])

    def test_changed_raw_under_existing_identity_is_rejected(self):
        st = self.state()
        self.ingress(st)
        before = self.rows()
        st['raw'] = '另一段回显\n> '
        with self.assertRaises(store.EventConflict):
            self.ingress(st)
        self.assertEqual(before, self.rows())

    def test_empty_frame_does_not_store_fallback_location_as_evidence(self):
        st = self.state(' \n')
        st['look_ok'] = False
        self.ingress(st)
        self.assertEqual(self.rows(), [])
        self.assertNotIn('observation_event_id', st)

    def test_failed_look_preserves_raw_without_claiming_old_room(self):
        st = self.state('你要看什么？\n> ')
        st.update(look_ok=False, room='', location='上次的房间')
        self.ingress(st)
        event = store.get(st['observation_memory_id'])
        self.assertEqual(event['meta']['raw'], '你要看什么？\n> ')
        self.assertEqual(event['meta']['loc'], '')
        self.assertFalse(event['meta']['look_ok'])
        self.assertEqual(st['location'], '上次的房间')

    def test_real_body_parser_does_not_promote_description_only_to_room_success(self):
        class ReplyBody(Body):
            def act(self, cmd, timeout=12, settle=0.0):
                return {'raw': '你要看什么？\n> ' if cmd == 'look' else ''}
        runtime.save('world', {'last_state': {'location': '上次的房间'}})
        st = self.ingress(None, body=ReplyBody())
        self.assertFalse(st['look_ok'])
        self.assertNotIn('look_at', st)
        self.assertEqual(st['location'], '上次的房间')
        event = store.get(st['observation_memory_id'])
        self.assertEqual(event['meta']['loc'], '')
        self.assertFalse(event['meta']['look_ok'])
        self.assertEqual(event['meta']['raw'], '你要看什么？\n> \n')

    def test_failed_reconciliation_still_preserves_received_evidence(self):
        st = self.state('你要看什么？\n> ')
        st['look_ok'] = False
        with presence.run_scope({}, lambda: None):
            with self.assertRaises(presence.RunStopped) as raised:
                self.ingress(st, world={'needs_reconcile': True})
        self.assertEqual(raised.exception.reason, 'observation_fault')
        self.assertEqual(len(self.rows()), 1)

    def test_storage_fault_stops_before_observation_plugins(self):
        def dispatch(*args):
            self.fail('plugins must not run after evidence storage failed')
        with presence.run_scope({}, lambda: None), \
                patch.object(events.facade, 'remember_event', side_effect=OSError('disk')):
            with self.assertRaises(presence.RunStopped) as raised:
                self.ingress(self.state(), dispatch)
        self.assertEqual(raised.exception.reason, 'storage_fault')

    def test_receipt_does_not_create_action_or_social_projection(self):
        world = {}
        self.ingress(self.state(), world=world)
        self.assertNotIn('turn_results', world)
        self.assertNotIn('quest_done', world)
        c = runtime._db()
        try:
            self.assertEqual(c.execute('SELECT count(*) FROM state_projections').fetchone()[0], 0)
            self.assertEqual(c.execute('SELECT count(*) FROM runtime_state').fetchone()[0], 0)
            self.assertEqual(c.execute("SELECT count(*) FROM docs WHERE ns='facts'").fetchone()[0], 0)
        finally:
            c.close()

    def test_process_exit_after_commit_before_plugins_keeps_replayable_receipt(self):
        mud = Path(__file__).resolve().parents[2]
        script = self.root / 'crash.py'
        script.write_text('''import json, os
from types import SimpleNamespace
from unittest.mock import patch
from aqi.core import store
import brain
state = {"raw":"真实回显\\n> ","look_ok":False,"observed_at":10}
def dispatch(*args):
    with open(os.environ["AQI_RUNTIME"] + "/frame.json", "w") as f:
        json.dump(state, f)
    os._exit(37)
with patch.object(brain,"observe",return_value=(state,state["raw"])), \\
     patch.object(brain,"REG",SimpleNamespace(ctx={},dispatch=dispatch)), \\
     patch("aqi.game.learning.confirm_pending",return_value=[]), \\
     patch.object(brain.worldmap,"load",return_value={}):
    brain._observe_ctx({}, {})
''')
        env = {k: v for k, v in os.environ.items() if not k.startswith('AQI')}
        env.update(AQI_ROOT=str(mud.parent), AQI_MUD=str(mud), AQI_INSTANCE=str(self.root),
                   AQI_DATA=str(self.root / 'data'), AQI_RUNTIME=str(self.root / 'runtime'),
                   AQI_EMBED_DISABLED='1', PYTHONPATH=str(mud), PYTHONDONTWRITEBYTECODE='1')
        result = subprocess.run([sys.executable, str(script)], env=env, cwd=mud.parent,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 37, result.stderr)
        self.assertEqual(len(self.rows()), 1)
        before = self.rows()
        st = json.loads((self.root / 'runtime/frame.json').read_text())
        self.ingress(st)
        self.assertEqual(self.rows(), before)


if __name__ == '__main__':
    unittest.main()
