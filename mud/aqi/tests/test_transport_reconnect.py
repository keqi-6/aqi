"""P4-A：断线必须显式 drop；下一次请求重连；写命令不重放。

测试隔离：transport.LOG 在 import 时固化，必须在 import 前把 AQI_MUD_LOG
指向临时文件，避免把假服务器回显写进生产 /tmp/mud_session.log。
"""
import os, socket, struct, sys, tempfile, threading

_TMP = tempfile.mkdtemp(prefix="aqi-transport-")
os.environ["AQI_MUD_LOG"] = os.path.join(_TMP, "session.log")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.transport.mud import MudCLI, BodyDisconnected


def _listen(n=1):
    srv = socket.socket()
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", 0))
    srv.listen(n)
    return srv, srv.getsockname()[1]


def _rst(c):
    """确定性地用 RST 断开（FIN 会让 send 看起来成功）。"""
    c.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
    c.close()


def test_broken_pipe_marks_transport_down_and_raises():
    srv, port = _listen(1)
    accepted = threading.Event()
    do_rst = threading.Event()

    def serve():
        c, _ = srv.accept()
        accepted.set()
        do_rst.wait(5)
        _rst(c)

    t = threading.Thread(target=serve, daemon=True); t.start()
    cli = MudCLI(host="127.0.0.1", port=port, login=False)
    try:
        cli.connect(timeout=2)
        assert accepted.wait(3)
        do_rst.set()
        try:
            cli.send("look", timeout=1)
            assert False, "expected BodyDisconnected"
        except BodyDisconnected as e:
            assert "connection" in str(e).lower() or "disconnected" in str(e).lower(), str(e)
        assert cli.connected is False
        assert cli.health()["state"] == "disconnected"
    finally:
        cli.close(); srv.close()


def test_next_send_reconnects_after_disconnect():
    srv, port = _listen(2)
    first = threading.Event()
    do_rst = threading.Event()
    hold = threading.Event()

    def serve():
        c, _ = srv.accept()
        first.set()
        do_rst.wait(5)
        _rst(c)
        c2, _ = srv.accept()
        try:
            c2.recv(1024)
            c2.sendall(b"Temple - test\nexits south\n> ")
            hold.wait(2)
        finally:
            c2.close(); srv.close()

    t = threading.Thread(target=serve, daemon=True); t.start()
    cli = MudCLI(host="127.0.0.1", port=port, login=False)
    try:
        cli.connect(timeout=2)
        assert first.wait(3)
        do_rst.set()
        try:
            cli.send("look", timeout=1)
            assert False, "expected first send to fail"
        except BodyDisconnected:
            pass
        assert cli.connected is False
        raw = cli.send("look", timeout=3)
        hold.set()
        assert "Temple" in raw, raw
        assert cli.connected is True
    finally:
        cli.close(); srv.close()


if __name__ == "__main__":
    test_broken_pipe_marks_transport_down_and_raises()
    test_next_send_reconnects_after_disconnect()
    print("transport reconnect tests ok")
