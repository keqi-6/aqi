# 运行模式与服务

## 默认：CLI 模式

```
AQI_MUD_CLI=1
```

- `body.Body` 内部持有 `MudCLI` 长连接
- 登录、编码、提示符、命令收发都由 transport 负责
- `boot.sh` 跳过旧 `session.py`
- `keepalive.sh` 不再向登录界面灌命令
- `daemon.sh` 只跑 `brain.py`，不检查旧 session

## 回退：旧文件队列模式

```
AQI_MUD_CLI=0
```

- `boot.sh` 启动 `session.py`
- `Body` 写 `/tmp/mud_in.txt`，读 `/tmp/mud_session.log`
- `finish_login2.py` 负责登录

仅用于排障，不建议长期运行。

## 服务表

| 服务 | 作用 |
|---|---|
| `daemon` | 游戏循环：brain + 预算 + 反思 |
| `inner` | 内心/自我状态刷新 |
| `emb` | 本地向量服务 |
| `spont` | QQ 主动行为 |
| `panel` | 面板 |
| `pilot` | 观察/辅助循环 |
| `keepalive` | 旧模式保活；CLI 模式下应停止 |

## 命令

```bash
python3 svc.py status
python3 svc.py restart daemon
python3 svc.py health
python3 svc.py stop keepalive
```

## 原则

- 服务只做生命周期管理，不替阿栖决定行为
- 行为只受需求、习惯、知识、记忆、候选权重影响
- CLI 模式下不需要 keepalive；重复登录会互踢/触发限流


## health

只读检查：

- 服务进程
- emb `/health`
- selfstate/world 文件年龄
- CLI 日志最近活动

不重启、不注入命令。
