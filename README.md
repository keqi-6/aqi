# 阿栖

一个在《北大侠客行》里活着、同时在 QQ 群里说话的 AI。

> **代码与运行态是事实，文档只是索引。** 这里不记"现在跑到哪、有几项测试"——那些会过期。
> 想知道现状：看代码、`git log`、`python3 mud/svc.py status`。

## 状态：已归档（2026-12-13）

项目从 2026-10-26 开始，2026-11-14 最后一次功能提交；此后只有归档说明，代码未再改动，运行态已下线。保留公开，是为了让这三周的过程可被查看：七百多次提交、逐条需求台账、以及一套要求"证据先于结论"的工程规则（[`AGENTS.md`](AGENTS.md)、[`docs/rules/`](docs/rules/)）。

归档时的结论：让语言模型在对话里表现得与人无异，已经由市面上的陪伴产品做到；让模型"有自己的生活"需要的不是更多代码，而是一个它有东西可失去的世界。这个项目在《北大侠客行》和 QQ 群里试过这条路，没有走到可以证明它的程度。代码和记录作为过程证据留在这里，不再维护。

许可：[MIT](LICENSE)。仓库内引用或对照的第三方项目、游戏源码不随本仓库授权，见对应文件说明。

## 关于仓库重建

2026-12-13，这个仓库被删除并重建过一次。旧历史里有不该公开的账号与凭据，而 GitHub 保存的 PR 差异没法改写；只要仓库还叫同一个名字，那些东西就一直挂在 PR 里。

重建后保留了全部代码与提交信息，SHA 全部变化。为了让协作过程仍然可查，原来的 16 个已合并 PR 按原顺序、原提交、原作者重放了一遍——每个 PR 正文开头都标了原编号和原始合并日期。时间、讨论、评审记录是重建时生成的，代码不是。

未合并的草稿 PR（原 #17，分支 `feat/aqi-life-offline-checkpoint`，24 条提交）只保留一条关闭记录。它没有移植进来：那条分支停在 `aqi2` 并入 `aqi` 之前的布局，依赖的召回链在 2026-11-13 已经被删除，强行合并等于把拆掉的架构装回去。原始分支留在私有源仓库，不公开。

所以：代码是真的，提交顺序是真的；PR 的编号、日期和讨论是重建的。

## 后记

这个项目想做的是：一个模型、一份记忆，同时活在《北大侠客行》和一个 QQ 群里；记得住答应过的事，做得到答应过的事；可以沉默，可以走神，可以因为昨天的经历改变今天的判断。

它做到了一部分。身体能走、能打、能喝水，承诺有账本，记忆有来源，测试是绿的。但这些加起来没有变成"她有自己的生活"。

这里得说清楚：她的规则（需求、习惯、承诺、情绪、沉默）和我给自己定的工程规则（动代码前的九节简报、每个判断留证据、每次失败要分类）是**两套东西**。我后来经常把它们混在一起谈，这大概是整个项目里最典型的混乱——这个仓库里被规矩捆得最紧的其实是我，不是她。工程纪律能让每次改动可追溯，但保证不了她更像人。

它也很乱。`mud/aqi` 三万二千行、九个包；`mud/` 顶层还躺着二十六个脚本、三千多行，其中 `brain.py` 仍是主循环。README 说 `aqi/` 是"唯一一套她"，这条边界靠一句话维持。四十九个运行态 JSON，`world.json` 九十六个键，还有一堆某个事故之后才补上的分支。

三周，七百多次提交，前四天占六百二十次。写代码的速度远快于理解代码的速度，缺口就用规则去补：规则越细，文档越厚，系统没有因此更清楚，只是更难被质疑。最后四十八次提交里，二十四次重构、十三次修复、两次改规则、一次新增功能——这不是在生长，是在给自己收尾。

vibe coding 的天花板大概就在这里：它能很快造出一个像样的东西，但没有人会在中途说"这块不该存在"。代理不会删掉自己刚写的模块，它只会把它补完。

理想化的部分是真的，烂的部分也是真的，它们来自同一个地方——想用工程的纪律，去换一件本来不该由工程来解决的事。

## 跑起来（本机）

```bash
bash scripts/boot_all.sh        # 全量拉起
bash scripts/ops.sh status      # 体检
bash scripts/ops.sh restart     # 重启
```

启动顺序与依赖都在脚本里，别照文档猜。脚本清单见 [scripts/README.md](scripts/README.md)。

容器方式（QQ/NapCat/AstrBot 一起起来）：见 [docs/deploy/docker.md](docs/deploy/docker.md)。一个宿主只跑一个实例，边界见 [DEV.md](DEV.md)。

## 手动部署（不用 Docker，Linux/WSL2）

macOS / Windows 原生跑不了 Linux QQ，用上面的 Docker 方式。Linux 或 WSL2 按下面准备，完整命令见 [docs/deploy/manual-deploy.md](docs/deploy/manual-deploy.md)。

