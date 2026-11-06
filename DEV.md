# 跨设备与依赖

## 结论

- **一个宿主只有一个她**：同一台机器只允许一套实例——一份 checkout、一份运行态、一个身体。同机并行第二套会互相覆盖、抢登录、出现双身体，禁止。
- **不同宿主各自独立**：不同协作者机器上的开发实例可以各自跑、各自改写她；记忆与运行态不共享、不合并、不同步，跨宿主只同步代码与文档。
- **代码可以跨设备，运行态不跨设备**：`mud/aqi`、`mud/aqi2` 是纯 Python，换机器设 `AQI_ROOT` 即可；`data/`、`mud/*.json` 都在 `.gitignore` 里，新克隆是空记忆、空世界。
- **全栈依赖不在仓库里**：QQ/NapCat/AstrBot/Xvfb 需要另装，怎么接线看 `scripts/boot_all.sh` 与 `/opt/astrbot`。

> 本文只写不变量。**实例模型（一宿主一实例、开发分叉、状态边界）变化时必须更新本节**；其余时候不需要维护。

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
- `napcat.env`：QQ 快速登录的账号与密码 MD5，**不入库**，只留在本机；换密码后重新生成。
- 别把运行态、凭据、安装包提交进来；`.gitignore` 已经挡了大部分。
