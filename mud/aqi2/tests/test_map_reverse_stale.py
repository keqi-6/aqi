"""M20d：反向真实走过的 stale 边必须升级，否则 upper map 永久断开。

真实现场（2026-10-30 16:35）：
- `长廊|south -> 山庄大门` 是 observed，`山庄大门|north -> 长廊` 是 unknown/stale；
- `route.steps("未明谷","尚武堂")` 为空，从谷里 8/26 房间可达；
- record_move 只补“不存在”的反向边，已有 stale 直接跳过。

参考：Voyager update_chest_memory（已有 key 用新观测更新）、
generative_agents spatial_memory（观察长出的树随新观察更新）。
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.world import map as W


def _map():
    return {
        "rooms": {},
        "edges": {"长廊|south": "山庄大门", "山庄大门|north": "长廊"},
        "edge_meta": {
            "长廊|south": {"source": "observed", "conf": 1.0},
            "山庄大门|north": {"source": "unknown", "conf": 0.3, "stale": True},
        },
        "blocked": {},
    }


def test_reverse_walk_upgrades_stale_edge():
    m = _map()
    W.record_move(m, "长廊", "south", "山庄大门", True)
    meta = m["edge_meta"]["山庄大门|north"]
    assert meta.get("stale") is not True, meta
    assert meta.get("source") == "reverse", meta
    assert float(meta.get("conf") or 0) >= 0.8, meta
    assert W.edge_usable(m, "山庄大门|north") is True


def test_reverse_walk_unblocks_blocked_edge():
    m = _map()
    m["blocked"]["山庄大门|north"] = "10-30 14:15"
    W.record_move(m, "长廊", "south", "山庄大门", True)
    assert "山庄大门|north" not in m["blocked"], m["blocked"]
    assert W.edge_usable(m, "山庄大门|north") is True


def test_reverse_walk_does_not_downgrade_observed_edge():
    m = _map()
    m["edge_meta"]["山庄大门|north"] = {"source": "observed", "conf": 1.0}
    W.record_move(m, "长廊", "south", "山庄大门", True)
    meta = m["edge_meta"]["山庄大门|north"]
    assert meta.get("source") == "observed", meta
    assert float(meta.get("conf") or 0) == 1.0, meta


if __name__ == "__main__":
    test_reverse_walk_upgrades_stale_edge()
    test_reverse_walk_unblocks_blocked_edge()
    test_reverse_walk_does_not_downgrade_observed_edge()
    print("map reverse stale tests ok")
