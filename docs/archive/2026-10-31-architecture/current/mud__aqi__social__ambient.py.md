# mud/aqi/social/ambient.py

> `aqi.social.ambient` · 22 行 · 状态 live · 最后提交 2026-10-29 02:33

稳定背景窗口：攒够 4 条新消息整批换，不每轮重排（Estrella 的做法）。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 6 | `pick` | `(group, window, batch)` | — | mud/aqi/core/runtime.py:50 load, mud/bus.py:62 recent, mud/aqi/core/runtime.py:63 save | plugins/astrbot_plugin_persona_live/main.py:128 PersonaLive.inject | prod |

## import

- `sys`   (L2)
- `aqi.core` runtime  (L4)
- `bus`   (L10)