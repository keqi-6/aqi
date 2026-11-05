# mud/aqi/world/map.py

> `aqi.world.map` · 478 行 · 状态 entry · 最后提交 2026-10-30 09:30

她脑中的世界：自己走出来的房间与路。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 11 | `_blank` | `()` | — | — | mud/aqi/world/map.py:14 _normalize, mud/aqi/world/map.py:24 load | prod |
| 14 | `_normalize` | `(d)` | — | mud/aqi/world/map.py:11 _blank | mud/aqi/world/map.py:24 load, mud/aqi/world/map.py:30 save, mud/tests/test_core.py:1406 test_map_schema | prod |
| 24 | `load` | `()` | — | mud/aqi/world/map.py:14 _normalize, mud/aqi/world/map.py:11 _blank | mud/plugins/worldmap_memory/main.py:3 on_observe, mud/aqi/world/rooms.py:4 all_rooms, mud/aqi/mind/chain.py:12 _map, mud/aqi/mind/plan.py:9 _route_version, mud/aqi/mind/route.py:13 _graph, mud/aqi/mind/info.py:14 _map, mud/aqi/mind/navigation.py:20 find_item, mud/behavior_metrics.py:18 compute | prod |
| 30 | `save` | `(d)` | — | mud/aqi/world/map.py:14 _normalize | mud/plugins/worldmap_memory/main.py:3 on_observe, mud/aqi/game/action_runner.py:55 run_commands, mud/aqi/world/map.py:200 record_shop, mud/tests/test_core.py:1392 test_map_save_atomic | prod |
| 38 | `see_room` | `(m, name, desc, exits, items, npcs)` | — | — | mud/plugins/worldmap_memory/main.py:3 on_observe, mud/aqi/mind/worldmap.py:152 see_room | prod |
| 50 | `edge_usable` | `(m, key, now)` | 边可用性：blocked/stale 才不可用；localmap/geometry 是 guidance，可走但需执行验证。 | — | mud/aqi/mind/route.py:13 _graph, mud/aqi/world/map.py:103 step_usable | prod |
| 60 | `sync_exits` | `(m, room, exits, now)` | 用当前房间的 look exits 校正边：有则激活，无则 block；不猜目标。 | mud/aqi/mind/plan.py:19 set | mud/aqi2/tests/test_gate_route.py:8 test_gate_exit_observation, mud/aqi2/tests/test_special_exit.py:16 test_sync_exits_does_not_block_special, mud/aqi2/tests/test_map_reverse.py:21 test_empty_exits_does_not_block_edges, mud/aqi2/tests/test_route_observed.py:26 test_sync_exits_unblocks_and_blocks, mud/aqi2/tests/test_map_reverse.py:28 test_seen_exits_still_blocks_missing, mud/aqi2/tests/test_map_edge_hygiene.py:33 test_sync_exits_blocks_empty_direction_edge, mud/aqi/game/action_runner.py:55 run_commands | prod |
| 103 | `step_usable` | `(m, room, step)` | 这一步是否可用：普通出口，或已观测且未 blocked 的特殊命令边。 | mud/aqi/world/map.py:50 edge_usable | mud/aqi/game/turn.py:20 take, mud/aqi/game/reflexes.py:47 plan | prod |
| 115 | `record_gate` | `(m, frm, direction, to, ttl)` | 开门成功后写一条有时效的动态边；过期自动不可导航。 | — | — | dead |
| 126 | `record_move` | `(m, frm, direction, to, ok)` | 记一条路：从 frm 往 direction 到 to；走不通也记，免得再撞。 | — | mud/aqi2/tests/test_map_reverse.py:7 test_record_move_adds_reverse, mud/aqi2/tests/test_map_reverse.py:15 test_reverse_does_not_overwrite_existing, mud/plugins/worldmap_memory/main.py:3 on_observe, mud/aqi2/tests/test_map_edge_hygiene.py:25 test_record_move_refuses_empty_direction, mud/aqi2/tests/test_route_two_level.py:42 test_reverse_move_upgrades_candidate, mud/aqi2/tests/test_map_edge_hygiene.py:56 test_guess_edges_are_marked_candidate | prod |
| 163 | `prune_bad_edges` | `(m)` | 删掉没有方向或没有目标的边（R4 数据迁移用）；返回删除条数。 | — | mud/aqi2/tests/test_map_edge_hygiene.py:42 test_prune_bad_edges_removes_empty_and_targetless | test-only |
| 174 | `mark_candidates` | `(m)` | 给 llm/localmaps 猜的边打 candidate 标记（只标注，不改可用性）。 | — | mud/aqi2/tests/test_map_edge_hygiene.py:56 test_guess_edges_are_marked_candidate | test-only |
| 185 | `known` | `(m, room)` | 她在这一间房里已经知道什么。 | — | mud/aqi/world/map.py:288 summary | prod |
| 194 | `get_shop` | `(name)` | — | mud/aqi/world/map.py:24 load | — | prod |
| 200 | `record_shop` | `(name, shop)` | 把某家店的货架/价格记在房间上，下次不用重新 list。 | mud/aqi/world/map.py:24 load, mud/aqi/world/map.py:30 save | — | prod |
| 209 | `split_room_identity` | `(m, old, parts)` | 把一个同名房节点拆成多个带 key 的房间（纯迁移，不猜未给的事实）。 | — | mud/aqi2/tests/test_room_split.py:46 test_split_removes_old_room_and_its_stale_data, mud/aqi2/tests/test_room_split.py:58 test_split_edges_and_blocks_are_rekeyed, mud/aqi2/tests/test_room_split.py:68 test_orphan_edges_pointing_to_old_room_are_removed, mud/aqi2/tests/test_room_split.py:78 test_split_keeps_observed_meta_and_marks_ambiguous_reverse | test-only |
| 288 | `summary` | `(m, room)` | — | mud/aqi/world/map.py:185 known | — | prod |
| 307 | `_labels` | `(line)` | — | — | mud/aqi/world/map.py:335 _parse_localmap | internal |
| 322 | `_between` | `(line, a, b)` | — | — | mud/aqi/world/map.py:335 _parse_localmap | internal |
| 325 | `_clean_localmap` | `(raw)` | — | — | mud/aqi/world/map.py:335 _parse_localmap | internal |
| 335 | `_parse_localmap` | `(raw, identity)` | 几何候选：identity=False 保持旧行为；True 保留 label/key/同名候选。 | mud/aqi/world/map.py:325 _clean_localmap, mud/aqi/world/map.py:307 _labels, mud/aqi/world/map.py:322 _between, mud/aqi/world/map.py:372 put, mud/aqi/world/map.py:389 _cols_between | mud/aqi/world/map.py:419 parse_localmap, mud/aqi/world/map.py:424 parse_localmap_identity | internal |
| 372 | `put` | `(a, d, b)` | — | — | mud/aqi/world/map.py:335 _parse_localmap | prod |
| 389 | `_cols_between` | `(a, b)` | — | — | mud/aqi/world/map.py:335 _parse_localmap | internal |
| 419 | `parse_localmap` | `(raw)` | 兼容旧 API：按显示名合并；不要用它决定同名房身份。 | mud/aqi/world/map.py:335 _parse_localmap | mud/aqi2/tests/test_localmap_identity.py:65 test_legacy_parser_still_collapses_for_compatibility, mud/aqi2/observe/parsers.py:111 localmaps, mud/aqi/world/map.py:454 learn_localmap, mud/aqi/world/map.py:460 merge_localmap | prod |
| 424 | `parse_localmap_identity` | `(raw)` | A1.1 候选层：保留 localmap 数字键；同名房按位置给出候选后缀。 | mud/aqi/world/map.py:335 _parse_localmap | mud/aqi2/tests/test_localmap_identity.py:35 test_numeric_localmap_labels_are_preserved, mud/aqi2/tests/test_localmap_identity.py:45 test_duplicate_localmap_names_are_not_collapsed, mud/aqi2/tests/test_localmap_identity.py:55 test_duplicate_keys_have_separate_edges | test-only |
| 431 | `_merge_localmap` | `(parsed, source, load_fn, save_fn)` | — | — | mud/aqi/mind/worldmap.py:161 learn_localmap, mud/aqi/world/map.py:454 learn_localmap, mud/aqi/world/map.py:460 merge_localmap | prod |
| 454 | `learn_localmap` | `(raw)` | 纯几何兜底：只补未知/不冲突的边。 | mud/aqi/world/map.py:419 parse_localmap, mud/aqi/world/map.py:431 _merge_localmap | mud/aqi/mind/worldmap.py:161 learn_localmap | prod |
| 460 | `merge_localmap` | `(raw, source, load_fn, save_fn)` | 把游戏画的 ASCII 地图并入她的世界模型。 | mud/aqi/world/map.py:419 parse_localmap, mud/aqi/world/map.py:431 _merge_localmap | mud/aqi2/tests/test_observe_full.py:71 test_localmap_merge_is_injectable, mud/aqi2/persist.py:191 record | prod |

## import

- `os`   (L4)
- `sys`   (L4)
- `json`   (L4)
- `time`   (L4)
- `re`   (L4)
- `aqi.core.paths` MUD  (L6)
- `time`   (L67)
- `aqi.body.canon` DIR_ALIAS  (L72)
- `sys`   (L470)
- `json`   (L470)