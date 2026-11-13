"""登录判据用 live 同一套解析（aqi/body/parse），不再另写第二套。"""
import os, sys, tempfile, inspect
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-tr-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-tr-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.transport import mud as transport

RAW = "未明谷 - \n    这是个山谷。\n    这里明显的方向有 south、climb path。\n> "


def test_room_in_parses_room():
    assert transport.room_in(RAW) == "未明谷"


def test_room_in_does_not_use_second_parser():
    src = inspect.getsource(transport.room_in)
    assert "observe" not in src and "parsers" not in src, src


if __name__ == "__main__":
    test_room_in_parses_room()
    test_room_in_does_not_use_second_parser()
    print("transport room parse tests ok")
