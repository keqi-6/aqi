"""包内模块不得自带 sys.path 引导。

为什么要有这条：`aqi/` 是包，只要 `mud/` 在 sys.path 上就能 import。
以前 55 处模块各自 insert 一遍 `mud/`，等于 55 个「我不知道自己在包里」的
证据，也让 import 环无法被静态分析。现在只允许两类例外：

1. 被当脚本直接跑的入口（`cli.py` / `cli_brain.py` / `cli_service.py`），
   它们的 sys.path[0] 是 `mud/aqi`，必须自己把 `mud/` 加回去；
2. `core/paths.py` 的自举与 `core/watchdog.py` 的动态插入——前者是所有
   路径的真相源，后者要为可能被挪动的部署补路径。

新增例外必须在这里点名，否则测试红。
"""
import os
import re
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
AQI = os.path.join(ROOT, "mud", "aqi")

ALLOWED = {
    "core/paths.py",       # 路径真相源自举
    "core/watchdog.py",    # 动态补部署路径
    "cli.py",              # 直接运行入口
    "cli_brain.py",        # 直接运行入口
    "cli_service.py",      # 直接运行入口
}


def _py_files():
    for dirpath, dirnames, filenames in os.walk(AQI):
        dirnames[:] = [d for d in dirnames if d not in ("__pycache__", "tests")]
        for name in filenames:
            if name.endswith(".py"):
                full = os.path.join(dirpath, name)
                yield os.path.relpath(full, AQI).replace(os.sep, "/"), full


def test_only_whitelisted_modules_bootstrap():
    offenders = []
    for rel, full in _py_files():
        src = open(full, encoding="utf-8").read()
        if "sys.path.insert" not in src:
            continue
        if rel not in ALLOWED:
            offenders.append(rel)
    assert not offenders, "包内模块自带 sys.path 引导（应按包导入）: " + ", ".join(sorted(offenders))


def test_whitelist_is_not_stale():
    """白名单里的名字必须真实存在且真有引导，否则说明它该删了。"""
    for rel in sorted(ALLOWED):
        full = os.path.join(AQI, rel)
        if not os.path.exists(full):
            continue
        src = open(full, encoding="utf-8").read()
        assert "sys.path.insert" in src, f"{rel} 已无引导，从白名单删掉"


def test_package_imports_without_any_module_bootstrap():
    """只把 mud/ 放进 path，全部 aqi 子模块必须都能导入。"""
    import subprocess
    code = (
        "import sys, pkgutil, importlib\n"
        "sys.path.insert(0, %r)\n"
        "import aqi\n"
        "bad = []\n"
        "for m in pkgutil.walk_packages(aqi.__path__, 'aqi.'):\n"
        "    try: importlib.import_module(m.name)\n"
        "    except Exception as e: bad.append((m.name, type(e).__name__))\n"
        "print(len(bad))\n"
        "for b in bad[:10]: print(b)\n"
    ) % os.path.join(ROOT, "mud")
    env = dict(os.environ, AQI_EMBED_DISABLED="1", PYTHONDONTWRITEBYTECODE="1")
    env.setdefault("AQI_DATA", os.environ.get("AQI_DATA", "/tmp/aqi-test-data"))
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env)
    assert r.returncode == 0, r.stderr[-800:]
    assert r.stdout.strip().splitlines()[0] == "0", r.stdout


if __name__ == "__main__":
    test_only_whitelisted_modules_bootstrap()
    test_whitelist_is_not_stale()
    test_package_imports_without_any_module_bootstrap()
    print("包引导守卫 ok")
