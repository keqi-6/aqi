# 运维脚本

入口都在这里；根目录只放仓库级文件（README/AGENTS/CONTRIBUTING/DEV、compose、requirements）。

| 脚本 | 用途 | 什么时候跑 |
|---|---|---|
| `boot_all.sh` | 一键拉起整套：QQ → 嵌入服务 → AstrBot → MUD → 保活/主动说话/守护 → 面板 | 手机/机器重启后 |
| `ops.sh` | 运维入口：`status` / `restart` / `logs` / `snapshot` / `mud` / `keepalive` / `session` | 日常 |
| `start.sh` | 只启 QQ + NapCat（Xvfb + Linux QQ） | 单独重开 QQ |
| `stop.sh` | 停 QQ | 排障 |
| `deploy.sh` | 新设备一键：`bootstrap.sh`，可加 `--start` | 首次部署 |
| `bootstrap.sh` | 目录、依赖、AstrBot 配置模板、插件、补丁、自检 | 首次部署 / 换机 |
| `watchdog.sh` | 每 5 分钟体检 + 有界恢复；04:00 自动快照并推送 | 常驻 |
| `healthcheck.py` | 进程/端口/登录态/模型/磁盘体检；**会写 `status.json` 并可能发 QQ**，不要当只读探针 | `ops.sh status` |
| `panel.py` | Web 面板（无鉴权、直接操作宿主进程） | 本机 |
| `qr2.py` / `qr_server.py` / `bigqr.py` / `qr_watch.sh` | 二维码导出与扫码登录 | QQ 登录 |
| `pwd_form.py` / `creds_server.py` / `mud_register.py` | 回退密码 / 登录信息表单 / MUD 注册（一次性工具） | 按需 |
| `sync_plugins.py` | 把宿主插件同步成仓库状态：备份 → 只覆盖有差异的文件 → md5 校验；`--check` 只报告。第三方清单读 `configs/plugins.json` | 插件变更 |

约定：

- 脚本用 `ROOT="${AQI_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"` 定位仓库，别写死 `/opt/qqbot`；不设 `AQI_ROOT` 时按脚本位置推导，生产环境解析出来就是 `/opt/qqbot`。
- 测试/体检类脚本不得写生产数据；`healthcheck.py` 是例外（它本来就写状态），别拿它当探针。
- 新增脚本先在这里登记，再改 `docs/README.md` 的文档表。
