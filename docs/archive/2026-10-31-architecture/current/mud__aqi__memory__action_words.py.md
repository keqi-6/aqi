# mud/aqi/memory/action_words.py

> `aqi.memory.action_words` · 22 行 · 状态 live · 最后提交 2026-10-27 11:27

中文动作词 → 游戏命令的映射（她检索技能时用，避免中英对不上）。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 16 | `expand` | `(text)` | 把中文思路扩成可能的命令关键词。 | mud/aqi/mind/plan.py:19 set | mud/aqi/memory/skills.py:62 retrieve, mud/tests/test_core.py:1891 test_action_words | prod |

## import
