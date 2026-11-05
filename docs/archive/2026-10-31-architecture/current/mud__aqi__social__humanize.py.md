# mud/aqi/social/humanize.py

> `aqi.social.humanize` · 83 行 · 状态 entry · 最后提交 2026-10-29 10:45

去 AI 味：针对群里短句聊天（不是写文章）。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 22 | `hits` | `(text)` | — | — | mud/aqi/social/humanize.py:34 score | prod |
| 34 | `score` | `(text)` | — | mud/aqi/social/humanize.py:22 hits | plugins/astrbot_plugin_persona_live/main.py:580 PersonaLive.fix_period, mud/tests/test_core.py:1637 test_humanize | prod |
| 37 | `clean` | `(text)` | 轻量后处理：不重写，只削掉最像 AI 的部分。 | — | plugins/astrbot_plugin_persona_live/main.py:580 PersonaLive.fix_period, mud/tests/test_core.py:1637 test_humanize | prod |
| 54 | `shape` | `(text, max_parts)` | 把一段回复收成“最多 2 段、无空行”的聊天形状。 | — | mud/aqi2/tests/test_output_shape.py:10 test_blank_line_collapsed, mud/aqi/social/output.py:10 prepare, mud/aqi2/tests/test_output_shape.py:15 test_three_parts_capped_to_two, mud/aqi2/tests/test_output_shape.py:20 test_single_line_unchanged, mud/aqi2/tests/test_output_shape.py:25 test_no_edge_blank_lines, mud/aqi2/tests/test_output_shape.py:31 test_private_keeps_parts, mud/aqi2/tests/test_output_shape.py:36 test_max_parts_one | prod |
| 76 | `hint` | `()` | — | — | — | prod |

## import

- `re`   (L4)