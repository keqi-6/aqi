# 开发说明（跨设备）

## 结论

- **代码协作**：可以。仓库 `keqi-6/aqi` 私有，`main` 单提交历史。
- **直接跑起来**：不能开箱即用，依赖本机布局与外部组件（见下）。
- **同一个"阿栖"跨设备**：不要指望 git。运行时数据（`data/store.db`、`world.json`）不入库，两个设备 = 两个实例。

## 路径（已环境变量化）

```bash
export AQI_ROOT=/opt/qqbot      # 仓库根
export AQI_MUD=$AQI_ROOT/mud
export AQI_DATA=$AQI_ROOT/data
```

入口脚本会自动 `sys.path` 引导，换设备只要设 `AQI_ROOT`；默认仍是 `/opt/qqbot`。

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

## 群聊策略（大群/小群共用）

- `mud/qq_policy.json`：每群 `mode`（normal/observe）、`min_interval`、`per_min`、`per_hour`
- 新群默认 observe：只应 @/点名；限流按“一轮回复”计，分段不重复吃额度
- 冷热因子：她刚说过话 ×1.5；群沉默超过 10 分钟 ×0.4
- 统一语域：现代口语骨架 + 旧词冷劲，不切两套
- 补丁：`python3 patches/apply_linxi_fixes.py`（linxi 更新后重打；配置快照 `patches/linxi_config.json`）

## 初始化 / CI

```bash
bash bootstrap.sh            # 目录、依赖、配置模板、自检
```

GitHub Actions（`.github/workflows/test.yml`）每次 push 跑 40 项测试（关闭本地嵌入、临时数据库）。

## 多设备与"同一个她"

- `data/store.db`、`world/state/map/affect/people/intents/group_*`、`bus.jsonl` **已入库**（私人仓库）
- 另一台设备 clone 后就是同一个她（记忆、状态、关系都在）
- 每台设备仍需各自放 `mud_creds.json`（不入库）
- 两台设备**同时**跑会互相覆盖，建议只在一台运行
