# mud/svc.py

> `svc` · 224 行 · 状态 entry · 最后提交 2026-10-30 09:25

进程管理：按 /proc 精确匹配，不靠 pkill -f（它会把调用者自己也算进去）。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 28 | `procs` | `()` | — | — | mud/svc.py:40 find | prod |
| 40 | `find` | `(name)` | — | mud/aqi/core/procs.py:17 cli_pids, mud/svc.py:28 procs | mud/svc.py:57 status, mud/svc.py:63 stop, mud/svc.py:70 _wait_gone, mud/svc.py:170 start | prod |
| 57 | `status` | `(name)` | — | mud/svc.py:40 find | mud/svc.py:85 health | prod |
| 63 | `stop` | `(name)` | — | mud/svc.py:40 find | mud/svc.py:170 start | prod |
| 70 | `_wait_gone` | `(name, timeout)` | SIGTERM 后确认进程真的退出；不退就按精确 PID SIGKILL，避免双身体。 | mud/svc.py:40 find | mud/svc.py:170 start | internal |
| 85 | `health` | `()` | — | mud/svc.py:57 status | — | prod |
| 109 | `log_path` | `(name)` | 每个服务的子进程输出落盘：崩溃时留下 traceback，不再 DEVNULL。 | — | mud/aqi2/tests/test_svc_log.py:11 test_log_path, healthcheck.py:94 svc_last_error, healthcheck.py:109 svc_start_age, mud/svc.py:170 start | prod |
| 114 | `start_marker` | `(name)` | — | — | mud/aqi2/tests/test_svc_log.py:17 test_start_marker_has_time_and_name, mud/svc.py:170 start | internal |
| 118 | `start_age` | `(path, now)` | 日志里最后一次启动距今多少秒；没有启动行返回 None。 | — | mud/aqi2/tests/test_svc_log.py:23 test_start_age_from_log, healthcheck.py:109 svc_start_age, mud/svc.py:170 start | prod |
| 137 | `last_error` | `(path, n)` | 日志里最后一条异常/断线原因；没有就空。 | — | mud/aqi2/tests/test_svc_log.py:36 test_last_error_traceback, mud/aqi2/tests/test_svc_log.py:48 test_last_error_plain_error, mud/aqi2/tests/test_svc_log.py:57 test_last_error_empty, healthcheck.py:94 svc_last_error | prod |
| 158 | `cli_state` | `(pids, alive, start_age_s)` | CLI 决策纯函数：0→start；1 且身体死→restart；启动中/活着→不动；>1→人工。 | — | mud/aqi2/tests/test_svc_cli_start.py:7 test_no_pid_start, mud/aqi2/tests/test_svc_cli_start.py:11 test_body_dead_restart, mud/aqi2/tests/test_svc_cli_start.py:15 test_body_alive_running, mud/aqi2/tests/test_svc_cli_start.py:19 test_booting_is_left_alone, mud/aqi2/tests/test_svc_cli_start.py:23 test_two_bodies_manual, mud/svc.py:170 start | internal |
| 170 | `start` | `(name)` | — | mud/svc.py:40 find, mud/aqi2/cli.py:23 alive, mud/svc.py:109 log_path, mud/svc.py:158 cli_state, mud/svc.py:118 start_age, mud/svc.py:63 stop, mud/svc.py:70 _wait_gone, mud/svc.py:114 start_marker | mud/aqi2/tests/test_svc_start_guard.py:29 test_start_existing_service_is_noop, mud/aqi2/tests/test_svc_start_guard.py:38 test_start_absent_service_spawns_once | prod |

## import

- `os`   (L4)
- `sys`   (L4)
- `aqi.core.paths` ROOT  (L12)
- `aqi.core.paths` MUD  (L12)
- `os`   (L13)
- `signal`   (L13)
- `subprocess`   (L13)
- `sys`   (L13)
- `time`   (L13)
- `time`   (L8)
- `json`   (L86)
- `os`   (L86)
- `time`   (L86)
- `urllib.request`   (L86)
- `re`   (L120)
- `re`   (L139)
- `aqi.core` procs  (L43)
- `aqi2` cli  (L176)