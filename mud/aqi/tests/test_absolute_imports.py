"""aqi 包内一律用绝对导入 `from aqi.x import y`。

历史：`a16f6ee` 把 `mud/aqi2/` 整体搬进 `mud/aqi/` 时只移动了文件，没统一导入风格，
于是 aqi2 的 4 处相对导入（`observe/__init__.py`、`observe/model.py`、
`transport/__init__.py`、`social/qq_surface_shadow.py`）原样留了下来。全库 115 个
文件用绝对导入，只有这 4 行是相对的——是合并残留，不是本项目的原生写法。

为什么要求统一（而不是"两种都能跑就行"）：
- 一种写法只有一种读法。排查依赖方向、查"谁 import 谁"时不用两套脑内规则，
  也不用记住"这个包是老 aqi 还是从 aqi2 搬来的"。

注意：这不是"绝对导入能直跑、相对导入不能"。实测两种写法在
`python3 mud/aqi/xxx.py` 下都会 `ModuleNotFoundError: No module named 'aqi'`——
那是 sys.path 的事，跟导入风格无关（需要直跑的脚本自己插 sys.path，见
core/watchdog.py 的 _mud_path）。统一风格的理由是可读性，不是可执行性。

`from __future__ import annotations` 不是包内导入，不受影响。
"""
import ast
import os

HERE = os.path.dirname(os.path.abspath(__file__))
MUD = os.path.normpath(os.path.join(HERE, "..", ".."))


def _relative_imports():
    bad = []
    for base, dirs, files in os.walk(os.path.join(MUD, "aqi")):
        dirs[:] = [d for d in dirs if d not in ("__pycache__", "tests")]
        for f in files:
            if not f.endswith(".py"):
                continue
            path = os.path.join(base, f)
            try:
                tree = ast.parse(open(path, encoding="utf-8").read())
            except Exception:
                continue
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom) and node.level and node.level > 0:
                    bad.append(f"{path}:{node.lineno} from {'.' * node.level}{node.module or ''} import ...")
    return bad


def test_no_relative_imports_in_aqi():
    bad = _relative_imports()
    assert not bad, "aqi 包内出现了相对导入（合并残留的老风格）：\n  " + "\n  ".join(bad)


if __name__ == "__main__":
    test_no_relative_imports_in_aqi()
    print("aqi 导入风格统一 ok")
