"""群气氛不能由一条消息翻转成二值；按近期累计小分分档。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-qm-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-qm-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import runtime
from aqi.social import qq_mind

def test_one_laugh_does_not_flip_group_mood():
    runtime.save("qq_mind", {})
    qq_mind.ingest("g1", "甲", "今天天气不错")
    qq_mind.ingest("g1", "乙", "嗯")
    assert qq_mind.summary("g1").find("气氛：轻松") < 0
    qq_mind.ingest("g1", "丙", "哈哈哈")
    assert qq_mind.summary("g1").find("气氛：轻松") < 0, "一条笑不该把整个群判成轻松"

def test_enough_signals_do_shift_mood():
    runtime.save("qq_mind", {})
    for who, t in (("甲", "哈哈哈"), ("乙", "笑死"), ("丙", "太乐了")):
        qq_mind.ingest("g2", who, t)
    assert "气氛：轻松" in qq_mind.summary("g2")

def test_negative_shift():
    runtime.save("qq_mind", {})
    for who, t in (("甲", "好烦"), ("乙", "太难了"), ("丙", "唉")):
        qq_mind.ingest("g3", who, t)
    assert "气氛：低落" in qq_mind.summary("g3")

if __name__ == "__main__":
    test_one_laugh_does_not_flip_group_mood()
    test_enough_signals_do_shift_mood()
    test_negative_shift()
    print("qq mind mood tests ok")
