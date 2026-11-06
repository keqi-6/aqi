# DSH ↔ MUD CLI

常驻服务：`aqi2/cli_service.py`，Unix socket `/tmp/aqi2_cli.sock`。
DSH 直接调用：

```bash
python3 /opt/qqbot/mud/aqi2/cli.py look
python3 /opt/qqbot/mud/aqi2/cli.py hpbrief
python3 /opt/qqbot/mud/aqi2/cli.py "eat ye guo"
```

输出 JSON：

```json
{"cmd":"look","raw":"...","parsed":{...},"error":""}
```

启动/停止：

```bash
python3 /opt/qqbot/mud/svc.py start cli
python3 /opt/qqbot/mud/svc.py stop cli
python3 /opt/qqbot/mud/svc.py status
```

## 原则

- 一条常驻登录连接，不每条命令重登
- raw 永远保留
- parsed 只是视图
- DSH 可以直接读 raw，也可以读 parsed
- 不在这里做行为决策

## 已验证

- `look`：房间/描述/出口/NPC/天气
- `hpbrief`：经验/潜能/内力/精力/气血/精神
