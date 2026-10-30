"""路径配置：默认 /opt/qqbot，可用 AQI_ROOT / AQI_MUD / AQI_DATA 覆盖。"""
import os
import sys as _sys
import tempfile as _tempfile

# 测试进程（python3 .../tests/xxx.py）默认落到临时目录：宁可重复建，也不读本机运行态。
# 生产进程的 argv 不含 /tests/，行为不变；CI 显式 export 的优先。
if "/tests/" in (_sys.argv[0] or "").replace("\\", "/"):
    os.environ.setdefault("AQI_RUNTIME", _tempfile.mkdtemp(prefix="aqi-test-rt-"))
    os.environ.setdefault("AQI_DATA", _tempfile.mkdtemp(prefix="aqi-test-data-"))
    os.environ.setdefault("AQI_EMBED_DISABLED", "1")

ROOT = os.environ.get("AQI_ROOT", "/opt/qqbot")
MUD = os.environ.get("AQI_MUD", os.path.join(ROOT, "mud"))
DATA = os.environ.get("AQI_DATA", os.path.join(ROOT, "data"))


def rt(name):
    """运行态文件路径：AQI_RUNTIME 优先，未设置时退回 mud/。

    生产不设 AQI_RUNTIME → 仍是 mud/xxx.json；测试/CI 设了就全在临时目录，
    不会读到本机运行态（以前 explore/bus/self.md/notes 各写死 MUD，CI 与本地行为分叉）。
    """
    import os as _os
    return _os.path.join(_os.environ.get("AQI_RUNTIME") or MUD, name)
