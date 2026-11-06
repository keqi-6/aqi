# 全栈开发镜像

一条命令拉起 QQ/NapCat、AstrBot、MUD 身体与循环。代码和运行态都留在宿主仓库里，**一个宿主只有一个她**。

## 前置

- Docker（Windows/macOS 用 Docker Desktop + WSL2；Linux 原生）
- 内存 ≥ 8GB、磁盘 ≥ 10GB
- 能访问 GitHub（首次克隆插件）与 HuggingFace（首次下载嵌入模型，可用镜像）
- 一个 QQ 号（机器人账号；首次扫码登录，风控自负）
- 自己的 `mud_creds.json`、`DEEPSEEK_API_KEY`

## 起

```bash
cp .env.example .env      # 填 DEEPSEEK_API_KEY；WEBUI_TOKEN 改掉默认值
docker compose up -d --build
docker compose logs -f aqi
```

首次启动会做三件事：克隆第三方插件、生成 AstrBot 配置、下载嵌入模型。网络慢时第一次可能要几分钟。

扫码：打开 <http://127.0.0.1:6099/webui>，用机器人 QQ 登录。登录态保存在命名卷 `aqi-qq` 里，之后重启不用再扫。

AstrBot 面板：<http://127.0.0.1:6185>。

## 数据在哪

| 东西 | 位置 |
|---|---|
| 代码 | 宿主仓库（compose 挂到 `/opt/qqbot`） |
| 运行态（`data/`、`mud/*.json`） | 宿主仓库（随机器，不入库） |
| QQ 登录态 | 卷 `aqi-qq` |
| NapCat 配置 | 卷 `aqi-napcat` |
| AstrBot 数据 | 卷 `aqi-astrbot` |
| 嵌入模型缓存 | 卷 `aqi-hf` |

`docker compose down` 只停容器，不删卷、不删仓库状态；`down -v` 才会丢登录态与 AstrBot 数据。

## 一个宿主只有一个她

- `container_name: aqi`：同一 Docker 宿主不可能起第二个同名容器。
- 入口脚本对仓库根 `.aqi-instance.lock` 加 `flock`；同一份 checkout 只能有一个实例（文件系统不支持 flock 时降级为警告）。
- 不同宿主可以各跑各的开发实例、各改各的；**记忆与状态不共享、不合并、不同步**。不要把某个宿主的 `data/` 或卷拷到另一台机器上“合并”。

## 开发

- 改代码：直接改宿主仓库，`docker compose restart aqi` 生效；不用重建镜像。
- 改依赖：`docker compose up -d --build`。
- 跑测试（临时目录，不碰运行态）：

```bash
docker compose exec aqi bash -lc '
  export AQI_ROOT=/opt/qqbot AQI_MUD=/opt/qqbot/mud
  export AQI_DATA=$(mktemp -d) AQI_RUNTIME=$(mktemp -d) AQI_EMBED_DISABLED=1
  python3 mud/tests/test_core.py &&
  for t in mud/aqi2/tests/test_*.py; do python3 "$t" || exit 1; done'
```

## 已知限制

- 镜像**不启动** `scripts/panel.py`：它无鉴权且动作直接操作宿主进程，容器里会误杀/起第二个 QQ。要看状态用 `docker compose logs` 与 `docker compose exec aqi python3 mud/svc.py status`。
- 镜像**不启动** `scripts/watchdog.sh`：它会在 04:00 执行 `git add/commit/push`，不适合在容器里无人值守跑。
- 首次登录必须人工扫码；QQ 账号风控与设备验证不是镜像能消除的。
- 面板/自检读取的 `/opt/QQ/.../napcat` 在镜像里是 `/app/napcat` 的符号链接。
- 发布镜像目前只有 **amd64**（CI 的 arm64 在 QEMU 下会因 `libc-bin` postinst segfault 失败）。Apple Silicon 请在本机 `docker compose build` 原生构建 arm64，不要拉 amd64 硬跑。

## 排障

```bash
docker compose ps
docker compose logs --tail=200 aqi
docker compose exec aqi tail -n 100 /tmp/astrbot.log
docker compose exec aqi tail -n 100 /tmp/cli_service.log
```

- 6099 打不开：NapCat/QQ 没起来，先看 `docker compose logs`；换机器或删过卷就需要重新扫码。
- AstrBot 不连 QQ：确认 `MODE=aqi` 生成了 `/app/napcat/config/onebot11.json`（HTTP 3000 + WS 到 6199），且 AstrBot 的 `cmd_config.json` 里有 `aiocqhttp` 平台。
- 模型下载失败：设置 `HF_ENDPOINT`，或在 `.env` 里换镜像源。

## 安全

- 端口只绑 `127.0.0.1`；不要改成 `0.0.0.0`，不要把它暴露到公网。
- `.env`、`mud_creds.json`、`creds.json` 不入库；仓库历史里已有的凭据必须轮换。
