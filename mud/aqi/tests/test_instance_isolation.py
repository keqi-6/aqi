"""AQI-LIFE-20261102：独立进程验证新旧实例资源，不使用真实游戏/模型。"""
import json
import os
from pathlib import Path
import selectors
import socket
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch, mock_open

MUD = Path(__file__).resolve().parents[2]
REPO = MUD.parent
sys.path.insert(0, str(MUD))


def probe(mode, args):
    # 子进程必须测试真实默认，不能被 paths 的测试 argv 自动隔离掩盖。
    sys.argv[0] = "instance-probe"
    from aqi.core import paths
    if mode == "legacy":
        return {"data": paths.DATA, "sock": paths.CLI_SOCK, "usage": paths.TOKEN_USAGE,
                "creds": paths.credential_paths(), "model": paths.MODEL_CONFIG}
    from aqi.core import runtime, store, driver, llmcfg
    from aqi import cli, cli_service
    from aqi.transport import mud as transport
    from aqi.social import people
    from aqi.mind import card
    import budget, wake, brain, reflect3
    if mode == "paths":
        return {"db": store.DB, "runtime": runtime.BASE, "client": cli.SOCK,
                "server": cli_service.SOCK, "service_lock": cli_service.LOCK,
                "driver": driver.PATH, "token": driver.TOKEN_PATH,
                "mud_log": transport.LOG, "usage": llmcfg.USAGE, "budget": budget.LOG,
                "config": llmcfg.CFG_PATH, "creds": paths.credential_paths()[0],
                "world": brain.STATE, "reflect": reflect3.STATE, "wake": wake.PATH}
    if mode == "write":
        marker = args[0]
        store.put("events", marker, world="mud")
        runtime.save("world", {"marker": marker})
        people.touch("person", marker)
        wake.request(marker)
        llmcfg.log_usage(marker, {"prompt_tokens": 1})
        return {"written": marker}
    if mode == "read":
        with store._conn() as c:
            rows = c.execute("SELECT ns,text FROM docs").fetchall()
        return {"rows": rows, "world": runtime.load("world", {}), "people": runtime.load("people", {}),
                "wake": wake.peek(), "card": card.load(),
                "usage": Path(llmcfg.USAGE).read_text() if Path(llmcfg.USAGE).exists() else ""}
    if mode == "missing":
        attempts = []
        def missing(path, *a, **kw):
            attempts.append(str(path))
            raise FileNotFoundError(path)
        body = transport.MudCLI(login=False)
        body.connect = lambda *a: None
        body.read_until = lambda *a: ""
        with patch.object(transport, "open", missing, create=True):
            try:
                body.login()
            except RuntimeError:
                pass
        with patch("sqlite3.connect", side_effect=AssertionError("不应读取旧聊天账本")):
            chat = budget._chat_rows()
        return {"attempts": attempts, "model": llmcfg.creds(), "chat": chat}
    if mode == "mud-only":
        from aqi.game import refresh
        from aqi.social import qq_mind
        import bus
        world = {}
        with patch.object(bus, "recent", side_effect=AssertionError("不读取 QQ 消息")):
            refresh.social(world)
            group = qq_mind.latest_group()
        with patch.object(llmcfg.urllib.request, "urlopen", side_effect=AssertionError("不调用模型")):
            try:
                llmcfg.chat([], side="chat")
            except RuntimeError as e:
                blocked = str(e)
        return {"heard": world["heard_qq"], "group": group, "blocked": blocked}
    if mode == "creds":
        body = transport.MudCLI(login=False)
        sent = []
        body.buf = "您的英文名字"
        body.connect = lambda *a: None
        body.read_until = lambda *a: ""
        def send(value):
            sent.append(value)
            body.buf = "密码" if len(sent) == 1 else "测试房间"
        body._send_raw = send
        with patch.object(transport, "room_in", lambda text: text == "测试房间"):
            body.login()
        return {"sent": sent}
    if mode == "locks":
        lease = driver.acquire()
        body_lock = cli_service.acquire_lock()
        if lease:
            lease.release()
        if body_lock is not None:
            cli_service.release_lock(body_lock)
        return {"driver": lease is not None, "body": body_lock is not None,
                "reject": cli_service._driver_reject({"cmd": "north", "token": args[0]})}
    if mode == "send":
        return cli.send("look")
    if mode == "hold":
        lease = driver.acquire()
        lock = cli_service.acquire_lock()
        assert lease is not None and lock is not None
        with socket.socket(socket.AF_UNIX) as srv, selectors.DefaultSelector() as sel:
            srv.bind(cli.SOCK)
            srv.listen(2)
            sel.register(sys.stdin, selectors.EVENT_READ)
            sel.register(srv, selectors.EVENT_READ)
            print(json.dumps({"token": lease.token}), flush=True)
            try:
                running = True
                while running:
                    for event, _ in sel.select():
                        if event.fileobj is sys.stdin:
                            sys.stdin.readline()
                            running = False
                        else:
                            conn, _ = srv.accept()
                            with conn:
                                data = b""
                                while not data.endswith(b"\n"):
                                    data += conn.recv(4096)
                                conn.sendall((json.dumps({"instance": paths.INSTANCE}) + "\n").encode())
            finally:
                lease.release()
                cli_service.release_lock(lock)
                os.unlink(cli.SOCK)
        return None
    raise AssertionError(mode)


class InstanceIsolationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="aqi-i-", dir="/tmp")
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.a, self.b = self.base / "a", self.base / "b"
        for root in (self.a, self.b):
            completed = subprocess.run([sys.executable, str(MUD / "aqi/core/paths.py"), "--init-instance"],
                                       env=self.env(root), capture_output=True, text=True)
            self.assertEqual(completed.returncode, 0, completed.stderr)

    def env(self, root=None, **extra):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("AQI_", "AQI2_"))}
        env.update(AQI_ROOT=str(REPO), AQI_MUD=str(MUD), AQI_EMBED_DISABLED="1", PYTHONDONTWRITEBYTECODE="1")
        if root:
            env["AQI_INSTANCE"] = str(root)
        env.update(extra)
        return env

    def run_probe(self, root, mode, *args, **extra):
        result = subprocess.run([sys.executable, __file__, "--probe", mode, *args],
                                env=self.env(root, **extra), capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_default_paths_remain_legacy(self):
        result = self.run_probe(None, "legacy")
        self.assertEqual(result["sock"], "/tmp/aqi_cli.sock")
        self.assertEqual(result["usage"], "/tmp/token_usage.jsonl")
        self.assertEqual(result["model"], "/opt/astrbot/data/cmd_config.json")
        self.assertEqual(result["data"], str(REPO / "data"))

    def test_primary_paths_are_local_and_client_matches_service(self):
        a, b = (self.run_probe(root, "paths") for root in (self.a, self.b))
        for root, values in ((self.a, a), (self.b, b)):
            self.assertTrue(all(Path(value).is_relative_to(root) for value in values.values()))
            self.assertEqual(values["client"], values["server"])
            self.assertEqual(values["usage"], values["budget"])
        self.assertTrue(set(a.values()).isdisjoint(b.values()))

    def test_data_and_relationships_survive_restart_without_cross_read(self):
        initial = self.run_probe(self.b, "read")
        self.assertEqual(initial["people"], {})
        self.assertEqual(initial["world"], {})
        self.assertTrue(all(ns == "self" for ns, _ in initial["rows"]))
        self.assertEqual(initial["card"]["grown"], {"traits": [], "habits": [], "rules": [], "bonds": []})
        self.assertNotIn("QQ", initial["card"]["core"]["identity"])
        for root, marker in ((self.a, "only-A"), (self.b, "only-B")):
            self.run_probe(root, "write", marker)
        for root, marker, other in ((self.a, "only-A", "only-B"), (self.b, "only-B", "only-A")):
            state = self.run_probe(root, "read")
            self.assertIn(["events", marker], state["rows"])
            self.assertNotIn(other, json.dumps(state))
            self.assertEqual(state["people"]["person"]["name"], marker)
            self.assertEqual(state["world"]["marker"], marker)
            self.assertEqual(state["wake"]["reason"], marker)

    def test_missing_config_never_uses_legacy_credentials(self):
        state = self.run_probe(self.a, "missing")
        self.assertEqual(state["attempts"], [str(self.a / "config/mud.json")])
        self.assertIsNone(state["model"])
        self.assertEqual(state["chat"], [])
        for root, account in ((self.a, "fake-a"), (self.b, "fake-b")):
            (root / "config/mud.json").write_text(json.dumps({"english": account, "password": "test-only"}))
            self.assertEqual(self.run_probe(root, "creds")["sent"], [account, "test-only"])

    def test_override_and_symlink_escape_are_rejected(self):
        for extra in ({"AQI_DATA": str(self.b / "data")}, {"AQI_CLI_SOCK": str(self.b / "runtime/cli.sock")},
                      {"AQI_MODEL_CONFIG": "/opt/astrbot/data/cmd_config.json"}):
            result = subprocess.run([sys.executable, __file__, "--probe", "paths"],
                                    env=self.env(self.a, **extra), capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("越界", result.stderr)
        (self.a / "config/mud.json").symlink_to(self.b / "config/mud.json")
        result = subprocess.run([sys.executable, __file__, "--probe", "paths"], env=self.env(self.a),
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("越界", result.stderr)

    def test_initializing_existing_instance_never_resets_it(self):
        self.run_probe(self.a, "write", "keep-me")
        result = subprocess.run([sys.executable, str(MUD / "aqi/core/paths.py"), "--init-instance"],
                                env=self.env(self.a), capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.run_probe(self.a, "read")["world"]["marker"], "keep-me")

    def test_mud_only_ignores_qq_and_refuses_chat_model(self):
        state = self.run_probe(self.a, "mud-only")
        self.assertEqual(state["heard"], [])
        self.assertEqual(state["group"], "")
        self.assertIn("不启用 QQ", state["blocked"])

    def test_process_filter_separates_new_and_legacy(self):
        from aqi.core import procs
        for active, other, expected in ((str(self.a), str(self.a), True), (str(self.a), str(self.b), False),
                                        (str(self.a), "", False), ("", str(self.a), False), ("", "", True)):
            with self.subTest(active=active, other=other), patch.object(procs, "INSTANCE", active), \
                    patch("builtins.open", mock_open(read_data=("AQI_INSTANCE=" + other + "\0").encode())):
                self.assertEqual(procs.same_instance(123), expected)
        with patch("builtins.open", side_effect=PermissionError):
            self.assertFalse(procs.same_instance(123))

    def test_bootstrap_wrapper_and_legacy_entry_guards(self):
        root = self.base / "c"
        env = self.env(None, PATH=str(Path(sys.executable).parent) + os.pathsep + os.environ["PATH"])
        initialized = subprocess.run(["bash", str(REPO / "scripts/bootstrap.sh"), "--instance", str(root)],
                                     env=env, capture_output=True, text=True)
        self.assertEqual(initialized.returncode, 0, initialized.stderr)
        self.assertTrue((root / "config/model.json.example").exists())
        self.assertFalse((root / "config/model.json").exists())
        # boot.sh 已随旧 session 通路删除，不再是入口。
        for path in (REPO / "scripts/bootstrap.sh", MUD / "daemon.sh", REPO / "scripts/watchdog.sh"):
            stopped = subprocess.run(["bash", str(path)], env=self.env(self.a), capture_output=True, text=True)
            self.assertEqual(stopped.returncode, 2, path)

    def test_two_live_local_bodies_and_tokens_are_independent(self):
        processes = []
        try:
            tokens = []
            for root in (self.a, self.b):
                p = subprocess.Popen([sys.executable, __file__, "--probe", "hold"], env=self.env(root),
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                processes.append(p)
                tokens.append(json.loads(p.stdout.readline())["token"])
            self.assertNotEqual(*tokens)
            for root, token, foreign in ((self.a, tokens[0], tokens[1]), (self.b, tokens[1], tokens[0])):
                own = self.run_probe(root, "locks", token)
                self.assertEqual(own, {"driver": False, "body": False, "reject": ""})
                self.assertEqual(self.run_probe(root, "locks", foreign)["reject"], "driver_busy")
                self.assertEqual(self.run_probe(root, "send")["instance"], str(root))
        finally:
            for p in processes:
                p.communicate("stop\n")
                self.assertEqual(p.returncode, 0)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--probe"]:
        answer = probe(sys.argv[2], sys.argv[3:])
        if answer is not None:
            print(json.dumps(answer, ensure_ascii=False))
    else:
        unittest.main()
