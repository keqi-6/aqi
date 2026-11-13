"""AQI-LIFE-20261102: durable stop/recovery, no live game or model requests."""
import copy
import json
import os
from pathlib import Path
import socket
import sqlite3
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch, Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import brain
import budget
from aqi.core import presence, runtime, llmcfg, driver
from aqi.game import action_runner, result
from aqi import cli, cli_body, cli_brain, cli_service
from aqi.transport.mud import MudCLI
from test_budget_ledger import config


class LifecycleTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="aqi-life-")
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.cfg = config(hard=1, wind=0.6)
        self.db = self.root / "store.db"
        sqlite3.connect(self.db).close()
        for obj, name, value in [
                (budget, "LEDGER", str(self.db)), (budget, "INSTANCE", str(self.root)),
                (budget, "LOG", str(self.root / "usage.jsonl")),
                (runtime, "BASE", str(self.root)),
                (presence, "LIFECYCLE", str(self.root / "lifecycle.json")),
                (driver, "PATH", str(self.root / "driver.lock")),
                (driver, "TOKEN_PATH", str(self.root / "driver.token")),
                (brain, "INSTANCE", str(self.root)), (cli_brain, "INSTANCE", str(self.root)),
                (llmcfg, "INSTANCE", str(self.root))]:
            p = patch.object(obj, name, value)
            p.start()
            self.addCleanup(p.stop)
        self.p = patch.object(llmcfg, "creds", return_value=self.cfg)
        self.p.start()
        self.addCleanup(self.p.stop)
        # Any accidental external request fails before leaving the test process.
        p = patch("urllib.request.urlopen", side_effect=AssertionError("no HTTP in lifecycle tests"))
        p.start()
        self.addCleanup(p.stop)
        budget.initialize_ledger()
        presence.lifecycle_write("running", "", phase="planning")

    def spend(self, tokens):
        rid = budget.reserve(self.cfg, "cheap", "fixture", tokens, purpose="finish")
        budget.settle(rid, {"prompt_tokens": 100_000, "completion_tokens": tokens})

    def scope(self, world):
        return presence.run_scope(world, lambda: runtime.save("world", world))

    def body(self):
        b = MudCLI.__new__(MudCLI)
        b.connected, b.logged_in = True, True
        b.sock, b.buf, b.last_error, b.last_ok_at, b.auto_login = None, "", "", 0, True
        b._send_raw = Mock()
        b.read_until = Mock()
        b.connect = Mock(side_effect=AssertionError("must not reconnect"))
        return b

    def test_stop_pierces_legacy_fallback(self):
        @presence.model_boundary
        def fail(**kwargs):
            raise budget.BudgetPaused("cap")
        with self.scope({}), self.assertRaises(presence.RunStopped) as caught:
            try:
                fail()
            except Exception:
                self.fail("ordinary fallback swallowed cancellation")
        self.assertEqual(caught.exception.reason, "budget_paused")

    def test_model_fault_and_budget_fault_are_distinct(self):
        for error, reason in [(TimeoutError(), "model_fault"),
                              (budget.BudgetUnavailable("corrupt"), "budget_fault")]:
            @presence.model_boundary
            def fail(**kwargs):
                raise error
            with self.scope({}), self.assertRaises(presence.RunStopped) as caught:
                fail()
            self.assertEqual(caught.exception.reason, reason)

    def test_judge_interruption_preserves_raw_unknown_and_stops_commands(self):
        world, sent = {}, []
        def send(cmd):
            sent.append(cmd)
            return "游戏原始回显；尚未确认喝水效果"
        with self.scope(world), patch.object(result, "judge", side_effect=presence.RunStopped("budget_paused")), \
                self.assertRaises(presence.RunStopped):
            action_runner.run_commands(["drink hulu", "north"], {}, world, send,
                                       lambda **kw: ({"location": "fixture"}, ""))
        saved = runtime.load("world", strict=True)
        self.assertEqual(sent, ["drink hulu"])
        self.assertFalse(saved["last_command_results"][0]["known"])
        self.assertFalse(saved["last_command_results"][0]["ok"])
        self.assertIn("原始回显", saved["last_command_results"][0]["raw"])
        self.assertEqual(saved["last_state"]["location"], "fixture")

    def test_hard_cap_blocks_send(self):
        self.spend(100_000)
        send = Mock()
        with self.scope({}), self.assertRaises(presence.RunStopped) as caught:
            cli_body.CLIClient().send("north")
        self.assertEqual(caught.exception.reason, "budget_paused")
        with self.scope({}), patch.object(cli, "send", send), self.assertRaises(presence.RunStopped):
            cli_body.CLIClient().send("north")
        send.assert_not_called()

    def test_wind_down_only_finishes_selected_activity(self):
        self.spend(50_000)  # exactly 0.6 CNY
        seen = []
        @presence.model_boundary
        def model(**kw):
            seen.append(kw["purpose"])
        @presence.finish_call
        def finish():
            presence.boundary()
            model(purpose="normal")
        with self.scope({}):
            finish()
            with self.assertRaises(presence.RunStopped) as caught:
                presence.boundary()
        self.assertEqual(caught.exception.reason, "wind_down")
        self.assertEqual(seen, ["finish"])
        self.assertEqual(presence.lifecycle_read()["phase"], "planning")

    def test_finish_restoration_failure_stops(self):
        @presence.finish_call
        def activity():
            return 1
        with self.scope({}), patch.object(presence, "lifecycle_write", side_effect=[None, OSError()]), \
                self.assertRaises(presence.RunStopped) as caught:
            activity()
        self.assertEqual(caught.exception.reason, "storage_fault")
        self.assertFalse(presence.active())

    def test_disconnect_twice_sends_quit_once_even_if_server_refuses(self):
        b = self.body()
        first, second = b.disconnect_once(), b.disconnect_once()
        b._send_raw.assert_called_once_with("quit")
        b.connect.assert_not_called()
        self.assertTrue(first["socket_closed"])
        self.assertFalse(first["server_closed"])
        self.assertFalse(second["quit_attempted"])

    def test_disconnect_send_error_still_closes(self):
        b = self.body()
        b._send_raw.side_effect = OSError("fixture")
        report = b.disconnect_once()
        self.assertEqual(report["error"], "OSError")
        self.assertTrue(report["socket_closed"])

    def test_service_auth_pause_and_no_auto_reconnect(self):
        b = self.body()
        with driver.acquire() as lease:
            b._run_token = lease.token
            self.assertIsNone(cli_service._instance_request(b, {"cmd": "look", "token": lease.token}))
            for req in [{"cmd": "look"}, {"control": "resume", "token": "wrong"}]:
                self.assertEqual(cli_service._instance_request(b, req)["error"], "invalid_driver")
            ack = cli_service._instance_request(b, {"control": "pause", "token": lease.token})
            self.assertTrue(ack["cleanup"]["socket_closed"])
            response = cli_service._instance_request(b, {"cmd": "look", "token": lease.token})
            self.assertEqual(response["stop_reason"], "resume_required")
            presence.lifecycle_write("paused", "budget_paused")
            response = cli_service._instance_request(b, {"cmd": "look", "token": lease.token})
            self.assertEqual(response["stop_reason"], "budget_paused")
        b.connect.assert_not_called()

    def test_service_rechecks_budget_and_finishing_phase(self):
        b = self.body()
        self.spend(50_000)
        with driver.acquire() as lease:
            b._run_token = lease.token
            presence.lifecycle_write("running", "", phase="finishing")
            self.assertIsNone(cli_service._instance_request(b, {"cmd": "look", "token": lease.token}))
            response = cli_service._instance_request(b, {"control": "resume", "token": lease.token})
            self.assertEqual(response["stop_reason"], "wind_down")
        b.connect.assert_not_called()

    def test_service_status_does_not_send_or_connect(self):
        b = self.body()
        status = cli_service._instance_request(b, {"control": "status"})
        self.assertTrue(status["transport"]["connected"])
        b._send_raw.assert_not_called()
        b.connect.assert_not_called()

    def test_run_preserves_pause_until_explicit_resume(self):
        presence.lifecycle_write("paused", "budget_paused", saved=True)
        calls = []
        def control(op, **kw):
            calls.append(op)
            return {"cleanup": {"socket_closed": True}}
        with patch.object(cli, "control", side_effect=control), patch.object(brain, "main") as main:
            self.assertEqual(cli_brain.run(1), 3)
            main.assert_not_called()
            self.assertEqual(presence.lifecycle_read()["reason"], "budget_paused")
            self.assertEqual(cli_brain.run(1, resume=True), 0)
            main.assert_called_once_with(1)
        self.assertEqual(calls, ["pause", "resume", "pause"])
        self.assertFalse(driver.held())

    def test_explicit_resume_does_not_reset_spend(self):
        presence.lifecycle_write("paused", "budget_paused")
        self.spend(100_000)
        with patch.object(cli, "control", return_value={"cleanup": {"socket_closed": True}}) as control, \
                patch.object(brain, "main") as main:
            self.assertEqual(cli_brain.run(1, resume=True), 3)
            main.assert_not_called()
        self.assertEqual([x.args[0] for x in control.call_args_list], ["pause"])
        self.assertEqual(budget.ledger_summary(self.cfg)["spent_cny"], 1)

    def test_save_failure_still_disconnects_and_reports_unsaved(self):
        presence.lifecycle_write("idle", "not_started")
        with patch.object(brain, "_save_world", side_effect=OSError("disk full")), \
                patch.object(cli, "control", return_value={"cleanup": {"socket_closed": True}}) as control:
            self.assertEqual(cli_brain.run(1), 4)
        state = presence.lifecycle_read()
        self.assertEqual(state["reason"], "storage_fault")
        self.assertFalse(state["saved"])
        self.assertEqual([x.args[0] for x in control.call_args_list], ["resume", "pause"])

    def test_cleanup_failure_does_not_claim_offline_or_replace_budget_reason(self):
        presence.lifecycle_write("paused", "budget_paused")
        with patch.object(cli, "control", side_effect=TimeoutError()):
            self.assertEqual(cli_brain.run(), 4)
        state = presence.lifecycle_read()
        self.assertEqual(state["reason"], "budget_paused")
        self.assertFalse(state["cleanup"]["socket_closed"])

    def test_failed_restart_does_not_become_normal_pause(self):
        presence.lifecycle_write("failed", "model_fault")
        with patch.object(cli, "control", return_value={"cleanup": {"socket_closed": True}}):
            self.assertEqual(cli_brain.run(), 4)
        self.assertEqual(presence.lifecycle_read()["state"], "failed")

    def test_save_failure_during_budget_stop_is_failure_exit(self):
        presence.lifecycle_write("idle", "not_started")
        stopped = presence.RunStopped("budget_paused")
        stopped.save_error = "storage_fault"
        with patch.object(brain, "main", side_effect=stopped), \
                patch.object(cli, "control", return_value={"cleanup": {"socket_closed": True}}):
            self.assertEqual(cli_brain.run(), 4)
        self.assertEqual(presence.lifecycle_read()["reason"], "budget_paused")
        self.assertFalse(presence.lifecycle_read()["saved"])

    def test_recovery_keeps_goals_discards_short_plan_and_old_learning(self):
        runtime.save("world", {"plan": {"steps": ["attack target"]},
                     "intentions": ["help friend"], "turn_results": [{"known": False, "cmd": "drink hulu"}],
                     "transport_pending": {"cmd": "drink hulu", "raw": "uncertain"}})
        seen = []
        def loop(steps, world):
            seen.append(copy.deepcopy(world))
            raise presence.RunStopped("budget_paused")
        with patch.object(brain, "_run_loop", side_effect=loop), self.assertRaises(presence.RunStopped) as stop:
            brain.main(1)
        self.assertTrue(stop.exception.saved)
        self.assertIsNone(seen[0]["plan"])
        self.assertIsNone(seen[0]["turn_results"])
        self.assertEqual(seen[0]["intentions"], ["help friend"])
        self.assertEqual(seen[0]["interrupted_activity"]["transport"]["raw"], "uncertain")
        self.assertTrue(runtime.load("world")["needs_reconcile"])

    def test_corrupt_world_is_not_replaced_by_blank_character(self):
        path = self.root / "world.json"
        path.write_text("{broken")
        with self.assertRaises(presence.RunStopped) as stop:
            brain.main(1)
        self.assertEqual(stop.exception.reason, "storage_fault")
        self.assertEqual(path.read_text(), "{broken")

    def test_budget_stop_after_raw_saves_before_disconnect(self):
        presence.lifecycle_write("idle", "not_started")
        sent, cleaned = [], []
        def observe(**kw):
            self.spend(100_000)
            return {"location": "fixture"}, ""
        def judge(*args):
            llmcfg.chat([], retries=1)  # Real reservation gate: no HTTP budget remains.
        def loop(steps, world):
            action_runner.run_commands(["drink hulu", "north"], {}, world,
                                       lambda cmd: sent.append(cmd) or "uncertain raw", observe)
        def control(op, **kw):
            if op == "pause":
                cleaned.append(runtime.load("world", strict=True))
            return {"cleanup": {"socket_closed": True}}
        with patch.object(brain, "_run_loop", side_effect=loop), \
                patch.object(result, "judge", side_effect=judge), \
                patch.object(cli, "control", side_effect=control):
            self.assertEqual(cli_brain.run(2), 3)
        self.assertEqual(sent, ["drink hulu"])
        self.assertEqual(cleaned[0]["last_command_results"][0]["raw"], "uncertain raw")
        self.assertFalse(cleaned[0]["last_command_results"][0]["known"])
        self.assertTrue(presence.lifecycle_read()["saved"])
        self.assertEqual(presence.lifecycle_read()["reason"], "budget_paused")

    def test_budget_stop_preserves_reason_when_final_save_fails(self):
        def loop(steps, world):
            raise presence.RunStopped("budget_paused")
        with patch.object(brain, "_run_loop", side_effect=loop), \
                patch.object(brain, "_save_world", side_effect=[None, OSError()]), \
                self.assertRaises(presence.RunStopped) as caught:
            brain.main(1)
        self.assertEqual(caught.exception.reason, "budget_paused")
        self.assertEqual(caught.exception.save_error, "storage_fault")
        self.assertFalse(caught.exception.saved)

    def test_recovery_observes_before_any_decision(self):
        runtime.save("world", {"plan": {"steps": ["attack target"]}})
        order = []
        def observe(world, skills):
            order.append("observe")
            self.assertIsNone(world["plan"])
            self.assertTrue(world["needs_reconcile"])
            return {"location": "fresh fixture"}
        def decide(*args):
            order.append("decide")
            raise presence.RunStopped("budget_paused")
        with patch.object(brain, "Skills"), patch.object(brain, "_observe_ctx", side_effect=observe), \
                patch.object(brain, "_refresh", return_value=("", [], "")), \
                patch.object(brain, "_decide", side_effect=decide), \
                self.assertRaises(presence.RunStopped):
            brain.main(1)
        self.assertEqual(order, ["observe", "decide"])

    def test_wind_down_blocks_next_turn_and_nonessential_reflection(self):
        self.spend(50_000)
        from aqi.memory import judge as memory_judge
        with patch.object(brain, "_observe_ctx") as observe, \
                patch.object(memory_judge, "reflect_turn") as reflect:
            for steps in (0, 1):
                with self.assertRaises(presence.RunStopped) as stopped:
                    brain.main(steps)
                self.assertEqual(stopped.exception.reason, "wind_down")
            observe.assert_not_called()
            reflect.assert_not_called()

    def test_recovery_rejects_room_filled_from_old_history(self):
        world = {"needs_reconcile": True, "last_known_location": "old room"}
        with self.scope(world), patch.object(brain, "observe", return_value=(
                {"location": "old room", "look_ok": False}, "incomplete raw")), \
                self.assertRaises(presence.RunStopped) as stopped:
            brain._observe_ctx(world, Mock())
        self.assertEqual(stopped.exception.reason, "observation_fault")
        self.assertTrue(world["needs_reconcile"])

    def test_transport_failures_are_unknown_and_distinct(self):
        for response, error, reason in [({"error": "body_disconnected"}, None, "disconnected"),
                                        (None, ConnectionError(), "service_fault")]:
            world = {}
            with self.scope(world), patch.object(cli, "send", return_value=response, side_effect=error), \
                    self.assertRaises(presence.RunStopped) as stopped:
                cli_body.CLIClient().send("drink hulu")
            self.assertEqual(stopped.exception.reason, reason)
            self.assertFalse(runtime.load("world")["transport_pending"]["known"])

    def test_real_unix_service_starts_offline_and_pause_cannot_reconnect(self):
        # Event-driven local IPC. Only the game transport is fake; serve/control/send are real.
        ready = threading.Event()
        done = threading.Event()
        errors = []
        socket_path = str(self.root / "cli.sock")
        b = self.body()
        b.close()
        def connect():
            b.connected = b.logged_in = True
        b.connect = Mock(side_effect=connect)
        b.send = Mock(return_value="fixture raw")
        original_socket = socket.socket
        class Finished(BaseException):
            pass
        class Listener:
            def __init__(self):
                self.sock = original_socket(socket.AF_UNIX, socket.SOCK_STREAM)
                self.count = 0
            def bind(self, addr): self.sock.bind(addr)
            def listen(self, backlog):
                self.sock.listen(backlog)
                ready.set()
            def fileno(self):
                # 服务现在先等socket就绪；终止事件也在进入等待前交付。
                if self.count == 6:
                    raise Finished()
                return self.sock.fileno()
            def accept(self):
                if self.count == 6:
                    raise Finished()
                self.count += 1
                return self.sock.accept()
            def close(self): self.sock.close()
        def serve():
            try:
                cli_service.serve(socket_path)
            except Finished:
                pass
            except BaseException as e:
                errors.append(e)
                ready.set()
            finally:
                done.set()
        thread = threading.Thread(target=serve, daemon=True)
        def factory(*args, **kw):
            # accept() constructs a socket with fileno; keep that real too.
            if threading.current_thread() is thread and "fileno" not in kw:
                return Listener()
            return original_socket(*args, **kw)
        # acquire_lock's default is bound at import; pass the temporary lock explicitly.
        acquire = cli_service.acquire_lock
        with patch.object(cli_service, "INSTANCE", str(self.root)), \
                patch.object(cli_service, "SOCK", socket_path), \
                patch.object(cli_service, "LOCK", str(self.root / "cli.lock")), \
                patch.object(cli_service, "acquire_lock", side_effect=lambda: acquire(str(self.root / "cli.lock"))), \
                patch.object(cli_service, "MudCLI", return_value=b), \
                patch.object(cli, "SOCK", socket_path), patch.object(socket, "socket", side_effect=factory):
            with driver.acquire() as lease:
                thread.start()
                self.assertTrue(ready.wait(5), "server readiness event")
                self.assertEqual(errors, [])
                status = cli.control("status")
                self.assertFalse(status["transport"]["connected"])
                self.assertEqual(b.connect.call_count, 0)
                self.assertFalse(cli.control("resume", token=lease.token)["error"])
                self.assertEqual(cli.send("look", token=lease.token, parse=False)["raw"], "fixture raw")
                self.assertTrue(cli.control("pause", token=lease.token)["cleanup"]["socket_closed"])
                self.assertFalse(cli.control("pause", token=lease.token)["cleanup"]["quit_attempted"])
                self.assertEqual(cli.send("look", token=lease.token)["stop_reason"], "resume_required")
                self.assertTrue(done.wait(5), "server completion event")
            self.assertEqual(errors, [])
        self.assertEqual(b.connect.call_count, 1)
        self.assertEqual(b.send.call_count, 1)
        b._send_raw.assert_called_once_with("quit")


if __name__ == "__main__":
    unittest.main()
