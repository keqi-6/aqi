"""运行态路径：测试/CI 不得读写本机 mud/*.json（R5 收口）。

来源：用户 12:5x「把相关的一起修了吧」——CI 修好三条后，仍有 13 个测试在读
本机 map.json / bus.jsonl / self.md / notes.jsonl（干净 checkout 里空着也能过，
本地却读真数据 → 环境相关、假绿）。
做法：`paths.rt(name)` 统一运行态路径（AQI_RUNTIME 优先，未设退回 mud/）；
测试进程（argv 含 /tests/）默认落临时目录；模块里不再硬编码 MUD + "/xxx.json"。
参考：pytest 的 tmp_path / Django 的 test DB —— 测试绝不读生产状态。
"""
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)

RUNTIME_FILES = ("map.json", "bus.jsonl", "self.md", "notes.jsonl", "policy.json",
                 "affect.json", "skills.json", "world.json", "containers.json",
                 "people.json", "inner.json", "group_style.json")


def test_rt_honours_runtime_env():
    from aqi.core import paths
    old = os.environ.get("AQI_RUNTIME")
    d = tempfile.mkdtemp(prefix="aqi-rt-")
    os.environ["AQI_RUNTIME"] = d
    try:
        assert paths.rt("map.json") == os.path.join(d, "map.json")
    finally:
        if old is None:
            os.environ.pop("AQI_RUNTIME", None)
        else:
            os.environ["AQI_RUNTIME"] = old


def test_no_module_hardcodes_runtime_mud_paths():
    bad = []
    for dirpath, dirnames, files in os.walk(os.path.join(ROOT, "aqi")):
        dirnames[:] = [d for d in dirnames if d not in ("tests", "__pycache__")]
        for fn in files:
            if not fn.endswith(".py"):
                continue
            p = os.path.join(dirpath, fn)
            src = open(p, encoding="utf-8").read()
            for name in RUNTIME_FILES:
                if re.search(r'MUD\s*\+\s*["\']/%s["\']' % re.escape(name), src):
                    bad.append(f"{p}: MUD + '/{name}'")
                if re.search(r'os\.environ\.get\("AQI_MUD"[^)]*\)\s*,\s*["\']%s["\']' % re.escape(name), src):
                    bad.append(f"{p}: AQI_MUD + '/{name}'")
    assert bad == [], "\n".join(bad)


def test_test_process_gets_temp_runtime():
    """argv 指向 tests/ 时，paths 自己把运行态指到临时目录。"""
    d = tempfile.mkdtemp(prefix="aqi-probe-")
    probe = os.path.join(d, "tests", "probe.py")
    os.makedirs(os.path.dirname(probe))
    with open(probe, "w", encoding="utf-8") as f:
        f.write("import sys\n"
                "sys.path.insert(0, %r)\n"
                "from aqi.core import paths\n"
                "print(paths.DATA)\n"
                "print(paths.rt('map.json'))\n" % ROOT)
    env = dict(os.environ)
    for k in ("AQI_DATA", "AQI_RUNTIME"):
        env.pop(k, None)
    out = subprocess.run([sys.executable, probe], capture_output=True, text=True,
                         env=env, timeout=60).stdout.splitlines()
    assert out and out[0].startswith(tempfile.gettempdir()), out
    assert "aqi-test-" in out[0], out


if __name__ == "__main__":
    test_rt_honours_runtime_env()
    test_no_module_hardcodes_runtime_mud_paths()
    test_test_process_gets_temp_runtime()
    print("runtime path tests ok")
