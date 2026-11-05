# mud/aqi2/cli_service.py

> `aqi2.cli_service` · 200 行 · 状态 entry · 最后提交 2026-10-29 11:50

常驻 CLI 服务：DSH/本地通过 Unix socket 直接发 MUD 命令。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 14 | `hp_guard` | `(cmd, last_hp_at, now)` | 单身体层做全局 hp 节流：多个客户端共用同一 TCP 身体。 | — | mud/aqi2/tests/test_cli_service_hp_guard.py:7 test_hp_guard_global, mud/aqi2/cli_service.py:109 serve | internal |
| 28 | `acquire_lock` | `(path)` | 进程生命周期锁：拿不到就说明已有身体，返回 None。 | — | mud/aqi2/tests/test_cli_service_lock.py:7 test_second_instance_cannot_lock, mud/aqi2/cli_service.py:109 serve | internal |
| 42 | `release_lock` | `(fd)` | — | — | mud/aqi2/tests/test_cli_service_lock.py:7 test_second_instance_cannot_lock, mud/aqi2/cli_service.py:109 serve | internal |
| 55 | `_persist_requested` | `(req)` | — | — | mud/aqi2/tests/test_cli_parse_switch.py:30 test_persist_requires_parse, mud/aqi2/tests/test_cli_body.py:52 test_cli_service_persist_flag | test-only |
| 59 | `_parse_requested` | `(req)` | — | — | mud/aqi2/tests/test_cli_parse_switch.py:9 test_parse_requested_default_true, mud/aqi2/cli_service.py:109 serve | internal |
| 63 | `_effective_persist` | `(req)` | P1：服务只做传输；world 只由 brain/reducer 写，任何客户端都不再持久化。 | — | mud/aqi2/tests/test_single_world_writer.py:16 test_service_ignores_persist_request, mud/aqi2/tests/test_cli_parse_switch.py:30 test_persist_requires_parse | test-only |
| 74 | `_should_wake` | `(raw)` | 传输层事件：有人对她说话/动手 → 请求提前醒一轮（只认格式，不判语义）。 | — | mud/aqi2/tests/test_cli_wake.py:8 test_tell_requests_wake, mud/aqi2/tests/test_cli_wake.py:12 test_attack_requests_wake, mud/aqi2/tests/test_cli_wake.py:16 test_look_does_not_wake, mud/aqi2/cli_service.py:109 serve | internal |
| 80 | `_disconnect_response` | `(cli, cmd, err)` | 断线是显式状态，不是空 raw；写命令结果未知，不重放。 | — | mud/aqi2/tests/test_cli_service_disconnect.py:13 test_disconnect_response_is_explicit, mud/aqi2/cli_service.py:109 serve | internal |
| 88 | `_driver_reject` | `(req)` | 单驱动 + token：写命令必须由当前 lease 持有者发；读命令放行。 | mud/aqi2/catalog.py:72 is_readonly, mud/aqi/core/driver.py:77 held, mud/aqi/core/driver.py:69 current_token | mud/aqi2/tests/test_cli_body.py:75 test_service_driver_busy_helper, mud/aqi2/cli_service.py:106 _driver_busy, mud/aqi2/cli_service.py:109 serve | internal |
| 106 | `_driver_busy` | `(req)` | — | mud/aqi2/cli_service.py:88 _driver_reject | mud/aqi2/tests/test_cli_body.py:75 test_service_driver_busy_helper | test-only |
| 109 | `serve` | `(sock_path)` | — | mud/aqi2/cli_service.py:28 acquire_lock, mud/aqi2/cli_service.py:88 _driver_reject, mud/aqi2/cli_service.py:14 hp_guard, mud/aqi2/cli_service.py:59 _parse_requested, mud/aqi2/cli_service.py:80 _disconnect_response, mud/aqi2/cli_service.py:74 _should_wake, mud/wake.py:17 request, mud/aqi/core/envelope.py:40 parse | mud/aqi2/cli_service.py:193 main | internal |
| 193 | `main` | `()` | — | mud/aqi2/cli_service.py:109 serve | — | prod |

## import

- `argparse`   (L2)
- `fcntl`   (L2)
- `json`   (L2)
- `os`   (L2)
- `socket`   (L2)
- `sys`   (L2)
- `time`   (L2)
- `aqi2.transport` MudCLI  (L4)
- `aqi2.transport` BodyDisconnected  (L4)
- `aqi2.observe` parse  (L5)
- `aqi2` catalog  (L6)
- `aqi.core` driver  (L7)
- `wake`   (L162)