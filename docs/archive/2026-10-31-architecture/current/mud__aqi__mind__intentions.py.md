# mud/aqi/mind/intentions.py

> `aqi.mind.intentions` · 246 行 · 状态 live · 最后提交 2026-10-30 05:34

意图：跨轮挂着的事——目标、为什么、下一步、进度、上次推进。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 20 | `_meta` | `(row)` | — | — | mud/aqi/mind/intentions.py:27 _rows | prod |
| 27 | `_rows` | `(include)` | — | mud/aqi/core/store.py:29 _conn, mud/aqi/mind/intentions.py:20 _meta | mud/aqi/mind/intentions.py:43 _active_rows, mud/aqi/mind/intentions.py:47 _find, mud/aqi/mind/intentions.py:56 all, mud/aqi/mind/intentions.py:150 add, mud/aqi/mind/intentions.py:231 abandoned | prod |
| 43 | `_active_rows` | `()` | — | mud/aqi/mind/intentions.py:27 _rows | mud/aqi/mind/intentions.py:129 prune, mud/aqi/mind/intentions.py:172 current, mud/aqi/mind/intentions.py:187 touch, mud/aqi/mind/intentions.py:206 stalled, mud/aqi/mind/intentions.py:213 fail, mud/aqi/mind/intentions.py:235 complete | internal |
| 47 | `_find` | `(goal, iid)` | — | mud/aqi/mind/intentions.py:27 _rows | mud/aqi/mind/intentions.py:71 _upsert | prod |
| 56 | `all` | `()` | 返回全部意图（活跃 + 最近非活跃），与旧 JSON 字段兼容。 | mud/aqi/mind/intentions.py:27 _rows | mud/aqi2/context.py:9 _active_intention, mud/aqi2/tests/test_commitments_store.py:12 test_add_creates_promise_intention, mud/aqi/mind/autonomy.py:19 intents, mud/aqi2/tests/test_survival_route.py:16 test_context_does_not_auto_intend, mud/aqi2/tests/test_commitments_store.py:20 test_close_updates_intention, mud/aqi/mind/objectives.py:20 load, mud/aqi/social/commitments.py:23 _intents, mud/aqi/mind/objectives.py:36 pending | prod |
| 64 | `save` | `(items)` | 兼容旧调用：逐条 upsert（不再整表写）。 | mud/aqi/mind/intentions.py:71 _upsert | mud/aqi2/tests/test_commitments_store.py:54 test_forgotten_promise_is_not_open, mud/aqi2/tests/test_commitments_store.py:71 test_visible_when_promise_meta_exists_even_if_kind_other, mud/aqi/social/commitments.py:71 add, mud/aqi/social/commitments.py:160 expire_open, mud/aqi/social/commitments.py:187 close | prod |
| 71 | `_upsert` | `(it)` | — | mud/aqi/mind/intentions.py:47 _find, mud/aqi/memory/facade.py:74 put, mud/aqi/core/store.py:234 mark_status, mud/aqi/core/store.py:184 set_meta | mud/aqi/mind/intentions.py:64 save, mud/aqi/mind/intentions.py:129 prune, mud/aqi/mind/intentions.py:150 add, mud/aqi/mind/intentions.py:172 current, mud/aqi/mind/intentions.py:187 touch, mud/aqi/mind/intentions.py:213 fail, mud/aqi/mind/intentions.py:235 complete | internal |
| 89 | `_norm` | `(t)` | — | — | mud/aqi/mind/intentions.py:96 _grams, mud/aqi/mind/intentions.py:101 _similar | prod |
| 96 | `_grams` | `(t)` | — | mud/aqi/mind/intentions.py:89 _norm | mud/aqi/mind/intentions.py:101 _similar | prod |
| 101 | `_similar` | `(a, b)` | — | mud/aqi/mind/intentions.py:89 _norm, mud/aqi/mind/intentions.py:96 _grams | mud/aqi/mind/intentions.py:129 prune, mud/aqi/mind/intentions.py:150 add | internal |
| 116 | `_cos_dup` | `(a, b)` | — | mud/aqi/core/store.py:83 embed | mud/aqi/mind/intentions.py:150 add | internal |
| 129 | `prune` | `(keep)` | — | mud/aqi/mind/intentions.py:43 _active_rows, mud/aqi/mind/intentions.py:101 _similar, mud/aqi/mind/intentions.py:71 _upsert | mud/aqi2/tests/test_commitments_store.py:35 test_prune_does_not_forget_promises, mud/reflect3.py:156 main | prod |
| 150 | `add` | `(goal, why, next_step, ttl, source, kind)` | — | mud/aqi/mind/intentions.py:27 _rows, mud/aqi/mind/intentions.py:101 _similar, mud/aqi/mind/intentions.py:116 _cos_dup, mud/aqi/mind/intentions.py:71 _upsert | mud/aqi/mind/objectives.py:32 add, mud/aqi/mind/autonomy.py:35 add_intent, mud/aqi2/tests/test_commitments_store.py:35 test_prune_does_not_forget_promises, mud/aqi2/tests/test_commitments_store.py:71 test_visible_when_promise_meta_exists_even_if_kind_other, mud/aqi/social/commitments.py:71 add | prod |
| 172 | `current` | `()` | — | mud/aqi/mind/intentions.py:43 _active_rows, mud/aqi/mind/intentions.py:71 _upsert | mud/aqi/mind/appraise.py:10 _rel, mud/aqi/mind/experience.py:7 brief, mud/aqi/mind/inner.py:29 tick, mud/aqi/mind/workspace.py:96 _mud_candidates, mud/aqi/mind/utility.py:88 considerations, mud/aqi/mind/selfstate.py:124 build_view, mud/brain.py:215 _decide, mud/aqi/game/learning.py:299 learn_action_effects | prod |
| 187 | `touch` | `(iid, note, progress, next_step)` | — | mud/aqi/mind/intentions.py:43 _active_rows, mud/aqi/mind/intentions.py:71 _upsert | mud/aqi/game/reflexes.py:47 plan, mud/brain.py:215 _decide, mud/aqi/game/learning.py:299 learn_action_effects | prod |
| 206 | `stalled` | `(hours)` | — | mud/aqi/mind/intentions.py:43 _active_rows | — | test-only |
| 213 | `fail` | `(iid, reason, kind)` | — | mud/aqi/mind/intentions.py:43 _active_rows, mud/aqi/mind/intentions.py:71 _upsert | mud/aqi/social/commitments.py:160 expire_open, mud/aqi/game/learning.py:299 learn_action_effects | prod |
| 231 | `abandoned` | `()` | — | mud/aqi/mind/intentions.py:27 _rows | — | dead |
| 235 | `complete` | `(iid, note)` | — | mud/aqi/mind/intentions.py:43 _active_rows, mud/aqi/mind/intentions.py:71 _upsert | mud/aqi/mind/objectives.py:42 close, mud/aqi/mind/autonomy.py:44 close_intent, mud/aqi/mind/info.py:96 learn_bed, mud/aqi/social/commitments.py:187 close, mud/aqi/game/learning.py:299 learn_action_effects | prod |

## import

- `json`   (L7)
- `re`   (L8)
- `sys`   (L9)
- `time`   (L10)
- `uuid`   (L11)
- `aqi.core` store  (L14)
- `aqi.memory` facade  (L15)