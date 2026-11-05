# mud/aqi/social/reconcile.py

> `aqi.social.reconcile` · 67 行 · 状态 live · 最后提交 2026-10-29 06:01

同一会话的旧 draft + 新消息：发送前重新思考，而不是直接发旧回复。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 5 | `_ts` | `(r)` | — | — | mud/aqi/social/reconcile.py:12 pending_after | prod |
| 12 | `pending_after` | `(rows, conversation_key, trigger_id, trigger_ts)` | — | mud/aqi/social/reconcile.py:5 _ts | mud/aqi2/tests/test_reconcile.py:7 test_pending_only_same_conversation_after_trigger, mud/aqi/social/qq_delivery.py:13 reconcile | prod |
| 32 | `_line` | `(r)` | — | — | mud/aqi/social/reconcile.py:38 build_prompt | prod |
| 38 | `build_prompt` | `(draft, pending, recent)` | — | mud/aqi/social/reconcile.py:32 _line | mud/aqi2/tests/test_reconcile.py:18 test_prompt_includes_draft_and_pending, mud/aqi/social/qq_delivery.py:13 reconcile | prod |
| 63 | `choose_final` | `(raw)` | — | — | mud/aqi2/tests/test_reconcile.py:28 test_choose_final_silent, mud/aqi/social/qq_delivery.py:13 reconcile | prod |

## import

- `time`   (L2)