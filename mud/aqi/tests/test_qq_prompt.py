"""P3a：屏幕感知 prompt 纯函数。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-pr-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-prd-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.social import qq_prompt, qq_surface


def msg(i, text, kind="in", who="柯祁", from_me=False):
    return qq_surface.SurfaceMessage(id=i, ts=float(i), kind=kind, who=who,
                                     text=text, conversation_key="qq:group:g1",
                                     visibility="public", from_me=from_me)


def test_block_has_channel_screen_and_now():
    s = qq_surface.QqSurface()
    s.observe({"id": "1", "ts": 1, "kind": "in", "who": "柯祁", "text": "还活着吗",
               "conversation_key": "qq:group:g1", "visibility": "public"})
    block = qq_prompt.screen_block(s.snapshot("qq:group:g1"), "还活着吗")
    # 标题现在带来源（群名/私聊对象），不再是不带信息的「【群聊】」。
    assert block.splitlines()[0] == "【群聊：群 g1】"
    assert "【这一屏】" in block
    assert "【现在这条】还活着吗" in block
    assert "柯祁: 还活着吗" in block


def test_from_me_is_labelled_me():
    s = qq_surface.QqSurface()
    s.observe({"id": "1", "ts": 1, "kind": "out", "who": "", "text": "在",
               "conversation_key": "qq:group:g1", "visibility": "public"})
    block = qq_prompt.screen_block(s.snapshot("qq:group:g1"), "在")
    assert "我: 在" in block


def test_none_snapshot_still_has_now():
    block = qq_prompt.screen_block(None, "所以你看得到吗")
    assert "【现在这条】所以你看得到吗" in block
    assert "【这一屏】" in block


def test_persona_has_p3_flag_and_screen_hook():
    p = os.path.join(os.path.dirname(__file__), "..", "..", "..",
                     "plugins", "astrbot_plugin_persona_live", "main.py")
    src = open(p, encoding="utf-8").read()
    assert "AQI_P3_SCREEN" in src
    assert "qq_prompt" in src
    assert "screen_block" in src


if __name__ == "__main__":
    test_block_has_channel_screen_and_now()
    test_from_me_is_labelled_me()
    test_none_snapshot_still_has_now()
    test_persona_has_p3_flag_and_screen_hook()
    print("qq prompt tests ok")
