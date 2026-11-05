# mud/aqi/mind/card.py

> `aqi.mind.card` · 216 行 · 状态 entry · 最后提交 2026-10-29 12:15

角色卡：她的“现在是什么样的人”——统一存 store（ns=self）。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 37 | `_rows` | `(kind)` | — | mud/aqi/core/store.py:29 _conn | mud/aqi/mind/card.py:61 load, mud/aqi/mind/card.py:103 _sync_kind | prod |
| 46 | `_invalidate` | `()` | — | — | mud/aqi/mind/card.py:92 save, mud/aqi/mind/card.py:103 _sync_kind, mud/aqi/mind/card.py:173 merge_delta | prod |
| 50 | `_put` | `(kind, key, meta)` | — | mud/aqi/core/store.py:29 _conn, mud/aqi/core/store.py:184 set_meta, mud/aqi/memory/facade.py:74 put | mud/aqi/mind/card.py:92 save, mud/aqi/mind/card.py:103 _sync_kind, mud/aqi/mind/card.py:173 merge_delta | prod |
| 61 | `load` | `()` | — | mud/aqi/mind/card.py:37 _rows | mud/aqi2/tests/test_card_traits.py:9 test_set_traits_replaces_and_dedupes, mud/aqi2/tests/test_card_store.py:11 test_set_traits_writes_and_reads_back, mud/aqi2/tests/test_card_traits.py:14 test_set_traits_caps_at_eight, mud/aqi2/tests/test_card_store.py:20 test_add_and_cap, mud/aqi2/tests/test_persona.py:23 test_sync_state_projects_card_traits, mud/aqi2/tests/test_card_store.py:26 test_core_and_chapter_roundtrip, mud/aqi/mind/card.py:92 save, mud/reflect3.py:65 gather | prod |
| 92 | `save` | `(d)` | — | mud/aqi/mind/card.py:50 _put, mud/aqi/mind/card.py:103 _sync_kind, mud/aqi/mind/card.py:46 _invalidate, mud/aqi/mind/card.py:61 load | mud/aqi2/tests/test_card_store.py:26 test_core_and_chapter_roundtrip, mud/tests/test_core.py:1039 test_explore, mud/tests/test_core.py:1082 test_card | prod |
| 103 | `_sync_kind` | `(kind, arr)` | — | mud/aqi/core/store.py:29 _conn, mud/aqi/mind/card.py:37 _rows, mud/aqi/memory/facade.py:61 invalidate, mud/aqi/mind/card.py:50 _put, mud/aqi/mind/card.py:46 _invalidate | mud/aqi/mind/card.py:92 save, mud/aqi/mind/card.py:118 add, mud/aqi/mind/card.py:131 set_traits | internal |
| 118 | `add` | `(kind, text, cap)` | — | mud/aqi/mind/card.py:61 load, mud/aqi/mind/card.py:103 _sync_kind | mud/aqi2/tests/test_card_store.py:20 test_add_and_cap, mud/aqi2/tests/test_persona.py:23 test_sync_state_projects_card_traits, mud/aqi2/tests/test_persona.py:34 test_persona_view_has_single_core_and_delta, mud/reflect3.py:156 main, mud/aqi/mind/card.py:173 merge_delta | prod |
| 131 | `set_traits` | `(items, cap)` | — | mud/aqi/mind/card.py:103 _sync_kind | mud/aqi2/tests/test_card_traits.py:9 test_set_traits_replaces_and_dedupes, mud/aqi2/tests/test_card_store.py:11 test_set_traits_writes_and_reads_back, mud/aqi2/tests/test_card_traits.py:14 test_set_traits_caps_at_eight, mud/reflect3.py:156 main | prod |
| 135 | `summary` | `(n)` | — | mud/aqi/mind/card.py:61 load | mud/aqi/social/qq_context.py:109 card_view, mud/aqi/mind/context.py:117 _b_card, mud/aqi/mind/card.py:188 persona, mud/tests/test_core.py:1082 test_card | prod |
| 161 | `weights` | `()` | — | mud/aqi/mind/card.py:61 load | mud/aqi/mind/utility.py:257 _weights, mud/tests/test_core.py:1039 test_explore | prod |
| 173 | `merge_delta` | `(delta)` | — | mud/aqi/mind/card.py:61 load, mud/aqi/mind/card.py:118 add, mud/aqi/mind/card.py:50 _put, mud/aqi/mind/card.py:46 _invalidate | mud/reflect3.py:156 main, mud/tests/test_core.py:1082 test_card | prod |
| 188 | `persona` | `()` | — | mud/aqi/mind/card.py:61 load, mud/aqi/mind/card.py:135 summary | mud/aqi2/tests/test_persona.py:34 test_persona_view_has_single_core_and_delta | test-only |
| 196 | `sync_state` | `()` | — | mud/aqi/mind/card.py:61 load, mud/aqi/core/runtime.py:50 load, mud/aqi/core/runtime.py:63 save | mud/aqi2/tests/test_persona.py:23 test_sync_state_projects_card_traits, mud/reflect3.py:156 main | prod |
| 207 | `register` | `(surface)` | — | — | mud/spontaneous.py:33 _voice, mud/aqi/social/qq_context.py:109 card_view, mud/aqi/mind/context.py:151 _b_reg, mud/tests/test_core.py:1076 test_registers | prod |
| 211 | `examples` | `()` | — | — | mud/aqi/social/style.py:21 block, mud/spontaneous.py:33 _voice, mud/aqi/social/qq_context.py:109 card_view, mud/aqi/mind/context.py:151 _b_reg | prod |

## import

- `json`   (L7)
- `sys`   (L8)
- `time`   (L9)
- `aqi.core` store  (L12)
- `aqi.memory` facade  (L13)
- `aqi.core` runtime  (L198)