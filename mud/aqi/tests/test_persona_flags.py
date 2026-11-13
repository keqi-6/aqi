"""部署开关：canary flag 必须有持久配置，重启不能静默丢。

来源：2026-10-30 11:22 我重启 AstrBot 只传了 TZ，7 个 AQI_* flag 全丢（旧进程
/proc/23783/environ 有、新进程 0 个），11:29–11:33 的真实对话走了降级路径；
仓库里只有读取方、没有定义处，任何重启都会再丢。
参考：12-factor（config 外置）、AstrBot@4.29.3（插件只读 os.environ）。
"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import deploy

P = os.path.join(os.path.dirname(__file__), "..", "..", "..")


def _write(obj):
    p = os.path.join(tempfile.mkdtemp(prefix="aqi-flags-"), "flags.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f)
    return p


def test_fills_missing_env():
    p = _write({"AQI_SELFVIEW": "1", "AQI_P3_SCREEN_GROUPS": "987654321"})
    env = {}
    applied = deploy.apply_env(p, env)
    assert env == {"AQI_SELFVIEW": "1", "AQI_P3_SCREEN_GROUPS": "987654321"}, env
    assert applied == env


def test_explicit_env_wins():
    p = _write({"AQI_SELFVIEW": "1"})
    env = {"AQI_SELFVIEW": "0"}
    deploy.apply_env(p, env)
    assert env["AQI_SELFVIEW"] == "0", "显式环境变量优先，不能被配置覆盖"


def test_missing_or_bad_file_is_noop():
    assert deploy.apply_env("/nonexistent/flags.json", {}) == {}
    bad = os.path.join(tempfile.mkdtemp(), "bad.json")
    open(bad, "w").write("{not json")
    env = {}
    assert deploy.apply_env(bad, env) == {} and env == {}


def test_repo_config_covers_the_flags_read_by_code():
    """配置里的 key 必须是代码真的读的；代码读的开关也必须在配置里。"""
    cfg = json.load(open(os.path.join(P, "configs", "persona_flags.json"), encoding="utf-8"))
    need = {"AQI_SELFVIEW", "AQI_SELFVIEW_GROUPS", "AQI_P3_SCREEN",
            "AQI_P3_SCREEN_GROUPS", "AQI_SURFACE_SHADOW", "AQI_SURFACE_LOG",
            "AQI_SPLIT_OWNER"}
    assert need <= set(cfg), (need - set(cfg))
    plug = open(os.path.join(P, "plugins/astrbot_plugin_persona_live/main.py"),
                encoding="utf-8").read()
    assert "deploy.apply_env" in plug, "插件导入时必须调用 deploy.apply_env"
    files = ["plugins/astrbot_plugin_persona_live/main.py",
             "mud/aqi/social/qq_surface_shadow.py"]
    blob = "".join(open(os.path.join(P, m), encoding="utf-8").read() for m in files)
    for k in [x for x in cfg if x.startswith("AQI_")]:
        assert k in blob, f"没有任何模块读 {k}"


if __name__ == "__main__":
    test_fills_missing_env()
    test_explicit_env_wins()
    test_missing_or_bad_file_is_noop()
    test_repo_config_covers_the_flags_read_by_code()
    print("persona flag tests ok")
