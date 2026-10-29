"""P3b：精确沉默标记解析；只认完整 [SKIP]，不做子串判断。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-dec-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-decd-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.social import qq_decide


def test_exact_markers_skip():
    for t in ("[SKIP]", "SKIP", "【SKIP】", "  [skip]  "):
        assert qq_decide.should_skip(t), t


def test_content_is_not_skip():
    for t in ("", "在", "我不想[SKIP]", "看得到", "[SKIP] 但我想说"):
        assert not qq_decide.should_skip(t), t


def test_prompt_mentions_skip_and_persona_uses_it():
    from aqi.social import qq_prompt
    block = qq_prompt.screen_block(None, "在吗", "群聊")
    assert "[SKIP]" in block
    p = os.path.join(os.path.dirname(__file__), "..", "..", "..",
                     "plugins", "astrbot_plugin_persona_live", "main.py")
    src = open(p, encoding="utf-8").read()
    assert "qq_decide" in src and "should_skip" in src


if __name__ == "__main__":
    test_exact_markers_skip()
    test_content_is_not_skip()
    test_prompt_mentions_skip_and_persona_uses_it()
    print("qq decide tests ok")
