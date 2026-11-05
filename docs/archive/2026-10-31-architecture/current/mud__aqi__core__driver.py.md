# mud/aqi/core/driver.py

> `aqi.core.driver` · 83 行 · 状态 live · 最后提交 2026-10-29 11:50

单驱动者租约：同一时刻只允许一个进程写 world / 驱动 MUD。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 16 | `Lease.__init__` | `(self, fd, path, token)` | — | — | — | ? |
| 21 | `Lease.release` | `(self)` | — | mud/aqi/core/driver.py:69 current_token | mud/aqi/core/driver.py:43 Lease.__exit__ | prod |
| 40 | `Lease.__enter__` | `(self)` | — | — | — | ? |
| 43 | `Lease.__exit__` | `(self)` | — | mud/aqi/core/driver.py:21 Lease.release | — | ? |
| 48 | `acquire` | `(path)` | — | — | mud/aqi2/tests/test_driver.py:7 test_one_lease_only, mud/aqi2/tests/test_driver_token.py:13 test_token_lifecycle, mud/aqi2/tests/test_cli_body.py:58 test_runner_refuses_when_driver_busy, mud/aqi2/cli_brain.py:74 run, mud/aqi/core/driver.py:77 held, mud/aqi2/tests/test_cli_body.py:75 test_service_driver_busy_helper | prod |
| 69 | `current_token` | `(path)` | 当前租约 token；没有租约时返回空串。 | — | mud/aqi2/tests/test_driver_token.py:13 test_token_lifecycle, mud/aqi/core/driver.py:21 Lease.release, mud/aqi2/tests/test_cli_body.py:75 test_service_driver_busy_helper, mud/aqi2/cli_service.py:88 _driver_reject | prod |
| 77 | `held` | `(path)` | 当前是否有别的进程持锁；probe 自己拿到就立即释放。 | mud/aqi/core/driver.py:48 acquire | mud/aqi2/tests/test_driver.py:7 test_one_lease_only, mud/aqi2/tests/test_driver_token.py:13 test_token_lifecycle, mud/aqi2/cli_service.py:88 _driver_reject, mud/spontaneous.py:64 main | prod |

## import

- `fcntl`   (L7)
- `os`   (L8)
- `uuid`   (L9)