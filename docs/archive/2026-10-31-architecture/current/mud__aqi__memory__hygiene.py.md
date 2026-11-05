# mud/aqi/memory/hygiene.py

> `aqi.memory.hygiene` · 289 行 · 状态 entry · 最后提交 2026-10-30 06:02

记忆卫生：去重 + 衰减，夜间可重复执行。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 19 | `_norm` | `(t)` | — | — | mud/aqi/memory/hygiene.py:71 run | prod |
| 24 | `_cos` | `(a, b)` | — | — | mud/aqi/memory/hygiene.py:30 semantic | prod |
| 30 | `semantic` | `(dry_run, threshold, ns_list)` | 字面不同、意思近似的合并（本地嵌入）。服务不可用就跳过。 | mud/aqi/core/store.py:83 embed, mud/aqi/memory/hygiene.py:24 _cos, mud/aqi/memory/facade.py:61 invalidate | mud/aqi/memory/hygiene.py:71 run | prod |
| 54 | `clean_provenance` | `(dry_run)` | 事实必须带世界来源；群聊/编造地点不留在游戏事实里。 | mud/aqi/memory/facade.py:48 invalidate_where | mud/aqi/memory/hygiene.py:71 run | internal |
| 71 | `run` | `(dry_run)` | — | mud/aqi/memory/hygiene.py:19 _norm, mud/aqi/memory/facade.py:61 invalidate, mud/aqi/memory/facade.py:48 invalidate_where, mud/aqi/memory/facade.py:39 touch_where, mud/aqi/memory/hygiene.py:54 clean_provenance, mud/aqi/memory/hygiene.py:30 semantic | mud/aqi2/tests/test_hygiene_keeps_llm_memory.py:11 test_llm_memory_survives_decay | prod |
| 124 | `repair` | `(items, dry_run, source)` | 用证据把记忆改对：新写一条，旧条目 invalid + supersedes 指向新条目。 | mud/aqi/core/store.py:195 get, mud/aqi/memory/facade.py:74 put, mud/aqi/core/store.py:29 _conn, mud/aqi/core/store.py:234 mark_status | mud/aqi2/tests/test_memory_repair.py:31 test_repair_rewrites_and_links_old_row, mud/aqi2/tests/test_memory_repair.py:51 test_repair_is_idempotent, mud/aqi2/tests/test_memory_repair.py:59 test_repair_dry_run_changes_nothing | test-only |
| 171 | `retire_kinds` | `(kinds, dry_run, reason)` | 退役已下线写者的产物（chat 流水 / 饮水信息 / 食物信息）。只标状态，不改正文。 | mud/aqi/core/store.py:29 _conn | mud/aqi2/tests/test_memory_repair.py:67 test_retire_noise_kinds, mud/aqi/memory/hygiene.py:273 repair_main | internal |
| 187 | `_place_rows` | `(kind)` | — | mud/aqi/core/store.py:29 _conn | mud/aqi2/tests/test_memory_repair.py:84 test_canonical_water_keeps_one_row_per_room, mud/aqi/memory/hygiene.py:201 resolve_place_contradictions | internal |
| 201 | `resolve_place_contradictions` | `(kind, keep, dry_run)` | 同一房间多条地点事实 → 只留 canonical，其余 supersedes 到 canonical。 | mud/aqi/memory/hygiene.py:187 _place_rows, mud/aqi/core/store.py:29 _conn | mud/aqi2/tests/test_memory_repair.py:84 test_canonical_water_keeps_one_row_per_room, mud/aqi/memory/hygiene.py:273 repair_main | internal |
| 231 | `audit` | `()` | 只读审计：给夜间链路出报告，不改任何事实。 | mud/aqi/core/store.py:29 _conn | mud/aqi2/tests/test_hygiene_audit.py:16 test_audit_reports_conflicts_without_writing | prod |
| 273 | `repair_main` | `(argv)` | CLI：python3 mud/aqi/memory/hygiene.py {audit/apply} | mud/aqi/memory/hygiene.py:171 retire_kinds, mud/aqi/memory/hygiene.py:201 resolve_place_contradictions | — | internal |

## import

- `sys`   (L6)
- `re`   (L6)
- `time`   (L6)
- `sqlite3`   (L6)
- `json`   (L6)
- `aqi.core` store  (L8)
- `aqi.memory` facade  (L9)