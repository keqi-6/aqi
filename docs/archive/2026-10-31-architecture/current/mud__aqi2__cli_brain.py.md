# mud/aqi2/cli_brain.py

> `aqi2.cli_brain` · 105 行 · 状态 entry · 最后提交 2026-10-30 03:23

P3 入口：现有 brain.main + CLI Body adapter。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 20 | `_snapshot` | `()` | — | mud/budget.py:174 total, mud/budget.py:85 game_cost | mud/aqi2/cli_brain.py:74 run | prod |
| 29 | `_record_batch` | `(before, after, steps, rc)` | — | — | mud/aqi2/tests/test_budget_round.py:7 test_record_batch, mud/aqi2/cli_brain.py:74 run | internal |
| 43 | `_service_ok` | `()` | 单身体 preflight：必须真的回房间，空 raw/半截 raw 不算可用。 | mud/aqi2/cli.py:23 alive | mud/aqi2/cli_brain.py:74 run | internal |
| 56 | `_budget_ok` | `()` | 批处理前的预算门禁；预算不可读时放行，读得到就严格。 | mud/budget.py:174 total, mud/budget.py:85 game_cost | mud/aqi2/tests/test_budget_split.py:17 test_chat_over_total_does_not_block_mud, mud/aqi2/tests/test_budget_split.py:28 test_game_over_cap_blocks, mud/aqi2/cli_brain.py:74 run | prod |
| 74 | `run` | `(steps)` | — | mud/aqi2/cli_brain.py:56 _budget_ok, mud/aqi/core/driver.py:48 acquire, mud/aqi2/cli_brain.py:43 _service_ok, mud/aqi2/cli_brain.py:20 _snapshot, mud/brain.py:416 main, mud/aqi2/cli_brain.py:29 _record_batch | mud/aqi2/tests/test_cli_brain_budget.py:7 test_budget_guard_blocks, mud/aqi2/tests/test_cli_brain_service.py:11 test_service_gate_blocks, mud/aqi2/tests/test_cli_body.py:58 test_runner_refuses_when_driver_busy, mud/aqi2/cli_brain.py:97 main, mud/aqi2/tests/test_cli_body.py:99 test_runner_injects_body | prod |
| 97 | `main` | `()` | — | mud/aqi2/cli_brain.py:74 run | — | prod |

## import

- `argparse`   (L5)
- `os`   (L6)
- `sys`   (L7)
- `aqi.core` driver  (L11)
- `brain`   (L12)
- `aqi2.cli_body` CLIBody  (L13)
- `budget`   (L22)
- `json`   (L31)
- `time`   (L31)
- `aqi2` cli  (L46)
- `budget`   (L63)