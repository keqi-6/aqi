# mud/aqi/social/qq_delivery.py

> `aqi.social.qq_delivery` · 72 行 · 状态 live · 最后提交 2026-10-30 03:45

QQ 投递前唯一入口：policy → route → mark。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 13 | `reconcile` | `(text, key, trigger, event, lock, timeout)` | §143：发送前短暂等待同会话新消息；有 pending 才重写，否则原文返回。 | mud/bus.py:62 recent, mud/aqi/social/reconcile.py:12 pending_after, mud/aqi/social/reconcile.py:38 build_prompt, mud/aqi/social/reconcile.py:63 choose_final | mud/aqi2/tests/test_qq_delivery.py:56 test_reconcile_no_pending_returns_original, plugins/astrbot_plugin_persona_live/main.py:580 PersonaLive.fix_period | prod |
| 54 | `prepare` | `(text, group_id, peer_id, private, event_id, private_refs)` | — | mud/aqi/social/qq_policy.py:11 chat_key, mud/aqi/social/qq_policy.py:27 allow, mud/aqi/core/router.py:8 route, mud/aqi/social/qq_policy.py:57 mark_reply | mud/aqi2/tests/test_qq_delivery.py:9 test_private_reply_ok_and_marks, mud/aqi2/tests/test_qq_delivery.py:16 test_policy_block_drops, mud/aqi2/tests/test_qq_delivery.py:26 test_route_mismatch_drops, mud/aqi2/tests/test_qq_delivery.py:33 test_group_does_not_mark_here_private_does, plugins/astrbot_plugin_persona_live/main.py:580 PersonaLive.fix_period | prod |

## import

- `asyncio`   (L6)
- `aqi.core.envelope` Envelope  (L8)
- `aqi.core.router` route  (L9)
- `aqi.social` qq_policy  (L10)
- `bus`   (L16)
- `aqi.social` reconcile  (L17)
- `aqi.core` llmcfg  (L18)