# mud/aqi/mind/understand.py

> `aqi.mind.understand` · 250 行 · 状态 live · 最后提交 2026-10-30 04:50

语义理解层：格式用规则，含义交给模型。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 94 | `_bool` | `(v)` | — | — | mud/aqi/mind/understand.py:98 _norm | internal |
| 98 | `_norm` | `(kind, out)` | — | mud/aqi/mind/understand.py:94 _bool, mud/aqi2/ask.py:38 _clean | mud/aqi/mind/understand.py:217 parse | prod |
| 180 | `_context` | `(state, world)` | — | mud/aqi/world/map.py:24 load | mud/aqi/mind/understand.py:217 parse | internal |
| 195 | `_cache_get` | `(kind, raw)` | — | mud/aqi/core/runtime.py:50 load | mud/aqi/mind/understand.py:217 parse | internal |
| 205 | `_cache_put` | `(kind, raw, out)` | — | mud/aqi/core/runtime.py:50 load, mud/aqi/core/runtime.py:63 save | mud/aqi/mind/understand.py:217 parse | internal |
| 217 | `parse` | `(kind, raw, state, world, timeout)` | — | mud/aqi/mind/understand.py:195 _cache_get, mud/aqi/mind/understand.py:98 _norm, mud/aqi/mind/understand.py:205 _cache_put, mud/aqi/core/llmcfg.py:10 creds, mud/aqi/mind/understand.py:180 _context, mud/aqi/core/llmcfg.py:57 ask_system | mud/aqi/mind/worldguard.py:4 boundary_check, mud/aqi/mind/learn_cmd.py:20 record, mud/aqi/mind/place_sense.py:19 sense, mud/aqi/social/mindreading.py:27 read, mud/aqi/game/context_learning.py:4 learn_context, mud/aqi/mind/guidance.py:85 parse_hint, mud/aqi/social/commitments.py:97 _verify, mud/aqi/game/action_runner.py:55 run_commands | prod |

## import

- `sys`   (L5)
- `json`   (L5)
- `re`   (L5)
- `aqi.core` llmcfg  (L7)
- `json`   (L182)
- `aqi.core.paths` MUD  (L183)
- `aqi.world` map  (L184)
- `aqi.core` runtime  (L197)
- `hashlib`   (L198)
- `aqi.core` runtime  (L207)
- `hashlib`   (L208)
- `time`   (L208)