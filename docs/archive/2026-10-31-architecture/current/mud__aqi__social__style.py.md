# mud/aqi/social/style.py

> `aqi.social.style` · 29 行 · 状态 live · 最后提交 2026-10-28 17:40

风格锚点：从她自己说过的话里取 2-3 条，作为她"说话的样子"。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 4 | `recent_own` | `(n)` | — | mud/bus.py:62 recent | mud/aqi/social/style.py:21 block, mud/aqi2/tests/test_profile_voice.py:21 test_private_out_not_used_as_group_style | internal |
| 21 | `block` | `(n)` | — | mud/aqi/social/style.py:4 recent_own, mud/aqi/mind/card.py:211 examples | mud/aqi/social/qq_context.py:119 style_view, plugins/astrbot_plugin_persona_live/main.py:580 PersonaLive.fix_period | prod |

## import

- `re`   (L2)
- `bus`   (L6)
- `aqi.mind` card  (L26)