# mud/aqi/core/procs.py

> `aqi.core.procs` · 30 行 · 状态 live · 最后提交 2026-10-29 12:32

进程识别：只认精确 argv，不用命令行子串。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 9 | `_argv` | `(pid)` | — | — | mud/aqi/core/procs.py:17 cli_pids | internal |
| 17 | `cli_pids` | `()` | — | mud/aqi/core/procs.py:9 _argv | mud/aqi2/tests/test_watchdog_script_path.py:11 test_pids_under_script_sys_path, mud/aqi2/tests/test_watchdog.py:25 test_procs_ignores_shell_command_text, mud/svc.py:40 find, mud/aqi/core/watchdog.py:41 _pids, healthcheck.py:57 cli_body | prod |

## import

- `os`   (L6)