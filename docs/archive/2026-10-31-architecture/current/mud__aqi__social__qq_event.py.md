# mud/aqi/social/qq_event.py

> `aqi.social.qq_event` · 45 行 · 状态 live · 最后提交 2026-10-29 12:24

QQ 事件归一：bus 行 → 统一 Event；MUD 与心智共用同一个 view。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 8 | `normalize` | `(row)` | — | — | mud/aqi2/tests/test_qq_event.py:14 test_normalize_defaults, mud/aqi/social/qq_event.py:26 heard, mud/aqi/social/qq_event.py:33 view | internal |
| 26 | `heard` | `(rows, current, k, now)` | 给当前上下文的注意力事件；私聊不跨到 MUD。 | mud/aqi/social/qq_event.py:8 normalize, mud/aqi/mind/attention.py:12 select_events | mud/aqi2/tests/test_qq_event.py:21 test_private_not_in_mud, mud/aqi/game/refresh.py:228 social | prod |
| 33 | `view` | `(rows)` | 心智里的「别人的话」：点名/承诺进 addressed，其余进 known；私聊不跨。 | mud/aqi/social/qq_event.py:8 normalize | mud/aqi2/tests/test_qq_event.py:28 test_view_separates_addressed_and_known, mud/aqi/mind/mind.py:205 decide | prod |

## import

- `aqi.mind` attention  (L28)