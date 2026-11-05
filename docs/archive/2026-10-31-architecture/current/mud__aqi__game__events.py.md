# mud/aqi/game/events.py

> `aqi.game.events` · 35 行 · 状态 live · 最后提交 2026-10-30 04:30

动作后的事件发布：总线、工作区、情景记忆。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 3 | `publish_action` | `(world, ok, what, cmds, loc, allout)` | — | mud/bus.py:51 push, mud/aqi/mind/workspace.py:67 offer | mud/brain.py:256 _record | prod |
| 15 | `remember_results` | `(world, results, loc)` | 逐命令写情景；旧 publish_action 的整轮聚合写退役，避免双写。 | mud/aqi/memory/facade.py:119 remember_action | mud/aqi2/tests/test_per_command_loc.py:25 test_remember_results_uses_each_command_loc, mud/aqi2/tests/test_memory_write.py:31 test_remember_results_writes_each, mud/brain.py:256 _record | prod |

## import

- `aqi.memory` facade  (L2)
- `bus`   (L5)
- `aqi.mind` workspace  (L11)