"""被 watchdog.sh 以脚本方式直跑的文件，顶层不得 import aqi.*。

历史：`scripts/watchdog.sh:10` 用 `python3 $ROOT/mud/aqi/core/watchdog.py` 直跑，
此时 `sys.path[0]` 是 `mud/aqi/core`，`aqi` 包不可见。dec5133 曾在顶层写
`from aqi.core import procs`，异常被 `except` 吞掉后 `_pids()` 恒返回 `[]`，
watchdog 从此永远以为「没有 CLI 进程」——静默失效，没人发现。

所以：这类文件要么用 `_mud_path()` 先补 path 再导入，要么全部延迟导入。
这条测试在 import 阶段就拦住，不靠运行期兜底。
"""
import ast
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))

# 这些文件被 shell 以 `python3 <路径>` 直接运行，sys.path[0] 是它自己的目录。
SCRIPT_ENTRYPOINTS = [
    "mud/aqi/core/watchdog.py",
]


def _toplevel_aqi_imports(path):
    tree = ast.parse(open(path, encoding="utf-8").read())
    bad = []
    for node in tree.body:                     # 只看模块顶层，函数内不算
        if isinstance(node, ast.ImportFrom):
            if (node.module or "").split(".")[0] == "aqi":
                bad.append((node.lineno, "from " + (node.module or "")))
            for alias in node.names:
                if alias.name.split(".")[0] == "aqi":
                    bad.append((node.lineno, "from ... import " + alias.name))
        elif isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.split(".")[0] == "aqi":
                    bad.append((node.lineno, "import " + alias.name))
    return bad


def test_script_entrypoints_have_no_toplevel_aqi_import():
    offenders = []
    for rel in SCRIPT_ENTRYPOINTS:
        full = os.path.join(ROOT, rel)
        if not os.path.exists(full):
            continue
        for lineno, what in _toplevel_aqi_imports(full):
            offenders.append(f"{rel}:{lineno} {what}")
    assert not offenders, (
        "脚本直跑的入口在顶层 import 了 aqi.*，脚本方式下必然失败并可能被 except 吞掉: "
        + "; ".join(offenders))


def test_script_entrypoint_declares_mud_path_helper():
    """有顶层限制，就必须真有一个补 path 的办法，否则 loader 修不了它。"""
    for rel in SCRIPT_ENTRYPOINTS:
        full = os.path.join(ROOT, rel)
        if not os.path.exists(full):
            continue
        src = open(full, encoding="utf-8").read()
        assert "_mud_path" in src or "sys.path.insert" in src, \
            f"{rel} 需要 _mud_path() 或 sys.path 补丁才能在脚本方式下导入 aqi"


if __name__ == "__main__":
    test_script_entrypoints_have_no_toplevel_aqi_import()
    test_script_entrypoint_declares_mud_path_helper()
    print("脚本入口导入守卫 ok")
