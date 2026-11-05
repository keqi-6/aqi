# mud/aqi/mind/route.py

> `aqi.mind.route` · 136 行 · 状态 entry · 最后提交 2026-10-30 09:31

在最短路图上给出方向：从当前房间到目标房间，第一条该走的方向。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 13 | `_graph` | `()` | — | mud/aqi/world/map.py:24 load, mud/aqi/mind/plan.py:19 set, mud/aqi/world/map.py:50 edge_usable | mud/aqi/mind/route.py:33 path, mud/aqi/mind/route.py:53 steps, mud/aqi/mind/route.py:73 probe_step, mud/aqi/mind/route.py:112 toward_room | internal |
| 33 | `path` | `(frm, to)` | — | mud/aqi/mind/route.py:13 _graph | mud/aqi2/tests/test_gate_route.py:8 test_gate_exit_observation, mud/aqi2/tests/test_route_observed.py:8 test_localmap_guidance_usable_and_blocked, mud/aqi2/tests/test_route_priority.py:8 test_observed_beats_localmap, mud/aqi2/tests/test_route_two_level.py:24 test_one_candidate_probe_allowed, mud/aqi2/tests/test_route_priority.py:24 test_localmap_only_still_works, mud/aqi2/tests/test_route_two_level.py:32 test_two_candidates_cannot_be_chained, mud/aqi2/tests/test_route_two_level.py:53 test_candidate_is_usable_as_one_probe, mud/aqi/mind/outcome.py:59 progress_toward | prod |
| 53 | `steps` | `(frm, to)` | 逐步：[(方向, 到达房间)]，比只给方向更不容易走错。 | mud/aqi/mind/route.py:13 _graph | mud/aqi/mind/navigation.py:20 find_item, mud/aqi/mind/ops.py:36 _resolve, mud/aqi/mind/explore.py:55 _reachable, mud/aqi/mind/navigation.py:47 find_npc, mud/aqi/game/turn.py:20 take, mud/aqi/mind/navigation.py:81 places, mud/aqi/mind/route.py:108 describe_steps, mud/aqi/game/refresh.py:144 quest_route | prod |
| 73 | `probe_step` | `(frm, to)` | R4 单段探路：返回“到第一条 candidate 为止”的路径。 | mud/aqi/mind/route.py:13 _graph | mud/aqi2/tests/test_route_probe.py:30 test_probe_step_stops_at_first_candidate, mud/aqi2/tests/test_route_probe.py:40 test_probe_step_uses_full_path_without_candidate, mud/aqi2/tests/test_route_probe.py:50 test_probe_step_empty_when_unreachable, mud/aqi/game/turn.py:20 take | prod |
| 108 | `describe_steps` | `(frm, to)` | — | mud/aqi/mind/route.py:53 steps | mud/aqi/mind/navigation.py:20 find_item, mud/aqi/mind/navigation.py:47 find_npc, mud/aqi/mind/navigation.py:81 places | prod |
| 112 | `toward_room` | `(frm, want_items, want_words)` | 找一个"地上有吃的"或"是水源"的房间，返回 (房间, 方向序列)。 | mud/aqi/mind/route.py:13 _graph, mud/aqi/mind/route.py:33 path | mud/aqi2/context.py:32 _route, mud/aqi/mind/route.py:128 describe | prod |
| 128 | `describe` | `(frm, to, want_items)` | — | mud/aqi/mind/route.py:33 path, mud/aqi/mind/route.py:112 toward_room | — | prod |

## import

- `os`   (L4)
- `sys`   (L4)
- `os`   (L6)
- `sys`   (L6)
- `aqi.core.paths` MUD  (L8)
- `json`   (L9)
- `collections` deque  (L10)
- `aqi.world` map  (L11)
- `heapq`   (L36)
- `heapq`   (L56)
- `heapq`   (L84)
- `sys`   (L134)