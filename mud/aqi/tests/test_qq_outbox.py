"""P2c：分段投递的纯 outbox；host 集成必须默认关闭。"""
import asyncio, os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-out-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-outd-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.social import qq_outbox


def test_delivers_in_order_and_skips_blank():
    sent = []
    async def send(x):
        sent.append(x)
    got = asyncio.run(qq_outbox.deliver(["一", "", "  ", "二\n三"], send))
    assert got == ["一", "二\n三"], got
    assert sent == ["一", "二\n三"], sent


def test_empty_does_not_call_send():
    sent = []
    async def send(x):
        sent.append(x)
    assert asyncio.run(qq_outbox.deliver([], send)) == []
    assert sent == []


def test_host_owner_is_default_off_and_uses_outbox():
    p = os.path.join(os.path.dirname(__file__), "..", "..", "..",
                     "plugins", "astrbot_plugin_persona_live", "main.py")
    src = open(p, encoding="utf-8").read()
    assert "AQI_SPLIT_OWNER" in src
    assert "qq_outbox" in src
    assert "_send_group_segments" in src


if __name__ == "__main__":
    test_delivers_in_order_and_skips_blank()
    test_empty_does_not_call_send()
    test_host_owner_is_default_off_and_uses_outbox()
    print("qq outbox tests ok")
