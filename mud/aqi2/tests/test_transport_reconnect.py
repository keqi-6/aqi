"""P4-A：断线必须显式 drop；下一次请求重连；写命令不重放。"""
import os, socket, struct, sys, threading
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi2.transport import MudCLI, BodyDisconnected


def _rst_server(srv, ready):
    c, _ = srv.accept()
    c.sendall(b"Hall - test\nexits north\n> ")
    c.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
    c.close()
    ready.set()


def test_broken_pipe_marks_transport_down_and_raises():
    srv = socket.socket(); srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", 0)); srv.listen(1); port = srv.getsockname()[1]
    ready = threading.Event()
    t = threading.Thread(target=_rst_server, args=(srv, ready), daemon=True); t.start()
    cli = MudCLI(host="127.0.0.1", port=port, login=False)
    old_log = os.environ.get("AQI_MUD_LOG")
    os.environ["AQI_MUD_LOG"] = "/tmp/aqi2_test_transport.log"
    try:
        cli.connect(timeout=2)
        ready.wait(2)
        try:
            cli.send("look", timeout=1)
            assert False, "expected BodyDisconnected"
        except BodyDisconnected as e:
            assert "connection" in str(e).lower() or "disconnected" in str(e).lower(), str(e)
        assert cli.connected is False
        assert cli.health()["state"] == "disconnected"
    finally:
        cli.close(); srv.close()
        if old_log is None:
            os.environ.pop("AQI_MUD_LOG", None)
        else:
            os.environ["AQI_MUD_LOG"] = old_log


def test_next_send_reconnects_after_disconnect():
    srv = socket.socket(); srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", 0)); srv.listen(2); port = srv.getsockname()[1]
    rst_done = threading.Event()

    hold = threading.Event()

    def run():
        # 第一次连接：RST，制造断线
        c, _ = srv.accept()
        c.sendall(b"Hall - test\nexits north\n> ")
        c.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
        c.close(); rst_done.set()
        # 第二次连接：正常回显；等客户端读完再关，避免把成功读成断线
        c2, _ = srv.accept()
        try:
            c2.recv(1024)
            c2.sendall(b"Temple - test\nexits south\n> ")
            hold.wait(2)
        finally:
            c2.close(); srv.close()

    t = threading.Thread(target=run, daemon=True); t.start()
    cli = MudCLI(host="127.0.0.1", port=port, login=False)
    old_log = os.environ.get("AQI_MUD_LOG")
    os.environ["AQI_MUD_LOG"] = "/tmp/aqi2_test_transport.log"
    try:
        cli.connect(timeout=2)
        rst_done.wait(2)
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
        if old_log is None:
            os.environ.pop("AQI_MUD_LOG", None)
        else:
            os.environ["AQI_MUD_LOG"] = old_log


if __name__ == "__main__":
    test_broken_pipe_marks_transport_down_and_raises()
    test_next_send_reconnects_after_disconnect()
    print("transport reconnect tests ok")
