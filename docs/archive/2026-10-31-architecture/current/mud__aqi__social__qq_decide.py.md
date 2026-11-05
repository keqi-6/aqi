# mud/aqi/social/qq_decide.py

> `aqi.social.qq_decide` · 10 行 · 状态 live · 最后提交 2026-10-29 14:42

P3b：她把“不想接”表达成完整标记时，做精确识别。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 8 | `should_skip` | `(text)` | — | — | mud/aqi2/tests/test_qq_decide.py:9 test_exact_markers_skip, mud/aqi2/tests/test_qq_decide.py:14 test_content_is_not_skip, plugins/astrbot_plugin_persona_live/main.py:580 PersonaLive.fix_period | prod |

## import

- `__future__` annotations  (L5)