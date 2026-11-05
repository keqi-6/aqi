# mud/aqi/core/worlds.py

> `aqi.core.worlds` · 90 行 · 状态 live · 最后提交 2026-10-28 07:29

她的世界模型：同一个"她"，两个不连通的空间。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 25 | `source_label` | `(surface, kind)` | 任何一段上下文都标来源：她据此判断"这是我经历的，还是听说的"。 | — | mud/tests/test_core.py:1705 test_worlds_provenance | test-only |
| 33 | `provenance_note` | `(kind)` | — | — | mud/tests/test_core.py:1705 test_worlds_provenance | test-only |
| 41 | `context` | `(surface)` | 注入给决策/聊天用的世界模型段。 | — | mud/probe_worlds.py:15 main, mud/aqi/core/worlds.py:87 context_with_body, mud/aqi/mind/mind.py:205 decide, mud/tests/test_core.py:1643 test_persona_sections, mud/tests/test_core.py:1884 test_worlds | prod |
| 63 | `world_of_action` | `(action)` | 动作属于哪个世界；只认命令动词，不做语义猜测。 | — | mud/aqi/mind/worldguard.py:4 boundary_check, mud/aqi/core/worlds.py:72 can | prod |
| 72 | `can` | `(action, surface)` | — | mud/aqi/core/worlds.py:63 world_of_action | mud/tests/test_core.py:1872 test_world_ask, mud/tests/test_core.py:1877 test_world_action | test-only |
| 78 | `describe` | `(surface, body)` | — | — | mud/aqi/core/worlds.py:87 context_with_body, mud/tests/test_core.py:1877 test_world_action | prod |
| 87 | `context_with_body` | `(surface, body)` | — | mud/aqi/core/worlds.py:78 describe, mud/aqi/core/worlds.py:41 context | plugins/astrbot_plugin_persona_live/main.py:128 PersonaLive.inject | prod |

## import
