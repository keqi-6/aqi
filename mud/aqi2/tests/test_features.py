"""FEAT-INV：只读功能清单，检测静默关闭/部署漂移。"""
import json, os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import features


def _fixture(prob=True, host_same=True, persona=True):
    d = tempfile.mkdtemp(prefix="aqi-feat-")
    lin = {"basic": {"probability_wakeup": prob, "enable_private_chat": False}}
    cmd = {"plugin_set": ["*"]}
    lp = os.path.join(d, "linxi.json"); json.dump(lin, open(lp, "w"))
    cp = os.path.join(d, "cmd.json"); json.dump(cmd, open(cp, "w"))
    plug = os.path.join(d, "plugins", "astrbot_plugin_persona_live")
    os.makedirs(plug)
    if persona:
        open(os.path.join(plug, "main.py"), "w").write("x")
    repo = os.path.join(d, "repo.py"); host = os.path.join(d, "host.py")
    open(repo, "w").write("x")
    open(host, "w").write("x" if host_same else "y")
    return lp, cp, os.path.join(d, "plugins"), repo, host


def test_inventory_reports_flags():
    lp, cp, pd, repo, host = _fixture()
    inv = features.inventory(lp, cp, pd, repo, host)
    assert inv["probability_wakeup"] is True
    assert inv["private_chat"] is False
    assert inv["persona_live"] is True
    assert inv["host_sync"] is True
    assert inv["angelheart"] is False and inv["livingmemory"] is False


def test_check_flags_probability_off_and_drift():
    lp, cp, pd, repo, host = _fixture(prob=False, host_same=False)
    issues = features.check(lp, cp, pd, repo, host)
    assert any("probability" in x for x in issues), issues
    assert any("host" in x for x in issues), issues


def test_check_clean():
    lp, cp, pd, repo, host = _fixture()
    assert features.check(lp, cp, pd, repo, host) == []


if __name__ == "__main__":
    test_inventory_reports_flags()
    test_check_flags_probability_off_and_drift()
    test_check_clean()
    print("feature inventory tests ok")
