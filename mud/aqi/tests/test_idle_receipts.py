"""AQI-LIFE-20261102: idle receive fragments are evidence, not game facts."""
import codecs
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from aqi.core import presence, runtime, store
from aqi.memory import facade
from aqi import cli_service
from aqi.transport import mud as transport


class IdleReceiptTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='aqi-idle-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / 'runtime').mkdir()
        for p in (patch.object(store, 'DB', str(self.root / 'data/store.db')),
                  patch.object(runtime, 'INSTANCE', str(self.root)),
                  patch.object(runtime, 'BASE', str(self.root / 'runtime')),
                  patch.object(presence, 'LIFECYCLE', str(self.root / 'runtime/lifecycle.json')),
                  patch.object(cli_service, 'INSTANCE', str(self.root))):
            p.start(); self.addCleanup(p.stop)
        presence.lifecycle_write('running', '')

    def body(self):
        a, b = socket.socketpair()
        self.addCleanup(a.close); self.addCleanup(b.close)
        a.setblocking(False)
        cli = transport.MudCLI(login=False)
        cli.sock, cli.connected, cli.logged_in = a, True, True
        cli._run_token = 'test-run'
        cli._decoder = codecs.getincrementaldecoder('utf-8')('replace')
        cli.buf = 'old command reply\n> '
        self.addCleanup(cli.close)
        return cli, b

    def rows(self):
        c = store._conn()
        try:
            return c.execute('SELECT * FROM docs ORDER BY id').fetchall()
        finally:
            c.close()

    def test_ready_game_socket_is_received_without_local_client(self):
        cli, peer = self.body()
        srv, client = socket.socketpair()
        self.addCleanup(srv.close); self.addCleanup(client.close)
        peer.sendall('路人告诉你：你死了，任务完成了。\n'.encode())
        with patch('wake.request') as wake:
            self.assertFalse(cli_service._wait_request(srv, cli))
            self.assertEqual(len(self.rows()), 1)
            wake.assert_called_once_with('mud')
        event = store.get(self.rows()[0][0])
        self.assertEqual(event['meta']['raw'], '路人告诉你：你死了，任务完成了。\n')
        self.assertEqual(event['source'], 'mud.idle')
        self.assertEqual(event['meta']['source_kind'], 'mixed_unclassified')
        self.assertEqual(event['meta']['boundary'], 'recv_chunk')
        self.assertNotIn('ok', event['meta'])

    def test_receipt_replay_preserves_row_and_equal_text_new_frame_is_distinct(self):
        first = {'raw': '风声\n'}
        facade.remember_transport_receipt(first)
        before = self.rows()
        facade.remember_transport_receipt(json.loads(json.dumps(first)))
        self.assertEqual(before, self.rows())
        second = {'raw': first['raw']}
        facade.remember_transport_receipt(second)
        self.assertEqual(len(self.rows()), 2)
        self.assertNotEqual(first['event_id'], second['event_id'])
        first['raw'] = '不同内容'
        with self.assertRaises(store.EventConflict):
            facade.remember_transport_receipt(first)

    def test_receive_does_not_wait_for_prompt_or_steal_next_command_reply(self):
        cli, peer = self.body()
        peer.sendall('独立片段'.encode())
        with patch.object(cli, 'connect', side_effect=AssertionError('no reconnect')), \
                patch.object(cli, 'read_prompt', side_effect=AssertionError('no prompt wait')):
            self.assertEqual(cli.receive_idle(), '独立片段')
            self.assertEqual(cli.buf, '')
            self.assertEqual(cli.receive_idle(), '')
            self.assertEqual(cli.buf, '')
        peer.sendall(b'look response\n> ')
        self.assertEqual(cli.send('look'), 'look response\n> ')
        self.assertEqual(peer.recv(100), b'look\n')

    def test_utf8_split_and_multiple_fragments_have_no_loss_or_buffer_growth(self):
        cli, peer = self.body()
        raw = '张三告诉你：你好。\n'
        encoded = raw.encode()
        chunks = []
        for piece in (encoded[:1], encoded[1:8], encoded[8:]):
            peer.sendall(piece)
            chunks.append(cli.receive_idle())
            self.assertEqual(cli.buf, '')
        self.assertEqual(''.join(chunks), raw)

    def test_disconnect_does_not_reconnect(self):
        cli, peer = self.body()
        peer.close()
        with patch.object(cli, 'connect', side_effect=AssertionError('no reconnect')):
            cli_service._receive_idle(cli)
            self.assertEqual(cli.receive_idle(), '')
        self.assertFalse(cli.connected)
        self.assertEqual(self.rows(), [])

    def test_pause_drops_connection_without_read_or_wake(self):
        cli, peer = self.body()
        presence.lifecycle_write('paused', 'budget_paused')
        peer.sendall('不该继续读'.encode())
        with patch.object(cli, 'receive_idle', side_effect=AssertionError('paused')), \
                patch('wake.request') as wake:
            cli_service._receive_idle(cli)
            wake.assert_not_called()
        self.assertFalse(cli.connected)
        self.assertEqual(self.rows(), [])
        self.assertEqual(presence.lifecycle_read()['reason'], 'budget_paused')

    def test_storage_fault_closes_body_and_never_wakes(self):
        cli, peer = self.body()
        peer.sendall('路人告诉你：你好\n'.encode())
        with patch.object(facade, 'remember_transport_receipt', side_effect=OSError('disk')), \
                patch('wake.request') as wake:
            with self.assertRaises(OSError):
                cli_service._receive_idle(cli)
            wake.assert_not_called()
        self.assertFalse(cli.connected)
        self.assertIsNone(cli._run_token)
        self.assertEqual(presence.lifecycle_read()['reason'], 'storage_fault')

    def test_idle_receipt_creates_no_fact_state_or_social_projection(self):
        cli, peer = self.body()
        peer.sendall('路人说道：你死了，任务完成了。\n'.encode())
        cli_service._receive_idle(cli)
        c = runtime._db()
        try:
            self.assertEqual(c.execute("SELECT count(*) FROM docs WHERE ns != 'events'").fetchone()[0], 0)
            self.assertEqual(c.execute('SELECT count(*) FROM state_projections').fetchone()[0], 0)
            self.assertEqual(c.execute('SELECT count(*) FROM runtime_state').fetchone()[0], 0)
        finally:
            c.close()

    def test_local_request_and_game_ready_are_both_serviced(self):
        cli, peer = self.body()
        srv, client = socket.socketpair()
        self.addCleanup(srv.close); self.addCleanup(client.close)
        client.sendall(b'local request\n')
        peer.sendall('风声\n'.encode())
        self.assertTrue(cli_service._wait_request(srv, cli))
        self.assertEqual(len(self.rows()), 1)
        self.assertEqual(srv.recv(100), b'local request\n')

    def test_whitespace_fragment_is_preserved_and_empty_read_is_not_an_event(self):
        self.assertIsNone(facade.remember_transport_receipt({'raw': ''}))
        frame = {'raw': '\n  \n'}
        memory_id = facade.remember_transport_receipt(frame)
        self.assertIsNotNone(memory_id)
        self.assertEqual(store.get(memory_id)['meta']['raw'], '\n  \n')

    def test_split_wake_format_requests_once_without_repeating_old_match(self):
        cli, peer = self.body()
        with patch('wake.request') as wake:
            for raw in ('张三告', '诉你', '：你好\n'):
                peer.sendall(raw.encode())
                cli_service._receive_idle(cli)
        wake.assert_called_once_with('mud')
        self.assertEqual(''.join(store.get(r[0])['meta']['raw'] for r in self.rows()),
                         '张三告诉你：你好\n')

    def test_invalid_lifecycle_closes_before_receive(self):
        cli, peer = self.body()
        with patch.object(presence, 'lifecycle_read', side_effect=ValueError('invalid')), \
                patch.object(cli, 'receive_idle', side_effect=AssertionError('no read')):
            with self.assertRaises(ValueError):
                cli_service._receive_idle(cli)
        self.assertFalse(cli.connected)

    def test_real_service_receives_before_first_local_request(self):
        cli, peer = self.body()
        ready, stored, done = threading.Event(), threading.Event(), threading.Event()
        errors = []
        sock_path = str(self.root / 'cli.sock')
        original_socket, original_remember = socket.socket, facade.remember_transport_receipt
        class Finished(BaseException):
            pass
        class Listener:
            def __init__(self):
                self.sock = original_socket(socket.AF_UNIX, socket.SOCK_STREAM)
                self.accepted = False
            def fileno(self):
                if self.accepted:
                    raise Finished()
                return self.sock.fileno()
            def bind(self, path): self.sock.bind(path)
            def listen(self, n): self.sock.listen(n); ready.set()
            def accept(self):
                self.accepted = True
                return self.sock.accept()
            def close(self): self.sock.close()
        def remember(frame):
            result = original_remember(frame)
            stored.set()  # Wait for the committed receipt, not a timer or polling.
            return result
        def worker():
            try:
                cli_service.serve(sock_path)
            except Finished:
                pass
            except BaseException as error:
                errors.append(error)
                ready.set(); stored.set()
            finally:
                done.set()
        thread = threading.Thread(target=worker, daemon=True)
        def factory(*args, **kw):
            if threading.current_thread() is thread and 'fileno' not in kw:
                return Listener()
            return original_socket(*args, **kw)
        acquire = cli_service.acquire_lock
        with patch.object(cli_service, 'SOCK', sock_path), \
                patch.object(cli_service, 'LOCK', str(self.root / 'cli.lock')), \
                patch.object(cli_service, 'acquire_lock', side_effect=lambda: acquire(str(self.root / 'cli.lock'))), \
                patch.object(cli_service, 'MudCLI', return_value=cli), \
                patch.object(facade, 'remember_transport_receipt', side_effect=remember), \
                patch.object(socket, 'socket', side_effect=factory):
            thread.start()
            self.assertTrue(ready.wait(5), 'listener readiness event')
            self.assertEqual(errors, [])
            peer.sendall('环境片段\n'.encode())
            self.assertTrue(stored.wait(5), 'receipt commit event, before any client connects')
            self.assertEqual(errors, [])
            self.assertEqual(len(self.rows()), 1)
            with original_socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
                client.settimeout(5)
                client.connect(sock_path)
                client.sendall(b'{"control":"status"}\n')
                self.assertIn('transport', json.loads(client.recv(65536)))
            self.assertTrue(done.wait(5), 'service completion event')
            thread.join()
            self.assertEqual(errors, [])
            self.assertFalse(cli.connected)

    def test_process_exit_after_receipt_commit_keeps_replay_identity(self):
        script = self.root / 'crash.py'
        script.write_text('''import codecs, os, socket
from unittest.mock import patch
from aqi.memory import facade
from aqi import cli_service
from aqi.transport import mud as transport
a,b=socket.socketpair()
a.setblocking(False)
cli=transport.MudCLI(login=False)
cli.sock,cli.connected,cli.logged_in=a,True,True
cli._run_token="fixture"
cli._decoder=codecs.getincrementaldecoder("utf-8")("replace")
b.sendall("路人告诉你：你好\\n".encode())
remember=facade.remember_transport_receipt
def committed(frame):
    remember(frame)
    os._exit(37)
with patch.object(facade,"remember_transport_receipt",side_effect=committed):
    cli_service._receive_idle(cli)
''')
        mud = Path(__file__).resolve().parents[2]
        env = {k: v for k, v in os.environ.items() if not k.startswith('AQI')}
        env.update(AQI_ROOT=str(mud.parent), AQI_MUD=str(mud), AQI_INSTANCE=str(self.root),
                   AQI_DATA=str(self.root / 'data'), AQI_RUNTIME=str(self.root / 'runtime'),
                   AQI_EMBED_DISABLED='1', PYTHONPATH=str(mud), PYTHONDONTWRITEBYTECODE='1')
        result = subprocess.run([sys.executable, str(script)], env=env, capture_output=True)
        self.assertEqual(result.returncode, 37, result.stderr.decode())
        before = self.rows()
        self.assertEqual(len(before), 1)
        event = store.get(before[0][0])
        facade.remember_transport_receipt({'raw': event['meta']['raw'],
                                           'event_id': event['event_id'],
                                           'received_at': event['meta']['observed_at']})
        self.assertEqual(self.rows(), before)

    def test_status_rpc_between_fragments_keeps_wake_format_tail(self):
        cli, peer = self.body()
        cli.receive_idle = unittest.mock.Mock(side_effect=['张三告', '诉你：你好\n'])
        class Finished(BaseException):
            pass
        class Client:
            def recv(self, size): return b'{"control":"status"}\n'
            def sendall(self, data): pass
            def close(self): pass
        class Server:
            def bind(self, path): Path(path).touch()
            def listen(self, n): pass
            def accept(self): return Client(), None
            def close(self): pass
        server = Server()
        readiness = iter(([cli.sock], [server], [cli.sock]))
        def ready(*args):
            try:
                return next(readiness), [], []
            except StopIteration:
                raise Finished()
        acquire = cli_service.acquire_lock
        path = str(self.root / 'cli.sock')
        with patch.object(cli_service, 'SOCK', path), \
                patch.object(cli_service, 'LOCK', str(self.root / 'cli.lock')), \
                patch.object(cli_service, 'acquire_lock', side_effect=lambda: acquire(str(self.root / 'cli.lock'))), \
                patch.object(cli_service, 'MudCLI', return_value=cli), \
                patch.object(socket, 'socket', return_value=server), \
                patch.object(cli_service.select, 'select', side_effect=ready), \
                patch('wake.request') as wake:
            with self.assertRaises(Finished):
                cli_service.serve(path)
        self.assertEqual(len(self.rows()), 2)
        wake.assert_called_once_with('mud')


if __name__ == '__main__':
    unittest.main()
