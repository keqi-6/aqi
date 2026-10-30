"""OPS-1：watchdog 以脚本方式运行时也必须找到真实 CLI pid。

历史根因：dec5133 把 _pids 改成 `from aqi.core import procs`，但 watchdog.sh
用它时 sys.path[0] 是 mud/aqi/core，`aqi` 不可导入，异常被吞成 []。
"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import watchdog, procs


def test_pids_under_script_sys_path():
    script = (
        "import sys, os, json\n"
        "sys.path[0] = os.path.dirname(r'%s')\n"
        "import importlib.util\n"
        "spec = importlib.util.spec_from_file_location('wd', r'%s')\n"
        "m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)\n"
        "print(json.dumps(m._pids()))\n"
    ) % (watchdog.__file__, watchdog.__file__)
    out = subprocess.check_output([sys.executable, "-c", script],
                                  text=True, timeout=30, cwd="/tmp")
    assert json.loads(out) == procs.cli_pids(), (out, procs.cli_pids())


if __name__ == "__main__":
    test_pids_under_script_sys_path()
    print("watchdog script path tests ok")
