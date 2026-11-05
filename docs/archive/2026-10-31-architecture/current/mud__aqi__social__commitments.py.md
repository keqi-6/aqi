# mud/aqi/social/commitments.py

> `aqi.social.commitments` · 221 行 · 状态 live · 最后提交 2026-10-30 09:47

承诺记忆：她答应过什么，别忘了。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 18 | `keywords` | `(what)` | — | — | mud/aqi/social/commitments.py:31 _as_commitment, mud/aqi/social/commitments.py:71 add, mud/aqi/social/commitments.py:111 match_action, mud/aqi/social/commitments.py:123 check_message | internal |
| 23 | `_intents` | `()` | — | mud/aqi/mind/intentions.py:56 all | mud/aqi/social/commitments.py:54 load, mud/aqi/social/commitments.py:64 _find, mud/aqi/social/commitments.py:160 expire_open | internal |
| 31 | `_as_commitment` | `(it)` | — | mud/aqi/social/commitments.py:18 keywords | mud/aqi/social/commitments.py:54 load, mud/aqi/social/commitments.py:71 add, mud/aqi/social/commitments.py:160 expire_open, mud/aqi/social/commitments.py:187 close | internal |
| 54 | `load` | `()` | — | mud/aqi/social/commitments.py:31 _as_commitment, mud/aqi/social/commitments.py:23 _intents | mud/aqi2/tests/test_commitment_bridge.py:37 test_close_writes_back_bus_and_memory, mud/aqi/social/commitments.py:58 open_items, mud/aqi/social/commitments.py:71 add, mud/tests/test_core.py:493 test_commit_persist | prod |
| 58 | `open_items` | `()` | — | mud/aqi/social/commitments.py:54 load | mud/aqi2/tests/test_commitments_store.py:12 test_add_creates_promise_intention, mud/aqi2/tests/test_commitments_store.py:20 test_close_updates_intention, mud/aqi2/tests/test_commitments_store.py:35 test_prune_does_not_forget_promises, mud/aqi2/tests/test_commitments_store.py:54 test_forgotten_promise_is_not_open, mud/aqi2/tests/test_commitments_store.py:71 test_visible_when_promise_meta_exists_even_if_kind_other, mud/aqi/social/commitments.py:111 match_action, mud/aqi/social/commitments.py:123 check_message, mud/aqi/mind/selfstate.py:124 build_view | prod |
| 64 | `_find` | `(cid)` | — | mud/aqi/social/commitments.py:23 _intents | mud/aqi/social/commitments.py:187 close | prod |
| 71 | `add` | `(what, to, when, source, meta)` | — | mud/aqi/social/commitments.py:54 load, mud/aqi/mind/intentions.py:150 add, mud/aqi/social/commitments.py:18 keywords, mud/aqi/mind/intentions.py:64 save, mud/wake.py:17 request, mud/aqi/social/commitments.py:31 _as_commitment | mud/aqi2/tests/test_commitments_store.py:12 test_add_creates_promise_intention, mud/aqi2/tests/test_commitments_store.py:20 test_close_updates_intention, mud/aqi2/tests/test_commitment_bridge.py:27 test_add_stores_source_meta, mud/aqi2/tests/test_commitment_bridge.py:37 test_close_writes_back_bus_and_memory, mud/aqi2/tests/test_commitments_store.py:35 test_prune_does_not_forget_promises, mud/aqi2/tests/test_commitment_bridge.py:53 test_private_writeback_stays_private, mud/aqi2/tests/test_commitments_store.py:54 test_forgotten_promise_is_not_open, mud/aqi2/tests/test_wake_priority.py:50 test_commitment_add_requests_priority_wake | prod |
| 97 | `_verify` | `(c, evidence)` | 关键词命中后再让语义层判断：真的兑现了吗？ | mud/aqi/mind/understand.py:217 parse | mud/aqi/social/commitments.py:111 match_action, mud/aqi/social/commitments.py:123 check_message | internal |
| 111 | `match_action` | `(cmds, loc)` | 动作/地点里出现承诺关键词 → 语义确认后兑现。 | mud/aqi/social/commitments.py:58 open_items, mud/aqi/social/commitments.py:18 keywords, mud/aqi/social/commitments.py:97 _verify, mud/aqi/social/commitments.py:187 close | mud/aqi/game/progress.py:4 record_progress, mud/tests/test_core.py:506 test_commit_semantic, mud/tests/test_core.py:553 test_commit_loop | prod |
| 123 | `check_message` | `(text)` | 她在群里回的话里提到答应的事，也算兑现。 | mud/aqi/social/commitments.py:58 open_items, mud/aqi/social/commitments.py:18 keywords, mud/aqi/social/commitments.py:97 _verify, mud/aqi/social/commitments.py:187 close | plugins/astrbot_plugin_persona_live/main.py:764 PersonaLive.capture_intent | prod |
| 135 | `_emit_done` | `(c, why, source)` | — | mud/bus.py:51 push, mud/aqi/memory/facade.py:112 remember_event | mud/aqi/social/commitments.py:187 close | internal |
| 160 | `expire_open` | `(days)` | — | mud/aqi/social/commitments.py:23 _intents, mud/aqi/mind/intentions.py:64 save, mud/aqi/mind/intentions.py:213 fail, mud/aqi/social/commitments.py:31 _as_commitment, mud/aqi/social/affect.py:50 feel, mud/aqi/memory/memories.py:6 remember | — | prod |
| 187 | `close` | `(cid, why, source)` | — | mud/aqi/social/commitments.py:64 _find, mud/aqi/mind/intentions.py:64 save, mud/aqi/mind/intentions.py:235 complete, mud/aqi/social/commitments.py:31 _as_commitment, mud/aqi/social/commitments.py:135 _emit_done | mud/aqi2/tests/test_commitments_store.py:20 test_close_updates_intention, mud/aqi2/tests/test_commitment_bridge.py:37 test_close_writes_back_bus_and_memory, mud/aqi2/tests/test_commitment_bridge.py:53 test_private_writeback_stays_private, mud/aqi2/tests/test_commitment_bridge.py:64 test_old_commitment_without_meta_does_not_writeback, mud/aqi/social/commitments.py:111 match_action, mud/aqi/social/commitments.py:123 check_message, mud/tests/test_core.py:493 test_commit_persist | prod |
| 202 | `extract` | `(text, who, meta)` | — | mud/aqi/mind/understand.py:217 parse, mud/aqi/social/commitments.py:71 add | — | prod |
| 216 | `brief` | `(n)` | — | mud/aqi/social/commitments.py:58 open_items | mud/tests/test_core.py:572 test_commitments | prod |

## import

- `sys`   (L7)
- `time`   (L8)
- `aqi.memory` facade  (L9)
- `aqi.mind` intentions  (L24)
- `aqi.mind` intentions  (L78)
- `aqi.mind` intentions  (L136)
- `aqi.mind` intentions  (L163)
- `aqi.mind` intentions  (L191)
- `wake`   (L90)
- `aqi.mind` understand  (L100)
- `aqi.mind` understand  (L207)
- `bus`   (L140)
- `aqi.social` affect  (L177)
- `aqi.memory` memories  (L179)