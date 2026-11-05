# mud/aqi/memory/facade.py

> `aqi.memory.facade` · 224 行 · 状态 live · 最后提交 2026-10-29 12:17

单库记忆门面：类型化 remember/recall/forget/conflict。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 17 | `_put` | `(ns, text)` | — | mud/aqi/core/store.py:57 put | mud/aqi/memory/facade.py:74 put, mud/aqi/memory/facade.py:112 remember_event, mud/aqi/memory/facade.py:133 remember_fact, mud/aqi/memory/facade.py:145 remember_self | prod |
| 28 | `adjust_conf` | `(i, delta, status_below)` | — | mud/aqi/core/store.py:195 get, mud/aqi/memory/facade.py:79 update | mud/aqi/memory/knowledge.py:36 confirm, mud/aqi/memory/knowledge.py:45 contradict, mud/aqi2/tests/test_memory_facade.py:157 test_adjust_conf_and_touch | prod |
| 39 | `touch_where` | `(where, args, conn)` | — | mud/aqi/core/store.py:29 _conn | mud/aqi/memory/hygiene.py:71 run | prod |
| 48 | `invalidate_where` | `(where, args, conn)` | 批量作废的唯一入口；where 由调用方给，但 SQL 留在 facade。 | mud/aqi/core/store.py:29 _conn | mud/aqi/memory/knowledge.py:6 _supersede, mud/aqi/memory/hygiene.py:54 clean_provenance, mud/aqi/memory/hygiene.py:71 run | prod |
| 61 | `invalidate` | `(i, reason, supersedes, conn)` | 删除/作废记忆的唯一入口；支持调用方已有事务连接。 | mud/aqi/core/store.py:234 mark_status, mud/aqi/memory/facade.py:79 update | mud/aqi/memory/consolidate.py:19 main, mud/aqi/memory/hygiene.py:30 semantic, mud/aqi/memory/knowledge.py:54 invalidate, mud/aqi/memory/hygiene.py:71 run, mud/aqi/mind/card.py:103 _sync_kind, mud/aqi2/tests/test_memory_facade.py:147 test_facade_invalidate_is_the_delete_path | prod |
| 74 | `put` | `(ns, text)` | 兼容旧适配器的统一写入口；P4b 加 ns/visibility 校验。 | mud/aqi/memory/facade.py:17 _put | mud/aqi/memory/memories.py:6 remember, mud/aqi2/tests/test_hygiene_audit.py:16 test_audit_reports_conflicts_without_writing, mud/aqi/memory/lessons.py:19 record, mud/aqi2/tests/test_memory_repair.py:31 test_repair_rewrites_and_links_old_row, mud/aqi/memory/skills.py:29 record, mud/aqi/memory/actions.py:24 note, mud/aqi/mind/belief.py:38 observe, mud/aqi/memory/actions.py:47 learn_help | prod |
| 79 | `update` | `(i)` | 门面内更新单条记忆的字段（text/meta/conf/source/importance/status/world）。 | mud/aqi/core/store.py:29 _conn | mud/aqi/memory/facade.py:28 adjust_conf, mud/aqi/memory/actions.py:24 note, mud/aqi/memory/skills.py:29 record, mud/aqi/memory/recipes.py:43 save, mud/aqi/memory/knowledge.py:54 invalidate, mud/aqi/memory/memory_os.py:43 cold_out, mud/aqi/memory/facade.py:61 invalidate, mud/aqi/world/places.py:93 learn | prod |
| 104 | `_meta` | `(base)` | — | — | mud/aqi/memory/facade.py:112 remember_event, mud/aqi/memory/facade.py:133 remember_fact, mud/aqi/memory/facade.py:145 remember_self | prod |
| 112 | `remember_event` | `(text, world, source, refs, importance, ts, kind, meta)` | — | mud/aqi/memory/facade.py:104 _meta, mud/aqi/memory/facade.py:17 _put | mud/aqi2/tests/test_context_pack.py:18 test_recall_facts_events_self_with_provenance, mud/aqi2/tests/test_memory_facade.py:20 test_event_and_fact_provenance, mud/aqi2/tests/test_context_pack.py:31 test_context_pack_budget_and_sources, mud/aqi2/tests/test_memory_write.py:51 test_qq_event_tags, mud/aqi2/tests/test_memory_facade.py:61 test_forget_invalidates, mud/aqi2/tests/test_memory_facade.py:106 test_scope_private_cannot_enter_mud, mud/aqi/memory/facade.py:119 remember_action, mud/aqi/social/commitments.py:135 _emit_done | prod |
| 119 | `remember_action` | `(cmd, ok, known, changes, raw, loc, world, refs, importance)` | 逐命令情景：known 才写成败；unknown 只写“试过”。 | mud/aqi/memory/facade.py:112 remember_event | mud/aqi2/tests/test_memory_write.py:18 test_action_known_and_unknown, mud/aqi/game/events.py:15 remember_results, mud/aqi/game/learning.py:164 confirm_pending | prod |
| 133 | `remember_fact` | `(text, world, source, subject, predicate, object, conf, importance, tags, ts, meta, kind)` | — | mud/aqi/memory/facade.py:150 _conflicts, mud/aqi/core/store.py:234 mark_status, mud/aqi/memory/facade.py:104 _meta, mud/aqi/memory/facade.py:17 _put | mud/aqi/memory/knowledge.py:14 add, mud/aqi2/tests/test_context_pack.py:18 test_recall_facts_events_self_with_provenance, mud/aqi2/tests/test_memory_facade.py:20 test_event_and_fact_provenance, mud/aqi2/tests/test_context_pack.py:31 test_context_pack_budget_and_sources, mud/aqi2/tests/test_memory_facade.py:36 test_recall_filters_world, mud/aqi2/tests/test_memory_facade.py:48 test_conflict_marks_old_suspect, mud/aqi/world/places.py:93 learn, mud/aqi2/tests/test_memory_facade.py:157 test_adjust_conf_and_touch | prod |
| 145 | `remember_self` | `(text, world, source, importance, meta)` | — | mud/aqi/memory/facade.py:17 _put, mud/aqi/memory/facade.py:104 _meta | mud/aqi2/tests/test_context_pack.py:18 test_recall_facts_events_self_with_provenance, mud/aqi2/tests/test_context_pack.py:31 test_context_pack_budget_and_sources | test-only |
| 150 | `_conflicts` | `(world, subject, predicate, text)` | — | mud/aqi/core/store.py:29 _conn | mud/aqi/memory/facade.py:133 remember_fact | internal |
| 167 | `recall` | `(query, world, k, ns, budget_chars)` | 跨类型检索；返回带 ns/world/source/conf/score/meta 的条目。 | mud/aqi/core/store.py:115 query, mud/aqi/core/store.py:195 get | mud/aqi2/tests/test_context_pack.py:18 test_recall_facts_events_self_with_provenance, mud/aqi2/tests/test_memory_facade.py:36 test_recall_filters_world, mud/aqi/memory/facade.py:201 context_pack | prod |
| 201 | `context_pack` | `(query, world, k, budget_chars, ns)` | 给一次判断的 ContextPack：跨源召回、预算内、带 provenance。 | mud/aqi/memory/facade.py:167 recall | mud/aqi2/tests/test_context_pack.py:31 test_context_pack_budget_and_sources, mud/aqi/game/context.py:4 build, mud/aqi/mind/context.py:175 _b_memory | prod |
| 219 | `forget` | `(i, reason)` | — | mud/aqi/core/store.py:234 mark_status | mud/aqi2/tests/test_memory_facade.py:61 test_forget_invalidates | prod |
| 223 | `stats` | `()` | — | mud/aqi/core/store.py:246 stats | — | prod |

## import

- `json`   (L8)
- `time`   (L9)
- `aqi.core` store  (L11)