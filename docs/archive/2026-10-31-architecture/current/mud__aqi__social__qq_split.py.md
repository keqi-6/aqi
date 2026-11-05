# mud/aqi/social/qq_split.py

> `aqi.social.qq_split` · 23 行 · 状态 live · 最后提交 2026-10-29 14:24

P2a：QQ 分段纯函数。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 16 | `split` | `(text, group)` | — | — | mud/aqi2/tests/test_qq_split.py:9 test_group_three_lines_are_three_messages, mud/aqi2/tests/test_qq_split.py:13 test_group_four_lines_merge_into_three, mud/aqi2/tests/test_qq_split.py:17 test_private_keeps_four_lines, mud/aqi2/tests/test_qq_split.py:21 test_blank_lines_are_removed, mud/aqi2/tests/test_qq_split.py:25 test_empty_is_empty, mud/aqi2/tests/test_qq_split.py:30 test_single_line_stays_one, mud/aqi2/tests/test_qq_split.py:34 test_no_empty_segments, plugins/astrbot_plugin_persona_live/main.py:580 PersonaLive.fix_period | prod |

## import

- `__future__` annotations  (L10)
- `re`   (L12)
- `typing` List  (L13)