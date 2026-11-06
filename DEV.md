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

### 独立新角色目录

新角色可用 `bash scripts/bootstrap.sh --instance /绝对路径/新目录` 离线初始化，再加载生成的 `env.sh`。目录必须尚不存在，且不能复用代码或旧数据根目录；初始化不会启动游戏或模型，也不会复制旧角色人生。

设置 `AQI_INSTANCE` 后，数据库、runtime、凭据、模型配置、socket 和锁均限定在实例目录内；越界路径与指向其他实例的软链接会被拒绝。切换时先清理旧的 `AQI_DATA`、`AQI_RUNTIME` 等资源路径覆盖，再使用生成的环境，避免沿用旧状态。

该模式用于 MUD 新角色，QQ 与旧全局运维入口暂不支持；配置模板默认禁用模型调用，启用前须填写独立账号、模型和完整价格/预算配置。它没有放宽“一宿主一套运行实例、一个真实身体”的约束；离线测试中的隔离目录不代表允许同机启动多套真实服务。未设置 `AQI_INSTANCE` 时沿用原部署方式。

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

## 已知环境局限

### Android 宿主没有 `/dev/shm`

Android 侧的开发容器跑在 proot 里，`/dev` 是 `root:root 755` 的 tmpfs，系统默认不提供 `/dev/shm`；容器进程以非 root uid 运行、系统目录只读，既不能补建该目录，也不允许用挂载补齐。这是 Android 系统默认行为导致的（不是本仓库代码或部署配置的问题）。

影响与处理：

- `mud/aqi2/tests/test_budget_ledger.py` 里的 `test_two_processes_cannot_spend_same_balance`（`Barrier`/`Queue` 依赖 POSIX 共享内存）会报 `FileNotFoundError: '/dev/shm'`；同文件的进程崩溃用例走 `Pipe`，不受影响。
- 生产循环不依赖 `/dev/shm`；GitHub Actions 的 Ubuntu Runner 有该目录。
- 本地遇到这条失败按“环境缺件”处理：不改生产代码，也不为了让本地变绿而放宽测试。需要本地验证时，换一台有 `/dev/shm` 的 Linux 或 Docker 容器运行。