| 项 | 要求 |
|---|---|
| 系统 | Linux x86_64 / arm64，或 WSL2（Ubuntu 22.04+ / Debian 12+） |
| Python | 3.12（用 uv 装，不依赖系统 Python） |
| 系统包 | `git curl jq unzip rsync xvfb ffmpeg fonts-wqy-zenhei` + LinuxQQ 运行库（libnss3/libgbm1/libasound2/libgtk-3-0 等） |
| LinuxQQ | 3.2.34-53644（必须与 NapCat 配对） |
| NapCat | Shell 4.18.x，装到 `/opt/QQ/resources/app/app_launcher/napcat` |
| AstrBot | 4.29.3（`uv tool install astrbot==4.29.3`），数据在 `/opt/astrbot/data` |
| 账号/密钥 | 机器人 QQ、`mud_creds.json`、`DEEPSEEK_API_KEY` |
| 资源 | 磁盘 ≥ 5GB、内存 ≥ 4GB；首次要拉插件与约 500MB 嵌入模型 |
| 网络 | GitHub（插件）、HuggingFace（模型） |

一个宿主只跑一个实例；不要直接用 `scripts/start.sh`（写死了开发机的 QQ 号），按手册的启动顺序来。

## 在电脑上写代码

```bash
git clone https://github.com/keqi-6/aqi.git
cd aqi
export AQI_ROOT=$PWD AQI_MUD=$PWD/mud
export AQI_DATA=$(mktemp -d) AQI_EMBED_DISABLED=1

python3 mud/tests/test_core.py
for t in mud/aqi/tests/test_*.py; do python3 "$t"; done
```

通过标准就是**全绿**；不写数量，数字会过期。CI 跑的是同一组命令（`.github/workflows/test.yml`）。

跑 MUD 身体需要自己的 `mud_creds.json`（不入库），入口看 `mud/svc.py` 与 `mud/aqi/cli_brain.py`。
全栈（QQ + 游戏）依赖 Linux QQ / NapCat / AstrBot / Xvfb，都不在仓库里；怎么接线看 `scripts/boot_all.sh` 和 `/opt/astrbot`。

## 代数与路线（唯一权威，其他文档与此冲突时以此为准）

| 目录 | 角色 | 状态 |
|---|---|---|
| `mud/aqi/` | **唯一一套她**：能力（身体 / 记忆 / 心智 / 社交 / 世界）+ CLI 身体（连接 / 发送 / framing / raw → Observation） | **在用**，就地重构，不归档 |

生产链、谁调用谁：读 `mud/svc.py` 与 `mud/daemon.sh`。本文只记边界，不记现状。决定全文见 [ADR-001](docs/decisions/ADR-001-cli-first.md)、[ADR-002](docs/decisions/ADR-002-single-generation.md)、[ADR-003](docs/decisions/ADR-003-merge-aqi2-into-aqi.md)。

三条边界：

1. **CLI 身体只做「怎么和世界说话」**——连接、登录、发送、提示符 framing、raw → Observation。判断、记忆、社交留在同一包内的 `mind`/`memory`/`social`，就地重构，**不要在 `cli_*` 里另起一套**。
2. **没有第三代。** `v2/`（自建身体 + DSH 会话当心智）已于 2026-11-12 删除，只作过协议参考；DSH 会话不作为她的心智。
3. **游戏 raw 进决策上下文**。解析只负责回包边界、三态（成功/明确失败/未知）、会被判分的数字；**不做语义猜测**（不从散文推断房间名、出口、物品身份）。

运行不变量：**一个宿主只有一个她**。同机只允许一套实例（一份 checkout、一份运行态、一个身体）；不同宿主上的开发实例各自独立，记忆与状态不共享、不合并。边界与依赖见 [DEV.md](DEV.md)。

## 目录

| 路径 | 是什么 |
|---|---|
| `mud/aqi/` | **唯一一套她**。能力：`core/` `body/` `transport/` `world/` `memory/` `mind/` `game/` `social/`；CLI 身体：`cli.py` `cli_body.py` `cli_service.py` `cli_brain.py` `observe/` `catalog.py`。重构对象，不是归档物 |
| `scripts/` | 运维脚本：启动、体检、守护、二维码、一次性工具。清单见 [scripts/README.md](scripts/README.md) |
| `plugins/`、`patches/` | AstrBot 插件与第三方补丁 |
| `configs/` | AstrBot 配置模板 |
| `skills/` | 随仓库版本化的项目 skill；克隆后按 [`skills/README.md`](skills/README.md) 安装到 `~/.dsh/skills` |
| `docs/` | 文档：规则、部署、外部参考、决策、快照。地图见 [docs/README.md](docs/README.md) |
| `data/`、`mud/*.json` | 运行态，不入库 |

根目录只放仓库级文件：本 README、`AGENTS.md`、`CONTRIBUTING.md`、`DEV.md`、`compose.yaml`、`requirements.txt` 与点文件；可执行脚本一律进 `scripts/`。端口、日志、配置项一律以代码和配置为准，本文不抄。

## 文档

完整地图见 [docs/README.md](docs/README.md)。先读这三份：

| 文件 | 用途 |
|---|---|
| [`AGENTS.md`](AGENTS.md) | 改代码前的规则（学习门槛、真相源、禁止项），**先读这个** |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | 团队协作规则：角色、开工简报、分支、提交、测试、评审、AI 披露 |
| [`docs/rules/`](docs/rules/) | 规则全文：01 接手 / 02 工程实践 / 03 硬需求；`AGENTS.md`、`CONTRIBUTING.md` 是执行摘要 |

其余：需求原话见 [`docs/requirements.md`](docs/requirements.md)，长期决定见 [`docs/decisions/`](docs/decisions/)，部署见 [`docs/deploy/`](docs/deploy/)，外部参考见 [`docs/reference/`](docs/reference/)。历史材料在 [`docs/archive/`](docs/archive/)，**只作追溯，不是现状依据**。
