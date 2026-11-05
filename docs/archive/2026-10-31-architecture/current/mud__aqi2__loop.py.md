# mud/aqi2/loop.py

> `aqi2.loop` · 264 行 · 状态 entry · 最后提交 2026-10-29 03:21

P1.4 最小自主回合：observe → decide → act → judge → learn。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 35 | `Guard.__init__` | `(self, live, max_runtime, max_failures)` | — | — | — | ? |
| 42 | `Guard.budget` | `(self)` | — | mud/budget.py:174 total, mud/budget.py:166 cost | mud/aqi2/loop.py:60 Guard.stop_reason | prod |
| 51 | `Guard.note_result` | `(self, executed)` | 连续 known 失败计数；有成功/未知就清零。 | — | — | prod |
| 60 | `Guard.stop_reason` | `(self, live)` | — | mud/aqi2/loop.py:42 Guard.budget | — | internal |
| 77 | `_head` | `(cmd)` | — | — | mud/aqi2/loop.py:112 one_tick | prod |
| 81 | `observe` | `(send)` | 只跑只读观察命令；失败就停止本轮，避免拿旧状态决策。 | mud/aqi2/loop.py:100 _accepts_timeout | mud/aqi2/loop.py:112 one_tick | prod |
| 100 | `_accepts_timeout` | `(fn)` | — | — | mud/aqi2/loop.py:81 observe, mud/aqi2/loop.py:213 _send | internal |
| 108 | `current` | `()` | — | mud/aqi2/persist.py:183 current | mud/aqi2/loop.py:112 one_tick | prod |
| 112 | `one_tick` | `(dry_run, send, max_steps)` | 跑一回合。返回可 JSON 化的摘要。 | mud/aqi2/loop.py:81 observe, mud/aqi/core/runtime.py:50 load, mud/aqi2/stagnation.py:27 note, mud/aqi2/loop.py:199 _persist_world, mud/aqi/mind/drives.py:16 compute, mud/aqi2/context.py:108 build, mud/aqi/mind/mind.py:205 decide, mud/aqi2/loop.py:213 _send | mud/aqi2/tests/test_loop.py:24 test_dry_run_no_action, mud/aqi2/tests/test_loop.py:36 test_idle_no_action, mud/aqi2/tests/test_loop.py:48 test_move_follows_look_and_learns, mud/aqi2/tests/test_loop.py:73 test_ask_plan_executes_and_learns_from_no_info, mud/aqi2/loop.py:220 main | internal |
| 199 | `_persist_world` | `(world, keys)` | 只合并 loop 自己产生的键，避免覆盖 CLI 服务刚写的最新观测。 | mud/aqi/core/runtime.py:76 update | mud/aqi2/loop.py:112 one_tick | internal |
| 202 | `fn` | `(cur)` | — | — | mud/aqi2/tests/test_context_pack.py:7 _with_db, mud/aqi2/tests/test_memory_write.py:7 _with_db, mud/aqi2/tests/test_budget_split.py:9 _with_budget, mud/aqi2/tests/test_memory_facade.py:7 _with_db, mud/aqi2/tests/test_visibility_strict.py:8 _with_temp, mud/aqi2/tests/test_profile_voice.py:9 _with_bus, mud/aqi2/tests/test_qq_private_policy.py:9 _with_runtime, mud/aqi2/tests/test_fill_memory.py:10 _with | prod |
| 213 | `_send` | `(send, cmd)` | — | mud/aqi2/loop.py:100 _accepts_timeout | mud/aqi2/loop.py:112 one_tick | prod |
| 220 | `main` | `()` | — | mud/aqi2/loop.py:112 one_tick | — | prod |

## import

- `argparse`   (L9)
- `json`   (L10)
- `os`   (L11)
- `sys`   (L12)
- `time`   (L13)
- `aqi.core` runtime  (L17)
- `aqi.mind` mind  (L18)
- `aqi.mind` drives  (L18)
- `aqi2` persist  (L19)
- `aqi2` learn  (L19)
- `aqi2` context  (L19)
- `aqi2` stagnation  (L19)
- `aqi2` ask  (L20)
- `aqi2.result` judge  (L21)
- `aqi2.cli` send  (L22)
- `inspect`   (L102)
- `budget`   (L44)