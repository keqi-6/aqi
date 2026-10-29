"""P1b：QQ Surface shadow 只记录、不发送，遵循显式 key/visibility。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-ss-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-ssd-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.social import qq_surface_shadow as sh


def rec(i, key, text, *, vis="public", kind="in", ts=1, **kw):
    return dict(id=i, ts=ts, kind=kind, who="u1", text=text,
                conversation_key=key, visibility=vis, **kw)


class ShadowEnv:
    def __init__(self, val="1", log=""):
        self.val, self.log = val, log
        self.old = {}
    def __enter__(self):
        self.old = {k: os.environ.get(k) for k in ("AQI_SURFACE_SHADOW", "AQI_SURFACE_LOG")}
        os.environ["AQI_SURFACE_SHADOW"] = self.val
        os.environ["AQI_SURFACE_LOG"] = self.log
        sh.reset()
        return self
    def __exit__(self, *a):
        for k, v in self.old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        sh.reset()


def test_disabled_does_not_observe():
    with ShadowEnv("0"):
        assert not sh.observe_record(rec("g1", "qq:group:g1", "群"))
        assert sh.snapshot("qq:group:g1") is None


def test_enabled_isolates_group_and_private():
    with ShadowEnv("1"):
        assert sh.observe_record(rec("g1", "qq:group:g1", "群"))
        assert sh.observe_record(rec("p1", "qq:private:p1", "私", vis="private"))
        assert [m.text for m in sh.snapshot("qq:group:g1")["messages"]] == ["群"]
        assert [m.text for m in sh.snapshot("qq:private:p1")["messages"]] == ["私"]


def test_untagged_is_rejected():
    with ShadowEnv("1"):
        assert not sh.observe_record({"id": "x", "ts": 1, "kind": "in",
                                      "text": "无标签", "visibility": "public"})
        assert not sh.observe_record(rec("y", "qq:group:g1", "错配", vis="private"))


def test_outbound_not_unread():
    with ShadowEnv("1"):
        sh.observe_record(rec("i1", "qq:group:g1", "在吗", ts=1))
        sh.observe_record(rec("o1", "qq:group:g1", "在", kind="out", ts=2))
        assert sh.snapshot("qq:group:g1")["unread"] == 1


def test_persona_calls_shadow_after_bus_push():
    p = os.path.join(os.path.dirname(__file__), "..", "..", "..",
                     "plugins", "astrbot_plugin_persona_live", "main.py")
    src = open(p, encoding="utf-8").read()
    assert "qq_surface_shadow" in src
    assert "_surface.observe_record" in src


if __name__ == "__main__":
    test_disabled_does_not_observe()
    test_enabled_isolates_group_and_private()
    test_untagged_is_rejected()
    test_outbound_not_unread()
    test_persona_calls_shadow_after_bus_push()
    print("qq surface shadow tests ok")
