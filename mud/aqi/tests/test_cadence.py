"""P1.1：cadence 必须走 cli_brain，mcp 不得自建第二身体。"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))


def _read(rel):
    return open(os.path.join(ROOT, rel), encoding="utf-8").read()


def test_daemon_uses_cli_brain():
    s = _read("mud/daemon.sh")
    assert "aqi/cli_brain.py" in s, "daemon 必须调 cli_brain"
    assert "/mud/brain.py" not in s, "daemon 不能直跑 brain.py（会自建 MudCLI）"


def test_mcp_uses_cli_body():
    s = _read("mud/mcp_server.py")
    assert "CLIBody" in s, "mcp 必须走 CLI socket"
    assert "gbody.Body()" not in s and "Body()" not in s.replace("CLIBody()", ""), \
        "mcp 不能自建 Body"


def test_plugin_wander_uses_cli_brain():
    s = _read("plugins/astrbot_plugin_persona_live/main.py")
    assert "aqi/cli_brain.py" in s, "QQ 去转转也必须走 cli_brain"
    assert "/mud/brain.py" not in s, "QQ 走 brain.py 会开第二身体"


def test_daemon_shell_syntax():
    subprocess.check_call(["bash", "-n", os.path.join(ROOT, "mud", "daemon.sh")])


def test_daemon_writes_cycle_heartbeat():
    s = _read("mud/daemon.sh")
    assert "aqi_mud_cycle.heartbeat" in s


def test_daemon_wires_snapshot():
    s = _read("mud/daemon.sh")
    assert "snapshot.py" in s


def test_eval_uses_cli_brain():
    s = _read("mud/eval.py")
    assert "aqi/cli_brain.py" in s
    assert "/mud/brain.py" not in s


def test_legacy_brain_direct_run_guarded():
    s = _read("mud/brain.py")
    assert "AQI_ALLOW_LEGACY_BRAIN" in s
    # boot.sh / session.py 的第二套连接已删除（R#26，ADR-001）：MUD 连接只由
    # CLI 身体建立，daemon 也只能通过 cli_brain 驱动。
    assert not os.path.exists(os.path.join(ROOT, "mud", "boot.sh")), \
        "boot.sh 是旧 session 通路入口，不应再存在"
    d = _read("mud/daemon.sh")
    assert "aqi/cli_brain.py" in d and "session.py" not in d


def test_daemon_writes_start_marker():
    s = _read("mud/daemon.sh")
    assert "aqi_daemon_start" in s


if __name__ == "__main__":
    test_daemon_uses_cli_brain()
    test_mcp_uses_cli_body()
    test_daemon_shell_syntax()
    test_daemon_writes_cycle_heartbeat()
    test_daemon_wires_snapshot()
    test_eval_uses_cli_brain()
    test_legacy_brain_direct_run_guarded()
    test_daemon_writes_start_marker()
    print("cadence tests ok")
