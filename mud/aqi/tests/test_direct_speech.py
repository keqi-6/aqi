"""AQI-LIFE-20261102 1f-2b-2a: direct speech uses durable action receipts."""
import json
import os
from pathlib import Path
import sys
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from aqi.core import presence, runtime, store
from aqi.game import events, turn
from aqi.mind import mind
from aqi.transport.mud import BodyDisconnected


class DirectSpeechTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='aqi-speech-')
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / 'data').mkdir()
        (self.root / 'runtime').mkdir()
        for guard in (patch.object(runtime, 'INSTANCE', str(self.root)),
                      patch.object(runtime, 'BASE', str(self.root / 'runtime')),
                      patch.object(store, 'DB', str(self.root / 'data/store.db')),
                      patch.object(presence, 'LIFECYCLE', str(self.root / 'runtime/lifecycle.json')),
                      patch('bus.push')):
            guard.start()
            self.addCleanup(guard.stop)
        self.st = {'location': '测试房间'}
        self.world = {}
        self.observe = Mock(side_effect=AssertionError('speech must not trigger extra observation'))

    def take(self, text='核对回显', send=None):
        send = send if send is not None else Mock(return_value='> ')
        with patch.object(mind, 'decide', return_value={
                'action': 'say', 'text': text, 'think': '说一句话'}):
            return turn.take(self.st, self.world, {}, '', '', '', '', send, self.observe)

    def receipt(self):
        self.assertEqual(len(self.world.get('turn_results', [])), 1)
        return self.world['turn_results'][0]

    def test_raw_command_and_unknown_outcome_reach_record_contract(self):
        raw = '新手期内请使用qq频道交流，或使用register命令注册邮件，谢谢！\n> '
        result = self.take(send=Mock(return_value=raw))
        self.assertEqual(result[3:], (['say 核对回显'], raw))
        row = self.receipt()
        self.assertEqual(row['cmd'], 'say 核对回显')
        self.assertEqual(row['raw'], raw)
        self.assertEqual(row['loc'], '测试房间')
        self.assertFalse(row['known'])
        self.assertFalse(row['ok'])
        self.assertFalse(self.world['progress_ok'])
        self.observe.assert_not_called()

    def test_existing_eighty_character_limit_is_preserved(self):
        text = '甲' * 90
        send = Mock(return_value='> ')
        result = self.take(text, send)
        send.assert_called_once_with('say ' + text[:80])
        self.assertEqual(result[3], ['say ' + text[:80]])
        self.assertEqual(self.receipt()['cmd'], 'say ' + text[:80])

    def test_full_raw_is_not_limited_to_display_excerpt(self):
        raw = '环境噪声\n' * 100 + '> '
        result = self.take(send=Mock(return_value=raw))
        self.assertEqual(result[4], raw)
        self.assertEqual(self.receipt()['raw'], raw)

    def test_route_rejection_creates_no_sent_event(self):
        send = Mock()
        with patch('aqi.core.router.route', return_value={'ok': False, 'reason': 'test-drop'}):
            self.take(send=send)
        send.assert_not_called()
        self.assertNotIn('turn_results', self.world)
        self.assertEqual(self.world['route_drop']['reason'], 'test-drop')

    def test_empty_text_does_not_send_or_create_receipt(self):
        send = Mock()
        self.take('', send)
        send.assert_not_called()
        self.assertNotIn('turn_results', self.world)

    def test_known_protocol_error_is_not_progress(self):
        result = self.take(send=Mock(return_value='你不能这样做。\n> '))
        self.assertFalse(result[0])
        self.assertTrue(self.receipt()['known'])
        self.assertFalse(self.receipt()['ok'])
        self.assertFalse(self.world['progress_ok'])

    def test_identity_is_saved_before_send_and_kept_after_receipt(self):
        seen = []
        def send(command):
            rows = runtime.load('world', {}).get('last_command_results', [])
            self.assertEqual(len(rows), 1, 'identity must be checkpointed before sending')
            row = rows[0]
            self.assertEqual(row['stage'], 'prepared')
            self.assertFalse(row['known'])
            seen.append(row['event_id'])
            return '服务器原文\n> '
        with presence.run_scope(self.world, lambda: runtime.save('world', self.world)), \
                patch.object(presence, 'boundary'):
            self.take(send=send)
        saved = runtime.load('world')['last_command_results'][0]
        self.assertEqual(saved['event_id'], seen[0])
        self.assertEqual(saved['raw'], '服务器原文\n> ')
        self.assertEqual(saved['stage'], 'judged')
        self.assertEqual(self.receipt()['event_id'], seen[0])

    def test_disconnect_keeps_unknown_identity_and_does_not_resend(self):
        send = Mock(side_effect=BodyDisconnected('lost after write'))
        with presence.run_scope(self.world, lambda: runtime.save('world', self.world)), \
                patch.object(presence, 'boundary'):
            with self.assertRaises(BodyDisconnected):
                self.take(send=send)
        send.assert_called_once()
        rows = runtime.load('world').get('last_command_results', [])
        self.assertEqual(len(rows), 1)
        self.assertTrue(rows[0]['event_id'])
        self.assertFalse(rows[0]['known'])
        self.assertFalse(rows[0]['ok'])

    def test_interruption_after_receipt_keeps_full_raw_without_rejudging(self):
        raw = '噪声\n' * 100 + '> '
        with presence.run_scope(self.world, lambda: runtime.save('world', self.world)), \
                patch.object(presence, 'boundary'), \
                patch('aqi.game.result.judge', side_effect=presence.RunStopped('test-interruption')):
            with self.assertRaises(presence.RunStopped):
                self.take(send=Mock(return_value=raw))
        row = runtime.load('world')['last_command_results'][0]
        self.assertEqual(row['stage'], 'received')
        self.assertEqual(row['raw'], raw)
        self.assertFalse(row['known'])

    def test_identical_speech_is_distinct_but_replay_is_idempotent(self):
        identities = []
        for _ in range(2):
            result = self.take()
            rows = self.world.pop('turn_results', [])
            self.assertEqual(len(rows), 1)
            identities.append(rows[0]['event_id'])
            events.remember_social_action(self.world, self.st, self.st, result[1],
                                         result[3], result[4], '测试房间', None, rows)
            events.remember_social_action(self.world, self.st, self.st, result[1],
                                         result[3], result[4], '测试房间', None,
                                         json.loads(json.dumps(rows)))
        self.assertNotEqual(*identities)
        with store._conn() as c:
            self.assertEqual(c.execute('SELECT count(*) FROM docs').fetchone()[0], 2)
            self.assertEqual(c.execute('SELECT count(*) FROM state_projections').fetchone()[0], 4)
            self.assertEqual(c.execute('SELECT count(*) FROM runtime_state').fetchone()[0], 0)

    def test_social_commit_interruption_recovers_without_sending_or_model(self):
        result = self.take()
        rows = self.world.pop('turn_results', [])
        self.assertEqual(len(rows), 1)
        with presence.run_scope(self.world, lambda: runtime.save('world', self.world)), \
                patch.object(events, 'replay_social', side_effect=OSError('after commit')):
            with self.assertRaises(presence.RunStopped):
                events.remember_social_action(self.world, self.st, self.st, result[1],
                                             result[3], result[4], '测试房间', None, rows)
        recovered = runtime.load('world')
        with patch('aqi.core.llmcfg.chat', side_effect=AssertionError('model call')), \
                patch('aqi.cli.send', side_effect=AssertionError('game send')):
            self.assertEqual(events.resume_social_record(recovered), 2)
            self.assertEqual(events.resume_social_record(recovered), 0)
            self.assertEqual(events.replay_social(), 0)
        with store._conn() as c:
            self.assertEqual(c.execute('SELECT count(*) FROM docs').fetchone()[0], 1)

    def test_own_speech_is_preserved_without_becoming_environment_facts(self):
        import brain
        raw = '你说道：「你死了，获得100文，学会了技能。」\n> '
        result = self.take(send=Mock(return_value=raw))
        with patch.object(brain, '_save_world'), \
                patch.object(brain, 'REG', SimpleNamespace(plugins=[])), \
                patch('aqi.core.llmcfg.chat', side_effect=AssertionError('model call')):
            brain._record(self.world, self.st, result[2], result[0], result[1],
                          result[3], result[4], False, '')
        self.assertFalse(self.world.get('dead'))
        self.assertEqual(self.world.get('milestones', {}), {})
        self.assertEqual(self.world['last_out'], raw)
        with store._conn() as c:
            rows = c.execute('SELECT meta FROM docs').fetchall()
            self.assertEqual(len(rows), 1)
            self.assertEqual(json.loads(rows[0][0])['raw'], raw)
            states = dict(c.execute('SELECT name,value FROM runtime_state'))
            self.assertNotIn('last_appraisal', states)
            # selfstate 的只读投影可初始化空状态，但不能添加情绪或人物变化。
            for key in ('affect', 'people'):
                self.assertEqual(json.loads(states.get(key, '{}')), {})

    def test_own_error_phrase_echo_does_not_punish_or_create_failure_lesson(self):
        import brain
        text = '你不能这样说'
        raw = '你说道：「' + text + '。」\n> '
        result = self.take(text, Mock(return_value=raw))
        self.assertFalse(self.receipt()['known'])
        with patch.object(brain, '_save_world'), \
                patch.object(brain, 'REG', SimpleNamespace(plugins=[])), \
                patch('aqi.memory.lessons.record') as lesson, \
                patch('aqi.mind.intentions.fail') as fail, \
                patch('aqi.core.llmcfg.chat', side_effect=AssertionError('model call')):
            brain._record(self.world, self.st, result[2], result[0], result[1],
                          result[3], result[4], False, '')
        lesson.assert_not_called()
        fail.assert_not_called()
        with store._conn() as c:
            rows = c.execute('SELECT meta FROM docs').fetchall()
            self.assertEqual(len(rows), 1)
            meta = json.loads(rows[0][0])
            self.assertEqual(meta['raw'], raw)
            self.assertFalse(meta['known'])
            states = dict(c.execute('SELECT name,value FROM runtime_state'))
            self.assertNotIn('last_appraisal', states)
            for key in ('affect', 'people'):
                self.assertEqual(json.loads(states.get(key, '{}')), {})

    def crash_child(self, after_receipt):
        mud = Path(__file__).resolve().parents[2]
        script = self.root / 'crash.py'
        code = '''import os
from unittest.mock import patch
from aqi.core import presence, runtime
from aqi.game import turn
world = {}
def send(command):
    if not AFTER: os._exit(37)
    return "原始回显\\n> "
def judge(*args):
    os._exit(38)
with presence.run_scope(world, lambda: runtime.save("world", world)), \\
        patch("aqi.core.presence.boundary"), \\
        patch("aqi.mind.mind.decide", return_value={"action":"say","text":"核对"}), \\
        patch("aqi.game.result.judge", judge):
    turn.take({"location":"测试房间"},world,{},"","","","",send,None)
'''
        script.write_text('AFTER = ' + repr(after_receipt) + '\n' + code)
        env = {k: v for k, v in os.environ.items() if not k.startswith('AQI')}
        env.update(AQI_ROOT=str(mud.parent), AQI_MUD=str(mud), AQI_INSTANCE=str(self.root),
                   AQI_DATA=str(self.root / 'data'), AQI_RUNTIME=str(self.root / 'runtime'),
                   AQI_EMBED_DISABLED='1', PYTHONPATH=str(mud), PYTHONDONTWRITEBYTECODE='1')
        result = subprocess.run([sys.executable, str(script)], cwd=mud.parent, env=env,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 38 if after_receipt else 37, result.stderr)
        row = runtime.load('world')['last_command_results'][0]
        self.assertEqual(row['cmd'], 'say 核对')
        self.assertTrue(row['event_id'])
        self.assertFalse(row['known'])
        return row

    def test_process_exit_before_send_keeps_prepared_identity(self):
        self.assertEqual(self.crash_child(False)['stage'], 'prepared')

    def test_process_exit_after_receipt_keeps_raw_and_identity(self):
        row = self.crash_child(True)
        self.assertEqual(row['stage'], 'received')
        self.assertEqual(row['raw'], '原始回显\n> ')


if __name__ == '__main__':
    unittest.main()
