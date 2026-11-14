# 手动部署（不用 Docker）

适用于 Linux（Ubuntu 22.04+ / Debian 12+）或 WSL2。macOS 与 Windows 原生跑不了 Linux QQ，请用 [Docker 方式](docker.md)。
一个宿主只跑一个实例：同机不要再开第二套（见 [DEV.md](../../DEV.md)）。

## 0. 环境要求

| 项 | 要求 |
|---|---|
| 系统 | Linux x86_64 / arm64，或 WSL2（Ubuntu） |
| Python | 3.12（用 uv 装，不依赖系统 Python） |
| 系统包 | `git curl jq unzip rsync xvfb ffmpeg fonts-wqy-zenhei` + LinuxQQ 运行库（见下） |
| LinuxQQ | **3.2.34-53644**（与 NapCat 配对；项目验证过） |
| NapCat | Shell 版 4.18.x，装到 `/opt/QQ/resources/app/app_launcher/napcat` |
| AstrBot | 4.29.3（`uv tool install astrbot==4.29.3`），数据在 `/opt/astrbot/data` |
| 账号 | 机器人 QQ、MUD 账号、`DEEPSEEK_API_KEY` |
| 资源 | 磁盘 ≥ 5GB，内存 ≥ 4GB；首次需拉插件与约 500MB 嵌入模型 |
| 网络 | GitHub（插件）、HuggingFace（模型，可换镜像） |

## 1. 系统包

```bash
sudo apt update
sudo apt install -y git curl jq unzip rsync xvfb ffmpeg fonts-wqy-zenhei \
  libnss3 libgbm1 libasound2 libgtk-3-0 libnotify4 libsecret-1-0 \
  libxss1 libxtst6 libatspi2.0-0 libx11-xcb1 libgl1 libgomp1
```

Ubuntu 24.04 arm64 若报 `libasound2` 不存在，换成 `libasound2t64`。

## 2. 仓库

```bash
sudo mkdir -p /opt/qqbot && sudo chown "$USER" /opt/qqbot
git clone git@github.com:keqi-6/aqi.git /opt/qqbot
cd /opt/qqbot
```

下面的命令都假设 `AQI_ROOT=/opt/qqbot`；换路径时一起换。

## 3. Python 3.12 与依赖

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
uv python install 3.12

cd /opt/qqbot
sudo mkdir -p /opt/venv && sudo chown "$USER" /opt/venv
uv venv /opt/venv --python 3.12
uv venv emb --python 3.12
uv pip install --python /opt/venv/bin/python -r requirements.txt
uv pip install --python emb/bin/python -r requirements.txt

export PATH=/opt/venv/bin:$HOME/.local/bin:$PATH
python3 -V    # 必须是 3.12
```

## 4. AstrBot

```bash
uv tool install --python 3.12 astrbot==4.29.3
sudo mkdir -p /opt/astrbot && sudo chown "$USER" /opt/astrbot
```

## 5. LinuxQQ + NapCat

版本必须配对（QQ 3.2.34-53644 + NapCat 4.18.42 验证过）。NapCat 的安装与注入以官方 Linux 文档为准：

```bash
# QQ（amd64；arm64 把文件名换成 arm64）
wget https://qqdl.gtimg.cn/qqfile/QQNT/9.9.36/beta/9ee04bef/linuxqq_3.2.34-53644_amd64.deb
sudo apt install ./linuxqq_3.2.34-53644_amd64.deb

# NapCat：按 https://github.com/NapNeko/NapCatQQ 的 Linux 安装说明装到
# /opt/QQ/resources/app/app_launcher/napcat
ls /opt/QQ/resources/app/app_launcher/napcat/napcat.mjs   # 必须存在
```

## 6. 配置

```bash
export AQI_ROOT=/opt/qqbot AQI_MUD=/opt/qqbot/mud AQI_DATA=/opt/qqbot/data
export DEEPSEEK_API_KEY=sk-你的key
export HF_ENDPOINT=https://hf-mirror.com

# MUD 账号（不入库）
cat > /opt/qqbot/mud_creds.json <<'JSON'
{"english": "your_account", "chinese": "你的角色名", "password": "你的密码"}
JSON
chmod 600 /opt/qqbot/mud_creds.json

# bootstrap：配置模板、cmd_config、第三方插件、补丁、我们的插件。
# 自检那段用自己的临时 runtime/data，不写生产；但配置模板与 mkdir 仍落在 AQI_ROOT 下，
# 所以整体仍在临时副本里跑。
BOOT=$(mktemp -d)
rsync -a --exclude=.git --exclude=.env --exclude=data --exclude=emb \
  --exclude='*.deb' --exclude='*.zip' /opt/qqbot/ "$BOOT"/
