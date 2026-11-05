# mud/aqi/core/runtime.py

> `aqi.core.runtime` · 94 行 · 状态 entry · 最后提交 2026-10-29 11:50

运行态文件服务：world/state/map/affect 等实时状态统一读写。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 47 | `path` | `(name)` | — | — | mud/aqi/core/runtime.py:50 load, mud/aqi/core/runtime.py:63 save, mud/aqi/core/runtime.py:76 update, mud/tests/test_core.py:324 test_runtime_atomic | prod |
| 50 | `load` | `(name, default)` | — | mud/aqi/core/runtime.py:47 path | mud/aqi/social/ambient.py:6 pick, mud/aqi/game/observer.py:9 Observer.observe, mud/aqi/mind/inner.py:10 load, mud/aqi/mind/learn_cmd.py:11 load, mud/aqi/mind/progress.py:11 _load, mud/aqi/social/group_memory.py:10 all_blocks, mud/group_sim.py:6 simulate, mud/aqi/mind/jqexp.py:12 load | prod |
| 57 | `_write_unlocked` | `(p, obj)` | — | — | mud/aqi/core/runtime.py:63 save, mud/aqi/core/runtime.py:76 update | internal |
| 63 | `save` | `(name, obj)` | — | mud/aqi/core/runtime.py:47 path, mud/aqi/core/runtime.py:57 _write_unlocked | mud/aqi2/tests/test_qq_mind_mood.py:9 test_one_laugh_does_not_flip_group_mood, mud/aqi2/tests/test_selfstate_intent.py:10 test_brief_shows_current_intent, mud/aqi/mind/learn_cmd.py:12 save, mud/aqi/mind/progress.py:12 _save, mud/group_sim.py:6 simulate, mud/aqi/mind/jqexp.py:15 save, mud/aqi/social/people.py:15 _save, mud/aqi/body/containers.py:16 save | prod |
| 76 | `update` | `(name, fn, default)` | 读-改-写在同一把文件锁内完成；避免两个写者互相覆盖。 | mud/aqi/core/runtime.py:47 path, mud/aqi/core/runtime.py:50 load, mud/aqi2/loop.py:202 fn, mud/aqi/core/runtime.py:57 _write_unlocked | mud/brain.py:101 _save_world, mud/spontaneous.py:64 main, mud/aqi2/loop.py:199 _persist_world, mud/aqi2/persist.py:191 record | prod |

## import

- `os`   (L5)
- `sys`   (L5)
- `os`   (L7)
- `sys`   (L7)
- `aqi.core.paths` MUD  (L9)
- `fcntl`   (L10)
- `json`   (L10)
- `os`   (L10)
- `tempfile`   (L10)