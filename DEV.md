# 开发说明（跨设备）

## 结论

- **代码协作**：可以。仓库 `keqi-6/aqi` 私有，`main` 单提交历史。
- **直接跑起来**：不能开箱即用，依赖本机布局与外部组件（见下）。
- **同一个"阿栖"跨设备**：不要指望 git。运行时数据（`data/store.db`、`world.json`）不入库，两个设备 = 两个实例。

## 本机布局（当前硬编码）

```
/opt/qqbot/          # 仓库（aqi 代码 + 脚本）
/opt/qqbot/mud/      # 游戏侧
/opt/astrbot/        # AstrBot + 插件 + 配置
/opt/qqbot/data/store.db
```

代码里有 71 处 `/opt/qqbot` 绝对路径；换设备需要 **同样路径**，或先做环境变量化（待办）。

## 外部依赖

| 组件 | 用途 | 是否在仓库 |
|---|---|---|
| AstrBot 4.x + linxi | QQ 群聊 | 否 |
| NapCat + Linux QQ | OneBot 接入 | 否 |
| Xvfb :99 | QQ 图形环境 | 否 |
| 本地嵌入 `127.0.0.1:8765` | 记忆检索 | 服务代码在 `mud/emb_server.py` |
| `mud_creds.json` | 游戏登录 | **否（敏感，自行放置）** |

## 本地验证

```bash
python3 mud/tests/test_core.py     # 40 项
python3 mud/smoke.py
python3 mud/audit.py
```

## 服务

```bash
python3 mud/svc.py status
python3 mud/svc.py restart daemon
```

## 敏感信息

- `mud_creds.json` 已被移出版本库；请勿提交。
- 如果曾在旧提交里出现过，**建议更换游戏密码**。

## 多设备开发建议

1. 每台设备各自放 `mud_creds.json` 和配置
2. 只共享代码，不共享 `data/`
3. 改完跑 `python3 mud/tests/test_core.py` 再推
4. 路径改造（`AQI_ROOT` 环境变量）完成前，第二台设备请沿用 `/opt/qqbot`
