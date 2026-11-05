# plugins/astrbot_plugin_timeaware/main.py

> `plugins.astrbot_plugin_timeaware.main` · 70 行 · 状态 entry · 最后提交 2026-10-27 03:30

时间与作息感知：把当前时间/时段/当日心情注入 system prompt。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 24 | `period_of` | `(hour)` | — | — | plugins/astrbot_plugin_timeaware/main.py:53 TimeAwarePlugin.inject_time | internal |
| 43 | `TimeAwarePlugin.__init__` | `(self, context, config)` | — | — | — | ? |
| 53 | `TimeAwarePlugin.inject_time` | `(self, event, req)` | — | plugins/astrbot_plugin_timeaware/main.py:24 period_of | — | hook |

## import

- `hashlib`   (L3)
- `datetime` datetime  (L4)
- `zoneinfo` ZoneInfo  (L5)
- `astrbot.api` logger  (L7)
- `astrbot.api.event` AstrMessageEvent  (L8)
- `astrbot.api.event` filter  (L8)
- `astrbot.api.provider` ProviderRequest  (L9)
- `astrbot.api.star` Context  (L10)
- `astrbot.api.star` Star  (L10)