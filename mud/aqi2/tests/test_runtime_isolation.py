"""P1-3：运行态路径必须可注入，测试不得写生产 mud/*.json。"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MUD = os.path.join(ROOT, "mud")


def _runtime_world_path(extra_env):
    code = (
        "import sys;sys.path.insert(0, %r);"
        "from aqi.core import runtime;print(runtime.path('world'))" % MUD
    )
    env = dict(os.environ)
    env.pop("AQI_RUNTIME", None)
    env["AQI_MUD"] = MUD
    env.update(extra_env)
    return subprocess.check_output([sys.executable, "-c", code], env=env, text=True).strip()


def test_runtime_honors_aqi_runtime():
    d = tempfile.mkdtemp(prefix="aqi-rt-")
    got = _runtime_world_path({"AQI_RUNTIME": d})
    assert got == os.path.join(d, "world.json"), got


def test_runtime_default_stays_mud():
    got = _runtime_world_path({})
    assert got == os.path.join(MUD, "world.json"), got


if __name__ == "__main__":
    test_runtime_honors_aqi_runtime()
    test_runtime_default_stays_mud()
    print("runtime isolation tests ok")
