# mud/aqi/mind/worldmap.py

> `aqi.mind.worldmap` · 195 行 · 状态 entry · 最后提交 2026-10-30 07:39

兼容层：地图核心在 aqi.world.map；这里保留语义解析与 belief 副作用。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 9 | `observe_room` | `(localmap_raw, look, known, llm, timeout)` | A1.2：LLM 读完整 localmap + 当前 look，提房间键；程序只校验。 | mud/aqi/mind/plan.py:19 set | mud/aqi2/tests/test_room_identity.py:31 test_llm_proposes_two_keys_with_evidence, mud/aqi2/tests/test_room_identity.py:45 test_llm_evidence_must_exist_in_raw_or_look, mud/aqi2/tests/test_room_identity.py:51 test_llm_key_must_not_conflict_with_known, mud/aqi2/tests/test_room_identity.py:58 test_weak_evidence_is_rejected, mud/aqi2/tests/test_room_identity.py:64 test_overlong_adjacency_key_is_rejected, mud/aqi2/tests/test_room_identity.py:71 test_single_row_for_duplicate_name_is_unknown, mud/aqi2/tests/test_room_identity.py:77 test_unique_room_one_row_is_accepted, mud/aqi2/tests/test_room_identity.py:85 test_llm_failure_is_unknown_not_fabricated | internal |
| 91 | `_norm_room_text` | `(text)` | — | — | mud/aqi/mind/worldmap.py:95 bind_room | internal |
| 95 | `bind_room` | `(st, map_data, localmap_raw, llm)` | 把当前 look 绑定到 map 里已有的 room_key。 | mud/aqi/mind/worldmap.py:91 _norm_room_text, mud/aqi/mind/worldmap.py:9 observe_room | mud/aqi2/tests/test_room_binding.py:24 test_unique_room_binds_directly, mud/aqi2/tests/test_room_binding.py:31 test_duplicate_room_matches_desc_and_exits, mud/aqi/game/observer.py:9 Observer.observe, mud/aqi2/tests/test_room_binding.py:39 test_duplicate_room_other_desc, mud/aqi2/tests/test_room_binding.py:46 test_ambiguous_without_llm_is_marked_not_guessed, mud/aqi2/tests/test_room_binding.py:53 test_ambiguous_llm_key_must_be_known_candidate, mud/aqi2/tests/test_room_binding.py:66 test_llm_unknown_key_is_rejected | prod |
| 152 | `see_room` | `(m, name, desc, exits, items, npcs)` | — | mud/aqi/mind/belief.py:38 observe, mud/aqi/mind/belief.py:75 note_landmark, mud/aqi/world/map.py:38 see_room | mud/aqi/game/refresh.py:5 context | prod |
| 161 | `learn_localmap` | `(raw, semantic)` | 合并 localmaps：优先理解层，失败退几何；只补未知/不冲突的边。 | mud/aqi/mind/understand.py:217 parse, mud/aqi/world/map.py:431 _merge_localmap, mud/aqi/world/map.py:454 learn_localmap | mud/aqi/game/context_learning.py:4 learn_context, mud/tests/test_core.py:1412 test_map_observed_wins, mud/tests/test_core.py:1430 test_localmap_semantic | prod |

## import

- `re`   (L2)
- `aqi.world.map` PATH  (L3)
- `aqi.world.map` load  (L3)
- `aqi.world.map` save  (L3)
- `aqi.world.map` record_move  (L3)
- `aqi.world.map` known  (L3)
- `aqi.world.map` get_shop  (L3)
- `aqi.world.map` record_shop  (L3)
- `aqi.world.map` summary  (L3)
- `aqi.world.map` parse_localmap  (L3)
- `aqi.world.map` _merge_localmap  (L3)
- `aqi.world.map` _ROOM_END  (L3)
- `aqi.world.map` _SKIP  (L3)
- `aqi.world.map` _labels  (L3)
- `aqi.world.map` _between  (L3)
- `aqi.world` map  (L7)
- `json`   (L17)
- `sys`   (L187)
- `json`   (L187)
- `aqi.mind` belief  (L154)
- `aqi.core` llmcfg  (L43)
- `aqi.mind` understand  (L165)