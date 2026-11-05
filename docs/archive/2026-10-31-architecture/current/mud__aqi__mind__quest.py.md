# mud/aqi/mind/quest.py

> `aqi.mind.quest` · 90 行 · 状态 entry · 最后提交 2026-10-28 04:21

任务提示：jq 的输出本身就是任务，不再靠固定句式。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 14 | `_action` | `(text)` | — | — | mud/aqi/mind/quest.py:47 parse | internal |
| 34 | `ask_topics` | `(text)` | — | — | mud/aqi/mind/quest.py:47 parse, mud/aqi/game/refresh.py:161 quest | prod |
| 47 | `parse` | `(text)` | — | mud/aqi/mind/quest.py:34 ask_topics, mud/aqi/mind/quest.py:14 _action | mud/aqi2/context.py:21 _task, mud/aqi/game/refresh.py:161 quest, mud/tests/test_core.py:1254 test_quest_npc_space | prod |
| 78 | `completed` | `(prev, cur)` | 这一轮是不是刚把任务做完：前有任务、现在复命/完成。 | — | mud/aqi/game/refresh.py:161 quest | prod |

## import

- `re`   (L6)