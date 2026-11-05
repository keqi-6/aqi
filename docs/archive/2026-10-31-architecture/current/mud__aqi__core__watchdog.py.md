# mud/aqi/core/watchdog.py

> `aqi.core.watchdog` · 128 行 · 状态 entry · 最后提交 2026-10-30 02:52

运维 watchdog 决策：只在“真的坏了且没人驱动”时做有界恢复。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 16 | `decide` | `(now, fails, last_restart_ts, restarts, brain_running, pids)` | — | — | mud/aqi2/tests/test_watchdog.py:7 test_needs_two_consecutive_failures, mud/aqi2/tests/test_watchdog.py:11 test_no_restart_while_brain_running, mud/aqi2/tests/test_watchdog.py:15 test_start_if_no_pid_restart_if_one, mud/aqi2/tests/test_watchdog.py:20 test_cooldown_and_hourly_cap, mud/aqi2/tests/test_watchdog.py:34 test_start_ignores_cooldown, mud/aqi2/tests/test_watchdog.py:38 test_more_than_one_pid_never_auto, mud/aqi/core/watchdog.py:60 main | prod |
| 33 | `_mud_path` | `()` | watchdog.sh 以脚本方式运行时 sys.path[0] 是 aqi/core；这里显式回到 mud。 | — | mud/aqi/core/watchdog.py:41 _pids | internal |
| 41 | `_pids` | `()` | — | mud/aqi/core/watchdog.py:33 _mud_path, mud/aqi/core/procs.py:17 cli_pids | mud/aqi/core/watchdog.py:60 main | internal |
| 52 | `_brain_running` | `()` | — | — | mud/aqi/core/watchdog.py:60 main | internal |
| 60 | `main` | `()` | — | mud/aqi/core/watchdog.py:41 _pids, mud/aqi/core/watchdog.py:52 _brain_running, mud/aqi/core/watchdog.py:16 decide | — | prod |

## import

- `json`   (L8)
- `os`   (L8)
- `subprocess`   (L8)
- `sys`   (L8)
- `time`   (L8)
- `fcntl`   (L119)
- `aqi.core` procs  (L46)