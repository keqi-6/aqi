"""R#24：删掉 merge_localmap——和 learn_localmap 同构的重复公开别名。

两个函数体逐行对比只差三处：名字、docstring、source 默认值。而
learn_localmap 是活的那一个（context_learning.py:60 在生产链上），
merge_localmap 零调用者、零测试引用（R#23 分栏后落在"真死"那一栏）。

它多出来的 load_fn/save_fn 注入参数也没人用：真正用注入参数的是
worldmap.py:180 直连的私有 _merge_localmap，不走这个公开包装器。所以删掉
不会动到世界模型合并的能力。
"""
import os
import sys
import tempfile

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-r24-runtime-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-r24-data-"))
HERE = os.path.dirname(__file__)
MUD = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, MUD)


def _src(rel):
    with open(os.path.join(MUD, rel), encoding="utf-8") as f:
        return f.read()


def test_merge_localmap_is_gone():
    assert "def merge_localmap" not in _src("aqi/world/map.py")


def test_learn_localmap_survives():
    """活着的那一个必须在，且仍在生产链上。"""
    from aqi.world import map as wmap
    assert callable(wmap.learn_localmap)
    assert "learn_localmap" in _src("aqi/game/context_learning.py")


def test_private_merge_keeps_injection_params():
    """worldmap.py:180 靠 _merge_localmap 的 load_fn/save_fn 注入测试替身。"""
    from aqi.world import map as wmap
    import inspect
    sig = inspect.signature(wmap._merge_localmap)
    assert "load_fn" in sig.parameters and "save_fn" in sig.parameters
    assert "load_fn=load, save_fn=save" in _src("aqi/mind/worldmap.py")


def test_geometry_merge_still_works():
    """纯几何兜底这条能力不能被删坏。"""
    from aqi.world import map as wmap
    mem = {"rooms": {}, "edges": {}, "edge_meta": {}, "blocked": {}}
    r = wmap._merge_localmap({"rooms": {"甲": {"source": "localmaps"}},
                              "edges": {}}, source="geometry",
                             load_fn=lambda: mem, save_fn=lambda m: None)
    assert r["rooms"] == 1
    assert "甲" in mem["rooms"]


if __name__ == "__main__":
    test_merge_localmap_is_gone()
    test_learn_localmap_survives()
    test_private_merge_keeps_injection_params()
    test_geometry_merge_still_works()
    print("R#24 tests ok")
