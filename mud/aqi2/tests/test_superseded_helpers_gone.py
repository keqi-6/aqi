"""R#22：删掉 4 个已被取代的遗留——不是"没人用"，是"有更好的方案了"。

这四条和 R#21 那批不同：它们不是被顺手丢下的查询封装，每一条都有明确的
取代者。删之前必须说清"谁接替了它"，否则就是删掉能力。

1. record_gate（world/map.py）
   写"开门成功后一条 15 秒 TTL 的动态边，过期自动不可导航"。但
   edge_usable()（map.py:50-57）只查 blocked/stale，从不查 expires；
   route.py 也不读 dynamic。整套机制从未生效。
   取代者：sync_exits()（map.py:60）——用当前 look 的 exits 观察校正边，
   有则激活、无则 block，已在 action_runner.py:156 调用。test_gate_route.py
   的 docstring 写得很清楚：「动态出口由 exits 观察驱动，不写死 15 秒/命令」。
   那条测试用的是 sync_exits，不是 record_gate，所以删除它不动契约。

2. unexplored / novel_direction（mind/explore.py）
   曾是 utility.py 的探索打分输入（2faa44d:83-84 用例）。utility.py 在
   d8ad4b4 被删（程序打分层被否决，9073103 后候选只枚举原始可得、语义交
   心智），explore 里的 load_map/visits/visit 仍有消费者（mapview.py），
   只有这两个读完再也无人问。

3. value_weight（mind/narrative.py）
   曾是 utility.py:250 的调用。它给 cons 加 0.05 的偏置，而 cons/效用打分
   整套已不存在。narrative 的 brief() 仍活着，删的只是打分偏置那一半。
"""
import os
import sys
import tempfile

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-r22-runtime-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-r22-data-"))
HERE = os.path.dirname(__file__)
MUD = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, MUD)


def _src(rel):
    with open(os.path.join(MUD, rel), encoding="utf-8") as f:
        return f.read()


def test_record_gate_is_gone():
    assert "def record_gate" not in _src("aqi/world/map.py")


def test_explore_helpers_are_gone():
    src = _src("aqi/mind/explore.py")
    assert "def unexplored" not in src
    assert "def novel_direction" not in src


def test_value_weight_is_gone():
    assert "def value_weight" not in _src("aqi/mind/narrative.py")


def test_sync_exits_is_the_live_replacement():
    """取代 record_gate 的方案必须在，且在真实调用链上。"""
    src = _src("aqi/world/map.py")
    assert "def sync_exits" in src
    runner = _src("aqi/game/action_runner.py")
    assert "sync_exits" in runner, "action_runner 应仍在调用 sync_exits"


def test_gate_route_contract_still_passes():
    """test_gate_route.py 守的是 sync_exits 的行为，删除后必须仍成立。"""
    from aqi.world import map as wmap
    from aqi.mind import route
    m = {"rooms": {"长廊": {"exits": ["north"]}},
         "edges": {"长廊|south": "山庄大门"}, "blocked": {}, "edge_meta": {}}
    old = wmap.load
    wmap.load = lambda: m
    try:
        wmap.sync_exits(m, "长廊", ["north"])
        assert route.path("长廊", "山庄大门") == []
        wmap.sync_exits(m, "长廊", ["north", "south"])
        assert route.path("长廊", "山庄大门") == ["south"]
    finally:
        wmap.load = old


def test_explore_still_serves_mapview():
    """explore 模块本身活着：mapview 用它的 MAP/load_map/visits。"""
    from aqi.mind import explore
    assert callable(explore.load_map)
    assert callable(explore.visits)


def test_narrative_brief_still_works():
    """删的只是打分偏置，叙事摘要这条仍要给 QQ 侧用。"""
    from aqi.mind import narrative
    assert callable(narrative.brief)


if __name__ == "__main__":
    test_record_gate_is_gone()
    test_explore_helpers_are_gone()
    test_value_weight_is_gone()
    test_sync_exits_is_the_live_replacement()
    test_gate_route_contract_still_passes()
    test_explore_still_serves_mapview()
    test_narrative_brief_still_works()
    print("R#22 tests ok")
