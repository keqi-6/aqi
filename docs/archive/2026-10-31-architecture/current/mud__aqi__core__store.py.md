# mud/aqi/core/store.py

> `aqi.core.store` · 272 行 · 状态 entry · 最后提交 2026-10-30 03:23

统一记忆存储：一个 SQLite，所有"记得的东西"都在这里。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 17 | `_tok` | `(s)` | — | mud/aqi/mind/plan.py:19 set | mud/aqi/core/store.py:115 query | prod |
| 29 | `_conn` | `()` | — | — | mud/embed_backfill.py:11 main, mud/aqi2/tests/test_card_store.py:11 test_set_traits_writes_and_reads_back, mud/aqi2/tests/test_narrative_store.py:11 test_update_writes_chapter_and_values_to_store, mud/aqi2/tests/test_cold_out_keeps_llm_memory.py:11 test_cold_out_skips_llm_memory, mud/aqi2/tests/test_hygiene_keeps_llm_memory.py:11 test_llm_memory_survives_decay, mud/aqi2/tests/test_memory_index_time.py:10 test_build_handles_string_and_float_updated, mud/aqi/mind/belief.py:19 _row, mud/aqi/mind/narrative.py:22 _rows | prod |
| 49 | `_ts` | `(v)` | — | — | mud/aqi/memory/index.py:10 build, mud/aqi/memory/memory_os.py:28 heat, mud/aqi/core/store.py:57 put, mud/aqi/core/store.py:100 _activation, mud/aqi/core/store.py:153 recent | prod |
| 57 | `put` | `(ns, text, kind, meta, source, conf, importance, ts, world)` | — | mud/aqi/core/store.py:49 _ts, mud/aqi/core/store.py:29 _conn | mud/aqi2/tests/test_memory_visibility.py:9 _fresh_db, mud/aqi2/tests/test_cold_out_keeps_llm_memory.py:11 test_cold_out_skips_llm_memory, mud/aqi2/tests/test_hygiene_keeps_llm_memory.py:11 test_llm_memory_survives_decay, mud/aqi2/tests/test_consolidate_keeps_llm_memory.py:17 test_llm_memory_survives_expiry, mud/aqi2/tests/test_memory_recent_order.py:19 test_recent_ignores_recall_touch, mud/aqi2/tests/test_visibility_strict.py:20 test_public_strict_excludes_unknown_and_private, mud/aqi2/tests/test_memory_index_time.py:10 test_build_handles_string_and_float_updated, mud/aqi/memory/facade.py:17 _put | prod |
| 77 | `_cos` | `(a, b)` | — | — | mud/aqi/core/store.py:115 query, mud/aqi/core/store.py:205 related | prod |
| 83 | `embed` | `(text, timeout)` | 调本地嵌入服务（OpenAI 兼容）。失败返回 None，不影响主流程。 | — | mud/aqi/mind/autonomy.py:24 _cos_dup, mud/aqi/memory/hygiene.py:30 semantic, mud/aqi/memory/skills.py:50 embed_all, mud/aqi/mind/intentions.py:116 _cos_dup, mud/aqi/core/store.py:115 query | prod |
| 97 | `set_embedding` | `(i, vec)` | — | mud/aqi/core/store.py:29 _conn | mud/embed_backfill.py:11 main, mud/aqi/memory/skills.py:50 embed_all, mud/tests/test_core.py:279 test_store_related | prod |
| 100 | `_activation` | `(access)` | — | mud/aqi/core/store.py:49 _ts | mud/aqi/core/store.py:115 query | prod |
| 115 | `query` | `(ns, q, k, min_conf, include, world, visibility)` | — | mud/aqi/core/store.py:17 _tok, mud/aqi/core/store.py:29 _conn, mud/aqi/core/store.py:83 embed, mud/aqi/core/store.py:77 _cos, mud/aqi/core/store.py:100 _activation, mud/aqi/core/store.py:173 touch | mud/aqi/memory/memories.py:14 recall, mud/aqi/memory/actions.py:17 _get, mud/aqi2/tests/test_memory_visibility.py:16 test_public_query_excludes_private, mud/aqi2/tests/test_places_store.py:12 test_learn_writes_fact_and_reads_back, mud/aqi/memory/knowledge.py:22 search, mud/aqi2/tests/test_visibility_strict.py:20 test_public_strict_excludes_unknown_and_private, mud/aqi2/tests/test_memory_judge_chat.py:17 test_llm_writes_private_chat_memory, mud/aqi2/tests/test_memory_judge.py:25 test_llm_decides_what_to_remember | prod |
| 153 | `recent` | `(ns, n, world, include)` | — | mud/aqi/core/store.py:29 _conn, mud/aqi/core/store.py:49 _ts, mud/aqi/core/store.py:164 _created | mud/aqi/memory/memories.py:9 latest, mud/aqi2/tests/test_memory_recent_order.py:19 test_recent_ignores_recall_touch, mud/aqi2/tests/test_per_command_loc.py:25 test_remember_results_uses_each_command_loc, mud/aqi2/tests/test_memory_judge_chat.py:31 test_chat_empty_remember_writes_nothing, mud/aqi2/tests/test_memory_recent_order.py:30 test_recent_still_newest_first_without_touch, mud/aqi2/tests/test_memory_write.py:31 test_remember_results_writes_each, mud/aqi2/tests/test_memory_judge.py:39 test_empty_remember_writes_nothing, mud/aqi2/tests/test_commitment_bridge.py:37 test_close_writes_back_bus_and_memory | prod |
| 164 | `_created` | `(r)` | — | — | mud/aqi/core/store.py:153 recent | internal |
| 173 | `touch` | `(i)` | — | mud/aqi/core/store.py:29 _conn | mud/aqi2/tests/test_memory_recent_order.py:19 test_recent_ignores_recall_touch, mud/aqi/core/store.py:115 query | prod |
| 184 | `set_meta` | `(i, patch)` | — | mud/aqi/core/store.py:29 _conn | mud/aqi/mind/belief.py:38 observe, mud/aqi/mind/card.py:50 _put, mud/aqi/mind/belief.py:75 note_landmark, mud/aqi/mind/intentions.py:71 _upsert, mud/aqi2/tests/test_water_facts.py:94 test_ambiguous_place_is_not_usable_for_planning, mud/aqi/memory/memory_os.py:96 promote, mud/aqi/world/places.py:160 mark_fill_failed, mud/aqi/world/places.py:182 mark_denied | prod |
| 195 | `get` | `(i)` | — | mud/aqi/core/store.py:29 _conn | mud/aqi2/tests/test_memory_write.py:18 test_action_known_and_unknown, mud/aqi2/tests/test_memory_facade.py:20 test_event_and_fact_provenance, mud/aqi2/tests/test_memory_judge_chat.py:17 test_llm_writes_private_chat_memory, mud/aqi/memory/facade.py:28 adjust_conf, mud/aqi2/tests/test_memory_repair.py:31 test_repair_rewrites_and_links_old_row, mud/aqi2/tests/test_memory_facade.py:48 test_conflict_marks_old_suspect, mud/aqi2/tests/test_memory_write.py:51 test_qq_event_tags, mud/aqi2/tests/test_memory_repair.py:59 test_repair_dry_run_changes_nothing | prod |
| 205 | `related` | `(i, k, min_sim)` | A-MEM 式关联：找语义相近的同类记忆。 | mud/aqi/core/store.py:195 get, mud/aqi/core/store.py:29 _conn, mud/aqi/core/store.py:77 _cos | mud/aqi/memory/memories.py:14 recall, mud/mcp_server.py:69 _related, mud/tests/test_core.py:279 test_store_related | prod |
| 225 | `invalidate` | `(i, reason, superseded_by)` | — | mud/aqi/core/store.py:29 _conn | mud/mcp_server.py:60 _forget, mud/tests/test_core.py:140 test_store_reactivate, mud/tests/test_core.py:292 test_store_meta_related, plugins/astrbot_plugin_persona_live/main.py:891 PersonaLive.forget | prod |
| 234 | `mark_status` | `(i, status, reason)` | 唯一状态迁移入口：active/suspect/invalid；reason 只做审计。 | mud/aqi/core/store.py:29 _conn, mud/aqi/core/store.py:184 set_meta | mud/aqi2/tests/test_water_facts.py:25 _fresh, mud/aqi/memory/facade.py:61 invalidate, mud/aqi/mind/intentions.py:71 _upsert, mud/aqi/memory/facade.py:133 remember_fact, mud/aqi/memory/hygiene.py:124 repair, mud/aqi/world/places.py:175 forget, mud/aqi/memory/facade.py:219 forget | prod |
| 246 | `stats` | `()` | — | mud/aqi/core/store.py:29 _conn | mud/smoke.py:18 check, mud/aqi2/tests/test_hygiene_audit.py:16 test_audit_reports_conflicts_without_writing, mud/audit.py:40 main, mud/aqi/memory/facade.py:223 stats | prod |
| 254 | `export_jsonl` | `(path, ns)` | — | mud/aqi/core/store.py:29 _conn | — | prod |

## import

- `os`   (L6)
- `sys`   (L6)
- `os`   (L8)
- `sys`   (L8)
- `aqi.core.paths` DATA  (L10)
- `json`   (L11)
- `math`   (L11)
- `os`   (L11)
- `re`   (L11)
- `sqlite3`   (L11)
- `time`   (L11)
- `os`   (L85)
- `urllib.request`   (L88)