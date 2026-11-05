# mud/wake.py

> `wake` · 73 行 · 状态 entry · 最后提交 2026-10-30 09:47

事件唤醒：外界事件（QQ 消息 / 游戏内 tell）请求她提前醒来一轮。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 17 | `request` | `(reason, priority)` | 写唤醒请求；priority 请求不会被普通 qq/mud 请求覆盖。 | mud/wake.py:31 peek | mud/aqi2/tests/test_wake.py:8 test_request_then_consume, mud/aqi2/tests/test_wake.py:14 test_throttle_keeps_flag, mud/aqi2/tests/test_wake_priority.py:24 test_priority_uses_30s_throttle, mud/aqi2/tests/test_wake_priority.py:33 test_normal_still_uses_300s_throttle, mud/aqi2/tests/test_wake_priority.py:41 test_normal_does_not_overwrite_priority, mud/aqi/social/commitments.py:71 add, mud/aqi2/cli_service.py:109 serve, plugins/astrbot_plugin_persona_live/main.py:433 PersonaLive.record_msg | prod |
| 31 | `peek` | `()` | — | — | mud/aqi2/tests/test_wake.py:14 test_throttle_keeps_flag, mud/wake.py:17 request, mud/aqi2/tests/test_wake_priority.py:24 test_priority_uses_30s_throttle, mud/wake.py:39 consume, mud/aqi2/tests/test_wake_priority.py:41 test_normal_does_not_overwrite_priority | prod |
| 39 | `consume` | `(last_cycle_ts, now)` | 取走唤醒请求；普通 300 秒、priority 30 秒内保留并返回 False。 | mud/wake.py:31 peek | mud/aqi2/tests/test_wake.py:8 test_request_then_consume, mud/aqi2/tests/test_wake.py:14 test_throttle_keeps_flag, mud/aqi2/tests/test_wake_priority.py:24 test_priority_uses_30s_throttle, mud/aqi2/tests/test_wake_priority.py:33 test_normal_still_uses_300s_throttle | prod |

## import

- `json`   (L7)
- `os`   (L8)
- `sys`   (L9)
- `time`   (L10)