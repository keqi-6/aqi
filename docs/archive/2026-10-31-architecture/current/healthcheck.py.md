# healthcheck.py

> `healthcheck` · 220 行 · 状态 entry · 最后提交 2026-10-30 09:15

一键体检：进程、端口、登录态、模型、磁盘；异常时告警到 QQ。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 15 | `sh` | `(cmd)` | — | — | — | prod |
| 19 | `port` | `(p)` | — | — | — | prod |
| 24 | `napcat_login` | `()` | — | — | — | prod |
| 37 | `model_ok` | `()` | — | — | — | internal |
| 48 | `last_err` | `(path, n)` | — | — | — | internal |
| 57 | `cli_body` | `()` | CLI 身体：进程唯一 + 真回房间，才叫活着。 | mud/aqi/core/procs.py:17 cli_pids, mud/aqi2/cli.py:23 alive | — | internal |
| 74 | `daemon_uptime_s` | `()` | — | — | — | internal |
| 81 | `mud_heartbeat` | `(max_age)` | daemon 是否“最近一轮真的成功”；不再拿心跳/日志 mtime 冒充。 | mud/aqi/core/presence.py:28 cycle_state | — | internal |
| 94 | `svc_last_error` | `(name)` | CLI 子进程日志里的最后原因；读不到就空。 | mud/svc.py:137 last_error, mud/svc.py:109 log_path | — | internal |
| 109 | `svc_start_age` | `(name)` | — | mud/svc.py:118 start_age, mud/svc.py:109 log_path | — | internal |
| 132 | `log_age` | `(path)` | — | — | — | internal |

## import

- `os`   (L2)
- `time`   (L2)
- `json`   (L6)
- `os`   (L6)
- `socket`   (L6)
- `subprocess`   (L6)
- `sys`   (L6)
- `time`   (L6)
- `urllib.request`   (L6)
- `hashlib`   (L6)
- `aqi.core.presence` overall_ok  (L13)
- `aqi.core.presence` write_json  (L13)
- `sys`   (L59)
- `sys`   (L87)
- `aqi.core` presence  (L89)
- `aqi.core` presence  (L125)
- `aqi.core` procs  (L62)
- `aqi2` cli  (L67)
- `svc`   (L98)
- `svc`   (L112)