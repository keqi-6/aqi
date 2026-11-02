# 跨设备与依赖

## 结论

- **代码可以跨设备**：`mud/aqi`、`mud/aqi2` 是纯 Python，换机器只要设 `AQI_ROOT`。
- **运行态不跨设备**：`data/`、`mud/*.json` 都在 `.gitignore` 里。新克隆是空记忆、空世界；两台机器就是两个实例，**不要同时跑**（会互相覆盖）。
- **全栈不能开箱即用**：QQ/NapCat/AstrBot/Xvfb 都不在仓库里。

## 路径

```bash
export AQI_ROOT=/path/to/aqi    # 仓库根
export AQI_MUD=$AQI_ROOT/mud
export AQI_DATA=$AQI_ROOT/data
```

默认值仍是 `/opt/qqbot`。入口脚本会自己引导 `sys.path`，不用额外设置。

## 外部依赖（都不在仓库）

| 组件 | 用途 |
|---|---|
| AstrBot 4.x + 插件 | QQ 群聊宿主 |
| NapCat + Linux QQ | OneBot 接入 |
| Xvfb | QQ 的图形环境 |
| 本地嵌入服务（`mud/emb_server.py`） | 记忆检索；测试时用 `AQI_EMBED_DISABLED=1` 关掉 |

## 电脑上能做什么

- **能**：跑测试、读代码、连 MUD 跑身体（需要自己的 `mud_creds.json`）。
- **不能直接跑**：QQ 那一层。要全栈就得有 Linux（或 WSL）+ Linux QQ + NapCat + AstrBot。

## 凭据

- `mud_creds.json`：游戏账号，自己放，不入库。
- 别把运行态、凭据、安装包提交进来；`.gitignore` 已经挡了大部分。
