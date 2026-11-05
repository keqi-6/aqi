# mud/pilot_run.py

> `pilot_run` · 87 行 · 状态 entry · 最后提交 2026-10-29 02:33

事件驱动的双世界试点：群里有人说话才唤醒一次，超预算就不跑。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 15 | `_key` | `()` | — | mud/aqi/core/llmcfg.py:10 creds | mud/pilot_run.py:52 main | prod |
| 20 | `_new_qq` | `(seconds)` | — | — | mud/pilot_run.py:52 main | internal |
| 32 | `_budget_ok` | `()` | — | — | mud/pilot_run.py:52 main | prod |
| 36 | `_locked` | `()` | — | — | mud/pilot_run.py:52 main | internal |
| 52 | `main` | `(force)` | — | mud/pilot_run.py:36 _locked, mud/pilot_run.py:20 _new_qq, mud/pilot_run.py:32 _budget_ok, mud/pilot_run.py:15 _key | — | prod |

## import

- `os`   (L4)
- `sys`   (L4)
- `aqi.core.paths` MUD  (L6)
- `json`   (L7)
- `os`   (L7)
- `subprocess`   (L7)
- `sys`   (L7)
- `time`   (L7)
- `aqi.core` llmcfg  (L16)
- `fcntl`   (L37)
- `fcntl`   (L80)