# mud/aqi/social/output.py

> `aqi.social.output` · 16 行 · 状态 live · 最后提交 2026-10-29 14:26

QQ 输出契约：所有主动/被动发言最终都经过这里。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 10 | `prepare` | `(text, group)` | — | mud/aqi/social/humanize.py:54 shape | mud/aqi2/tests/test_output_contract.py:7 test_group_three_parts_no_blank, mud/aqi2/tests/test_output_contract.py:15 test_private_keeps_parts, mud/aqi2/tests/test_output_contract.py:21 test_single_trailing_period_removed, mud/aqi2/tests/test_output_contract.py:26 test_empty_is_empty, mud/spontaneous.py:64 main, plugins/astrbot_plugin_persona_live/main.py:580 PersonaLive.fix_period | prod |

## import

- `aqi.social` humanize  (L7)