AQI_ROOT="$BOOT" bash "$BOOT/scripts/bootstrap.sh"
rm -rf "$BOOT"
```

需要哪些宿主插件不在这里重复列：唯一真相源是 `configs/plugins.json`（第三方，按名字 clone），仓库自带的就在 `plugins/*/` 下自动发现。列表只维护在那一个文件，`bootstrap.sh` 与 `sync_plugins.py` 都读它，避免文档与脚本各存一份而分叉。

宿主插件是**复制件不是 symlink**，且 bootstrap 对已存在的目录不再覆盖——所以本仓库更新后，宿主那份不会自动跟上。用 `python3 scripts/sync_plugins.py` 同步：它先备份到 `<ASTRBOT>/data/plugin_backups/`，只覆盖有差异的文件，写完逐个比 md5；`--check` 只报告不改动（有差异退出码 1），适合放进部署前的检查。

NapCat 的 OneBot 配置用仓库模板（HTTP 3000 + 反向 WS 到 AstrBot 6199）：

```bash
NAPCAT=/opt/QQ/resources/app/app_launcher/napcat
mkdir -p "$NAPCAT/config"
cp /opt/qqbot/docker/onebot11.json "$NAPCAT/config/onebot11.json"
```

如果 NapCat 已经生成过账号级配置 `onebot11_<QQ号>.json`，把同一份内容也覆盖过去。

## 7. 启动（按顺序）

不要直接用 `scripts/start.sh`：它写死了开发机的 QQ 号，协作者机器上会登错账号。

```bash
export AQI_ROOT=/opt/qqbot AQI_MUD=/opt/qqbot/mud AQI_DATA=/opt/qqbot/data
export PATH=/opt/venv/bin:$HOME/.local/bin:$PATH
export DISPLAY=:99

# 1) 图形环境
pgrep -x Xvfb >/dev/null || setsid Xvfb :99 -screen 0 1080x1920x24 -nolisten tcp >/tmp/xvfb.log 2>&1 &

# 2) QQ（首次不带 -q，用二维码登录；登录成功后可加 -q <QQ号> 快速登录）
cd /opt/QQ
setsid ./qq --no-sandbox --disable-dev-shm-usage --disable-gpu >/tmp/napcat.log 2>&1 &

# 3) 嵌入服务（首次会下载模型）
cd /opt/qqbot
setsid ./emb/bin/python -m uvicorn mud.emb_server:app --host 127.0.0.1 --port 8765 >/tmp/emb.log 2>&1 &

# 4) AstrBot
(cd /opt/astrbot && setsid astrbot run >/tmp/astrbot.log 2>&1 &)

# 5) MUD 身体与循环
setsid python3 mud/aqi/cli_service.py >/tmp/cli_service.log 2>&1 &
setsid python3 mud/inner_tick.py >/tmp/inner.log 2>&1 &
setsid bash mud/daemon.sh >/tmp/daemon.log 2>&1 &
setsid bash mud/spont.sh >/tmp/spont.log 2>&1 &
```

首次登录：二维码在 `/opt/QQ/resources/app/app_launcher/napcat/cache/qrcode.png`（或打开 `http://127.0.0.1:6099/webui`，token 见 `/opt/QQ/resources/app/app_launcher/napcat/config/webui.json`）。AstrBot 面板在 `http://127.0.0.1:6185`。

**不要启动** `scripts/panel.py`（无鉴权、直接操作宿主进程）和 `scripts/watchdog.sh`（04:00 会 `git add/commit/push`）；容器镜像同样不启动它们。

## 8. 验证

```bash
for p in 3000 6099 6185 6199 8765; do (echo >/dev/tcp/127.0.0.1/$p) 2>/dev/null && echo "$p open" || echo "$p closed"; done
python3 /opt/qqbot/mud/svc.py status
tail -n 50 /tmp/cli_service.log
tail -n 50 /tmp/astrbot.log
```

`scripts/healthcheck.py` 会写 `status.json` 并在异常时发 QQ 私聊，不适合当只读探针；要看状态用 `svc.py status`。

## 9. 停止

```bash
pkill -f 'mud/daemon.sh'; pkill -f 'mud/spont.sh'
pkill -f 'aqi/cli_service.py'; pkill -f 'inner_tick.py'
pkill -f 'astrbot run'; pkill -f 'mud.emb_server'
pkill -x qq; pkill -x Xvfb
```

## 10. 已知坑

- QQ 登录与设备验证是人的动作，脚本不能替你完成；账号风控自负。
- NapCat 与 LinuxQQ 版本必须配对，QQ 升级后要同步换 NapCat。
- 首次拉模型失败：检查 `HF_ENDPOINT`；手动下载后放到 `~/.cache/huggingface`。
- `mud_creds.json`、`.env`、QQ 登录态都不入库；不要把 `data/` 或卷拷到另一台机器上“合并”。
