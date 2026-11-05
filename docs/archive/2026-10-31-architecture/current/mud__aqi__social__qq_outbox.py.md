# mud/aqi/social/qq_outbox.py

> `aqi.social.qq_outbox` · 21 行 · 状态 live · 最后提交 2026-10-29 14:31

P2c：QQ 分段投递的纯 outbox。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 13 | `deliver` | `(segments, send)` | — | — | mud/aqi2/tests/test_qq_outbox.py:9 test_delivers_in_order_and_skips_blank, mud/aqi2/tests/test_qq_outbox.py:18 test_empty_does_not_call_send, plugins/astrbot_plugin_persona_live/main.py:545 PersonaLive._send_group_segments | prod |

## import

- `__future__` annotations  (L6)
- `typing` Awaitable  (L8)
- `typing` Callable  (L8)
- `typing` Iterable  (L8)
- `typing` List  (L8)