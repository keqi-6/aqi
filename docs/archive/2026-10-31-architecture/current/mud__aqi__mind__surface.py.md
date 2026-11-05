# mud/aqi/mind/surface.py

> `aqi.mind.surface` · 43 行 · 状态 entry · 最后提交 2026-10-29 08:56

世界边界：QQ 是聊天室，MUD 是另一个世界。防止她把群友当成同路的人。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 8 | `asking_group_for_directions` | `(reply, latest_msg)` | — | — | mud/aqi/mind/surface.py:20 rewrite_ok, mud/aqi/mind/surface.py:34 note, mud/tests/test_core.py:334 test_surface, plugins/astrbot_plugin_persona_live/main.py:580 PersonaLive.fix_period, mud/tests/test_core.py:1173 test_surface_water | prod |
| 20 | `rewrite_ok` | `(orig, new)` | 改写结果是否可被采用：不能是规则文本、不能仍问路、不能空/过长。 | mud/aqi/mind/surface.py:8 asking_group_for_directions | mud/aqi2/tests/test_output_guard.py:12 test_rule_text_is_rejected, mud/aqi2/tests/test_output_guard.py:16 test_natural_rewrite_is_accepted, mud/aqi2/tests/test_output_guard.py:20 test_empty_is_rejected, mud/aqi2/tests/test_output_guard.py:24 test_too_long_is_rejected, mud/aqi2/tests/test_output_guard.py:28 test_still_asking_directions_is_rejected, plugins/astrbot_plugin_persona_live/main.py:580 PersonaLive.fix_period | prod |
| 34 | `note` | `(reply, latest_msg, logger)` | 只记录疑似混淆，不改写她的回复。 | mud/aqi/mind/surface.py:8 asking_group_for_directions | mud/tests/test_core.py:334 test_surface, plugins/astrbot_plugin_persona_live/main.py:580 PersonaLive.fix_period | prod |

## import

- `re`   (L2)