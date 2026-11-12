"""R#25：未使用 import 的两处系统性盲区。

第一版清理时我按工具报告删了 108 条 import，core 从 174/174 掉到 172/174：
`worldmap.record_move` 这类**兼容层对外 API** 被当成死 import 删掉了，而真实
调用方在别的文件里（learning.py:240、plugins/worldmap_memory/main.py:17）。

根因是判定只看"本文件内有没有用这个 Name"，而调用写成了 `模块.名字` 形式。
这与 R#18 的教训是同一族：静态判定的盲区必须显式补，不能靠肉眼扫报告。

两处修法都写在这里钉住：
1. __future__ 导入不是"未使用的 import"（它的语义是改编译行为）。
2. re-export 兼容层的名字要按"该模块被别处 import 时用到的属性名"算活。
"""
import ast
import os
import sys
import tempfile

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-r25b-runtime-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-r25b-data-"))
HERE = os.path.dirname(__file__)
MUD = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, MUD)

import deadcode  # noqa: E402


def test_future_import_skipped():
    src = "\n".join([
        "from __future__ import annotations",
        "import json",
        "def f() -> None:",
        "    return None",
    ])
    got = [n for n, _ in deadcode.imports(ast.parse(src))]
    assert "annotations" not in got
    assert "json" in got


def test_worldmap_reexports_survive():
    """兼容层对外 API 必须还在——它们的调用方在别的文件里，写成 worldmap.X。"""
    from aqi.mind import worldmap
    for n in ("record_move", "record_shop", "summary", "get_shop", "load", "save", "known"):
        assert hasattr(worldmap, n), f"worldmap.{n} 是对外 API，不能删"


def test_worldmap_reexport_actually_works():
    """不只是属性存在，行为要对：record_move 能写进传进来的 map。"""
    from aqi.mind import worldmap
    m = {"rooms": {}, "edges": {}, "edge_meta": {}, "blocked": {}}
    worldmap.record_move(m, "甲", "east", "乙", True)
    assert any(k.startswith("甲|") for k in m["edges"]), m


def test_get_shop_kept_for_string_references():
    """get_shop 只被字符串引用（patch / 钩子映射表），工具看不见但必须保留。"""
    from aqi.mind import worldmap
    assert hasattr(worldmap, "get_shop")


def test_probe_still_detects_genuinely_unused():
    """放宽不等于不报：本文件里真没用的标准库 import 仍要报出来。

    imports() 只负责列出导入名；"未使用"的判定在 main() 里（对照 idents）。
    这里按同样的判据验，避免把两件事混成一个断言。
    """
    tree = ast.parse("import sys\nimport os\nprint(os.sep)\n")
    names = deadcode.idents(tree)
    unused = [n for n, _ in deadcode.imports(tree) if n not in names]
    assert unused == ["sys"], unused


if __name__ == "__main__":
    test_future_import_skipped()
    test_worldmap_reexports_survive()
    test_worldmap_reexport_actually_works()
    test_get_shop_kept_for_string_references()
    test_probe_still_detects_genuinely_unused()
    print("R#25 blind-spot tests ok")
