# mud/aqi/world/places.py

> `aqi.world.places` · 243 行 · 状态 live · 最后提交 2026-10-30 07:48

地点经验：统一记忆层（store.db 的 facts）的门面。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 24 | `_rows` | `(kind)` | — | mud/aqi/core/store.py:29 _conn | mud/aqi2/tests/test_water_facts.py:25 _fresh, mud/aqi/world/places.py:45 _active, mud/aqi2/tests/test_water_facts.py:94 test_ambiguous_place_is_not_usable_for_planning, mud/aqi/world/places.py:196 denied | prod |
| 45 | `_active` | `(kind)` | — | mud/aqi/world/places.py:24 _rows | mud/aqi/world/places.py:50 _usable, mud/aqi/world/places.py:93 learn, mud/aqi/world/places.py:147 entries, mud/aqi/world/places.py:160 mark_fill_failed, mud/aqi/world/places.py:175 forget, mud/aqi/world/places.py:182 mark_denied, mud/aqi/world/places.py:223 info | internal |
| 50 | `_usable` | `(kind)` | 规划视角：fill 失败/旧同名歧义的地点不算可用（事实仍在 entries() 里）。 | mud/aqi/world/places.py:45 _active | mud/aqi/world/places.py:78 load, mud/aqi/world/places.py:209 known | prod |
| 57 | `_desc` | `(kind, meta)` | — | — | mud/aqi/world/places.py:93 learn | internal |
| 78 | `load` | `()` | 兼容旧 API：返回 {kind: [room, ...]}，从记忆里现算。 | mud/aqi/world/places.py:50 _usable | mud/aqi/mind/navigation.py:12 learned, mud/aqi2/tests/test_supply_learning.py:14 _seed, mud/aqi2/tests/test_npc_water_hint.py:18 test_npc_water_answer_does_not_write_place, mud/aqi2/tests/test_supply_learning.py:21 _run, mud/aqi2/tests/test_places_store.py:29 test_forget_and_denied, mud/aqi2/tests/test_place_sense.py:31 test_llm_water_true_writes_place_with_evidence, mud/aqi/mind/explore.py:47 known_places, mud/aqi2/tests/test_place_sense.py:50 test_llm_unknown_not_written | prod |
| 88 | `save` | `(_d)` | 兼容旧 API：地点现在逐条写 store，不再整表保存。 | — | — | prod |
| 93 | `learn` | `(kind, room, source, conf, evidence, extra)` | 记一条地点事实；**合并**而不是重建，事实只会越来越具体。 | mud/aqi/world/places.py:45 _active, mud/aqi/world/places.py:57 _desc, mud/aqi/memory/facade.py:79 update, mud/aqi/memory/facade.py:133 remember_fact | mud/aqi2/tests/test_chain_places.py:10 test_water_uses_places_not_hardcoded, mud/aqi2/tests/test_explore_places.py:12 test_known_places_reads_store, mud/aqi2/tests/test_places_store.py:12 test_learn_writes_fact_and_reads_back, mud/aqi2/tests/test_supply_learning.py:14 _seed, mud/aqi/game/feedback_learning.py:4 learn_results, mud/aqi/mind/navigation.py:16 learn, mud/aqi2/tests/test_explore_places.py:17 test_search_needs_does_not_ask_when_place_known, mud/aqi2/tests/test_chain_places.py:20 test_sleep_uses_places | prod |
| 147 | `entries` | `(kind)` | 某个 kind 的全部有效地点事实（带 what/how/source/evidence/conf）。 | mud/aqi/world/places.py:45 _active | mud/aqi2/tests/test_water_facts.py:35 test_learn_keeps_what_and_evidence_when_later_call_has_none, mud/aqi2/tests/test_supply_learning.py:37 test_fill_no_water_forgets, mud/aqi2/tests/test_per_command_loc.py:39 test_learn_supply_credits_the_fill_room_not_batch_end, mud/aqi2/tests/test_water_facts.py:50 test_fill_failure_does_not_invalidate_the_fact, mud/aqi/mind/info.py:67 water_places, mud/aqi2/tests/test_water_facts.py:114 test_feedback_learning_fill_failure_does_not_invalidate_the_fact, mud/aqi2/tests/test_water_facts.py:130 test_both_writers_fill_failure_keeps_fact, mud/aqi2/tests/test_water_facts.py:176 test_weaker_source_does_not_overwrite_specific_what | prod |
| 160 | `mark_fill_failed` | `(kind, room, why)` | fill 失败只说明「这间房不能直接 fill」，**不**把水源事实整条作废。 | mud/aqi/world/places.py:45 _active, mud/aqi/core/store.py:184 set_meta, mud/aqi/world/places.py:182 mark_denied | mud/aqi2/tests/test_water_facts.py:50 test_fill_failure_does_not_invalidate_the_fact, mud/aqi/game/learning.py:49 learn_supply, mud/aqi2/tests/test_water_facts.py:158 test_water_line_prefers_current_room | prod |
| 175 | `forget` | `(kind, room)` | — | mud/aqi/world/places.py:45 _active, mud/aqi/core/store.py:234 mark_status | mud/aqi/game/feedback_learning.py:4 learn_results, mud/aqi2/tests/test_places_store.py:29 test_forget_and_denied, mud/tests/test_core.py:1806 test_places_model | prod |
| 182 | `mark_denied` | `(kind, room, why)` | — | mud/aqi/world/places.py:45 _active, mud/aqi/core/store.py:184 set_meta, mud/aqi/memory/facade.py:74 put | mud/aqi2/tests/test_places_store.py:29 test_forget_and_denied, mud/aqi2/tests/test_place_sense.py:92 test_denied_room_not_rewritten_by_llm, mud/aqi/world/places.py:160 mark_fill_failed | internal |
| 196 | `denied` | `(kind, room, ttl)` | — | mud/aqi/world/places.py:24 _rows | mud/aqi2/tests/test_places_store.py:29 test_forget_and_denied, mud/aqi/mind/place_sense.py:19 sense | prod |
| 209 | `known` | `(kind, last)` | — | mud/aqi/world/places.py:78 load, mud/aqi/world/places.py:50 _usable | mud/aqi2/tests/test_places_store.py:12 test_learn_writes_fact_and_reads_back, mud/aqi2/tests/test_places_store.py:22 test_confirmed_beats_suspect, mud/aqi/memory/recipes.py:12 _pre_ok, mud/aqi/mind/chain.py:31 means, mud/aqi/mind/info.py:52 bed_here, mud/aqi/mind/info.py:63 known_water, mud/aqi/mind/info.py:75 known_food, mud/aqi/mind/info.py:79 known_bed | prod |
| 216 | `_key` | `(r)` | — | — | — | prod |
| 223 | `info` | `(kind, room)` | — | mud/aqi/world/places.py:45 _active | mud/aqi2/tests/test_places_store.py:12 test_learn_writes_fact_and_reads_back, mud/aqi2/tests/test_place_sense.py:31 test_llm_water_true_writes_place_with_evidence, mud/aqi/mind/chain.py:31 means, mud/aqi/mind/navigation.py:81 places, mud/aqi/mind/navigation.py:127 advise, mud/tests/test_core.py:1794 test_places_source | prod |
| 233 | `set_here` | `(world, kind, room)` | — | — | mud/aqi/game/feedback_learning.py:4 learn_results, mud/aqi/game/learning.py:49 learn_supply, mud/tests/test_core.py:1806 test_places_model | prod |
| 238 | `clear_here` | `(world, kind)` | — | — | mud/aqi/game/feedback_learning.py:4 learn_results, mud/aqi/game/learning.py:49 learn_supply | prod |
| 242 | `here` | `(world, kind, room)` | — | — | mud/tests/test_core.py:1806 test_places_model | prod |

## import

- `json`   (L11)
- `time`   (L12)
- `aqi.core` store  (L14)
- `aqi.memory` facade  (L15)