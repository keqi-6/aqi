# aqi v2（已否决，仅作协议参考）

> **状态：已否决（2026-11-03）。** 把它当心智（DSH 会话）成本过高，且 QQ 侧从未实现。
> 当前路线见 [`../README.md`](../README.md) 与 [`../mud/REQUIREMENTS_LEDGER.md`](../mud/REQUIREMENTS_LEDGER.md) §0.1：**v1 就地重构，`mud/aqi2/` 做 CLI 身体**。
> 本目录冻结，不再扩展。保留价值：`parse.py` 的 `Frame` 保留 `raw` 这一做法（见 `parse.py:21`）。

新文件夹的边界：**不 import 旧 `aqi`/`aqi2`**。旧的 `/opt/qqbot/mud` 保持只读参考。

```
v2/
  transport.py    MUD TCP/登录/提示符，增量 GBK→UTF-8
  parse.py        look/hp/inventory 的协议事实；不做语义判断
  mud_daemon.py   常驻单身体，Unix socket /tmp/aqi_v2.sock
  aqi             客户端：mud status|perceive|act；qq 占位
  run_dsh.sh      DSH headless 包装（含 sandbox/API key）
  tests/test_parse.py
```

启动：

```bash
cd /opt/qqbot
setsid python3 v2/mud_daemon.py >/tmp/aqi_v2_daemon.log 2>&1 < /dev/null &
v2/aqi mud status
v2/aqi mud perceive
v2/aqi mud act "look"
```

DSH：

```bash
v2/run_dsh.sh --json "用 /opt/qqbot/v2/aqi mud perceive 看房间，再 act look，报告"
```

说明：

- 写命令没有旧 driver lease；v2 只有这一个 daemon，靠 `/tmp/aqi_v2.lock` 防止第二个 v2 身体。
- 旧 `cli_service` 必须先停，否则账号会互踢。
- `act` 返回 `known:false` 时表示命令已发但没读到可解析结果（例如 hp 被限速），不得当成功/可学习。
- MCP 不属于 v2；旧 MCP 文件留在 `/opt/qqbot/mud`，不再挂载。
