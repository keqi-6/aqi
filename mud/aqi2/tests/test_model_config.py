"""AQI-LIFE-20261102: model replacement uses the existing gateway, offline only."""
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from aqi.core import llmcfg


class ModelConfigTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.cfg = Path(self.tmp.name) / 'model.json'
        self.usage = Path(self.tmp.name) / 'usage.jsonl'
        for name, value in [('CFG_PATH', str(self.cfg)), ('USAGE', str(self.usage)), ('INSTANCE', '')]:
            p = patch.object(llmcfg, name, value)
            p.start()
            self.addCleanup(p.stop)
        self.write()

    def write(self, **changes):
        cfg = dict(provider='chat_completions', api_base='https://model.example/v1',
                   api_key='test-only', model='daily-model', deep_model='deep-model')
        cfg.update(changes)
        self.cfg.write_text(json.dumps(cfg))

    def response(self, content=' choice '):
        return io.BytesIO(json.dumps({'choices': [{'message': {'content': content}}],
                                     'usage': {'prompt_tokens': 11, 'completion_tokens': 7}}).encode())

    def invoke(self, **kw):
        with patch.object(llmcfg.urllib.request, 'urlopen', return_value=self.response()) as call:
            self.assertEqual(llmcfg.chat([{'role': 'user', 'content': 'test'}], **kw), 'choice')
            request = call.call_args.args[0]
            return request, json.loads(request.data)

    def test_default_route_and_usage(self):
        req, body = self.invoke()
        self.assertEqual(req.full_url, 'https://model.example/v1/chat/completions')
        self.assertEqual(req.get_header('Authorization'), 'Bearer test-only')
        self.assertEqual(body['model'], 'daily-model')
        row = json.loads(self.usage.read_text())
        self.assertEqual((row['model'], row['in'], row['out']), ('daily-model', 11, 7))
        self.assertNotIn('test-only', self.usage.read_text())
        self.assertNotIn('messages', row)

    def test_deep_and_explicit_override(self):
        self.assertEqual(self.invoke(profile='deep')[1]['model'], 'deep-model')
        self.assertEqual(self.invoke(profile='deep', model='explicit')[1]['model'], 'explicit')

    def test_deep_falls_back(self):
        self.write(deep_model='')
        self.assertEqual(self.invoke(profile='deep')[1]['model'], 'daily-model')

    def test_legacy_and_selected_source(self):
        self.cfg.write_text(json.dumps({'provider_sources': [
            {'id': 'deepseek_source', 'key': ['old-test']},
            {'id': 'other', 'key': 'other-test', 'api_base': 'https://other.example/v1'}]}))
        req, body = self.invoke()
        self.assertEqual(body['model'], 'deepseek-chat')
        self.assertEqual(req.full_url, 'https://api.deepseek.com/v1/chat/completions')
        cfg = json.loads(self.cfg.read_text())
        cfg.update(provider_id='other', model='other-model')
        self.cfg.write_text(json.dumps(cfg))
        self.assertEqual(self.invoke()[1]['model'], 'other-model')

    def test_environment_key_does_not_fallback(self):
        self.write(api_key_env='AQI_TEST_KEY')
        with patch.dict(os.environ, {'AQI_TEST_KEY': 'env-test'}):
            self.assertEqual(self.invoke()[0].get_header('Authorization'), 'Bearer env-test')
        with patch.dict(os.environ, {'AQI_TEST_KEY': ''}):
            self.assertIsNone(llmcfg.creds())

    def test_reload_then_invalid_or_disabled_stops_calls(self):
        self.invoke()
        self.write(model='replacement')
        self.assertEqual(self.invoke()[1]['model'], 'replacement')
        for text in ['{', '{}', json.dumps({'enabled': False})]:
            self.cfg.write_text(text)
            with patch.object(llmcfg.urllib.request, 'urlopen') as network:
                with self.assertRaises(RuntimeError):
                    llmcfg.chat([])
                network.assert_not_called()

    def test_bad_config_and_url(self):
        for change in [dict(api_key=''), dict(model=''), dict(provider='unsupported'),
                       dict(api_base='http://remote.example/v1'),
                       dict(api_base='https://user:secret@model.example/v1'),
                       dict(api_base='https://model.example/v1?key=secret')]:
            self.write(**change)
            self.assertIsNone(llmcfg.creds(), change)

    def test_local_endpoint_and_full_path(self):
        self.write(api_base='http://127.0.0.1:1234/v1/chat/completions')
        self.assertEqual(self.invoke()[0].full_url, 'http://127.0.0.1:1234/v1/chat/completions')

    def test_invalid_response_raises_and_records_usage(self):
        with patch.object(llmcfg.urllib.request, 'urlopen', return_value=self.response(None)):
            with self.assertRaises(ValueError):
                llmcfg.chat([], retries=1)
        self.assertEqual(json.loads(self.usage.read_text())['in'], 11)

    def test_retry_does_not_return_fake_text(self):
        with patch.object(llmcfg.urllib.request, 'urlopen', side_effect=[TimeoutError(), self.response()]), \
                patch.object(llmcfg.time, 'sleep') as delay:
            self.assertEqual(llmcfg.chat([], retries=2), 'choice')
            delay.assert_called_once()

    def test_invalid_options_and_qq_gate(self):
        for opts in [dict(profile='typo'), dict(retries=0), dict(model='')]:
            with self.assertRaises(ValueError):
                llmcfg.chat([], **opts)
        with patch.object(llmcfg, 'INSTANCE', '/fake-instance'):
            with self.assertRaises(RuntimeError):
                llmcfg.chat([], side='chat')

    def test_reflection_uses_deep_profile(self):
        import reflect3
        with patch.object(llmcfg, 'ask_system', return_value='{}') as ask:
            self.assertEqual(reflect3.llm('evidence'), '{}')
            self.assertEqual(ask.call_args.kwargs['profile'], 'deep')


if __name__ == '__main__':
    unittest.main()
