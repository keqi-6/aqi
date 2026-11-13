"""R#25：`from __future__ import annotations` 不是"未使用的 import"。

工具把每个 import 名字都当成"本该在本文件被用到"，于是 __future__ 导入
永远出现在未使用清单里——但这类导入的语义就是"改变本文件的编译行为"，
它按定义就不会被当名字引用。报它是错的，不是宽严问题。

同时钉住两件事，防止清理时把活的东西删坏：
- 带副作用的模块级导入不能因为"名字没用到"就删（例如为了注册插件/建目录
  而 import 的模块）；
- 标准库 sys/os 这类确实没用到的，删掉后模块必须仍能导入、行为不变。
"""
import os
import sys
import tempfile

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-r25-runtime-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-r25-data-"))
HERE = os.path.dirname(__file__)
MUD = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, MUD)

import deadcode  # noqa: E402


def test_future_import_is_not_reported():
    """__future__ 导入按定义就不会被当名字用，不该报。"""
    src = "\n".join([
        "from __future__ import annotations",
        "import json",
        "def f(x: dict) -> None:",
        "    return None",
    ])
    got = [n for n, _ in deadcode.imports(__import__("ast").parse(src))]
    assert "annotations" not in got, got
    assert "json" in got, "普通未使用 import 仍要报出来"


def test_real_repo_has_no_future_noise():
    """真实仓库里不该再有 annotations 这一条。"""
    names = []
    for f in deadcode.files():
        try:
            tree = deadcode.parse_all([f])[f]
        except Exception:
            continue
        idn = deadcode.idents(tree)
        for name, line in deadcode.imports(tree):
            if name not in idn:
                names.append((os.path.basename(f), name))
    assert not any(n == "annotations" for _, n in names), \
        [x for x in names if x[1] == "annotations"]


def test_cleaned_modules_still_import():
    """删掉无用 import 的模块必须仍能导入。"""
    for m in ("aqi.mind.affordance", "aqi.mind.habits", "aqi.mind.explore",
              "aqi.mind.navigation", "aqi.mind.automations", "aqi.memory.index",
              "aqi.memory.lessons", "aqi.mind.mapview"):
        __import__(m)


def test_affordance_roundtrip_after_cleanup():
    """affordance 删掉未用的 sys 后，extract/learn/for_room 行为不变。"""
    from aqi.mind import affordance as A
    from aqi.core import runtime
    _l, _s = runtime.load, runtime.save
    mem = {}
    runtime.load = lambda k, d=None: mem.get(k, d)
    runtime.save = lambda k, v: mem.__setitem__(k, v)
    try:
        assert A.extract("一扇红漆大门……(knock gate)") == ["knock gate"]
        A.learn("山庄大门", "(knock gate)")
        assert "knock gate" in A.for_room("山庄大门")
    finally:
        runtime.load, runtime.save = _l, _s


if __name__ == "__main__":
    test_future_import_is_not_reported()
    test_real_repo_has_no_future_noise()
    test_cleaned_modules_still_import()
    test_affordance_roundtrip_after_cleanup()
    print("R#25 tests ok")
