# mud/aqi/memory/index.py

> `aqi.memory.index` · 57 行 · 状态 entry · 最后提交 2026-10-28 18:06

长期记忆的"索引"：开头只给名字+一句话，细节按需再查（airi 的做法）。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 10 | `build` | `(n)` | — | mud/aqi/core/store.py:49 _ts, mud/aqi/mind/plan.py:19 set, mud/aqi/core/runtime.py:63 save | mud/aqi2/tests/test_memory_index_time.py:10 test_build_handles_string_and_float_updated, mud/tests/test_core.py:1321 test_memory_index | prod |
| 45 | `load` | `()` | — | mud/aqi/core/runtime.py:50 load | mud/aqi/memory/index.py:52 block | prod |
| 52 | `block` | `(n)` | — | mud/aqi/memory/index.py:45 load | mud/aqi/game/refresh.py:5 context, mud/tests/test_core.py:1321 test_memory_index | prod |

## import

- `sys`   (L4)
- `time`   (L4)
- `re`   (L4)
- `aqi.core` runtime  (L6)
- `sqlite3`   (L13)
- `aqi.core` store  (L14)