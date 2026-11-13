"""改写结果校验：规则/系统文本不得被当成她的回复发出（16:48:01 现场）。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-og-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-og-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.mind import surface

RULES = "路、水源和任务别问群友，他们不在你的游戏里，自己去游戏里找或者问NPC吧"
ORIG = "好哦，我记着呢，回头跑完任务跟你说一声"


def test_rule_text_is_rejected():
    assert surface.rewrite_ok(ORIG, RULES) is False


def test_natural_rewrite_is_accepted():
    assert surface.rewrite_ok(ORIG, "记着呢，跑完回来跟你说") is True


def test_empty_is_rejected():
    assert surface.rewrite_ok(ORIG, "") is False


def test_too_long_is_rejected():
    assert surface.rewrite_ok("嗯", RULES * 3) is False


def test_still_asking_directions_is_rejected():
    assert surface.rewrite_ok(ORIG, "你们那边往哪走啊，游戏里怎么去镇上") is False


def test_only_worldguard_triggers_rewrite():
    p = os.path.join(os.path.dirname(__file__), "..", "..", "..", "plugins",
                     "astrbot_plugin_persona_live", "main.py")
    src = open(p, encoding="utf-8").read()
    assert "or _sf3.asking_group_for_directions" not in src, "surface 不该单独触发改写"
    assert '_bad = bool(_bc.get("violation"))' in src


def test_wait_catches_cancelled():
    # §143 的等待搬进 qq_delivery.reconcile；persona 必须调用它
    base = os.path.join(os.path.dirname(__file__), "..", "..")
    src = open(os.path.join(base, "aqi", "social", "qq_delivery.py"), encoding="utf-8").read()
    assert "except (asyncio.TimeoutError, asyncio.CancelledError):" in src
    persona = open(os.path.join(base, "..", "plugins", "astrbot_plugin_persona_live", "main.py"),
                   encoding="utf-8").read()
    assert "_qd.reconcile(" in persona


def test_plugin_validates_rewrite():
    p = os.path.join(os.path.dirname(__file__), "..", "..", "..", "plugins",
                     "astrbot_plugin_persona_live", "main.py")
    src = open(p, encoding="utf-8").read()
    assert "rewrite_ok(" in src
    assert "别问群友" not in src, "SYS 不该再含规则文本（会被模型复述）"


if __name__ == "__main__":
    test_only_worldguard_triggers_rewrite()
    test_wait_catches_cancelled()
    test_plugin_validates_rewrite()
    test_rule_text_is_rejected()
    test_natural_rewrite_is_accepted()
    test_empty_is_rejected()
    test_too_long_is_rejected()
    test_still_asking_directions_is_rejected()
    print("output guard tests ok")
