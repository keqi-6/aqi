> 2026-11-06 阶段交付快照，已冻结、不再维护。文中进度、提交/推送状态、行号和验证数字均是本地交付时的记录；后续状态以 Git 和 GitHub 为准。
> 来源：本地 `docs/life-stage1d.md`，版本 `569d132cb564c1cea0c163f86e50ea9d56352150`。

# 阶段 1d：全新角色的实例隔离

日期：2026-11-03；来源 AQI-LIFE-20261102；基线 `8000588`。

## M0：学习、来源与范围

用户批准方案要求独立账号、数据库、运行目录、凭据、锁和 socket，扩展 AQI_DATA/AQI_RUNTIME，保留旧默认；本聊天最新指示“你做啊”，授权继续下一子阶段。实测前置按此前“先跳过这一部分，继续改”暂缓，审核后 commit 的流程仍保留。

全局架构和参考项目研究沿用 `life-stage0.md` §3/§5、ADR-05：Voyager@55e45a880755d0c8c66ca7fb5fe7962ac8974f89 的环境/技能存储边界、Generative Agents@fe05a71d3e4ed7d10bf68aa4eda6dd995ec070f4 的 Persona 状态边界。借鉴独立状态归属；复用现有 paths/runtime/store，不复制另一套人格数据库，不导入参考项目的全知世界或预设人生。SQLite 原子提交资料与阶段 0 的来源说明继续适用。

相关历史：`9a654aa` 已建立 paths.rt 和测试目录隔离；`1257180` 引入 AQI_ROOT/AQI_MUD/AQI_DATA；本次补齐遗漏，不回退旧实例路径。历史旧会话来自台账与 git 提交，不冒称读到未取得的原件。

源码审计（修改前）：

- `core/paths.py:13`、`core/runtime.py:14`、`core/store.py:13` 已有统一配置/状态门面，扩展点应在这里。
- `aqi2/cli_service.py:9` socket/锁写死，`aqi2/cli.py:5` 仅客户端可配置，可能连接错身体。
- `core/driver.py:11`、`body/body.py:16`、`body/capture.py:7`、`aqi2/transport.py:4` 的默认控制/日志路径共享。
- `aqi2/transport.py:128` 缺凭据会尝试旧账号文件；`core/llmcfg.py:6` 固定读取旧 AstrBot 模型配置；`budget.py:17` 固定汇总旧日志与聊天账单。
- `brain.py:24/45`、`aqi2/cli_brain.py:15`、`reflect3.py:66/86/180` 存在旧状态/日志路径。
- `mind/card.py:19` 空库默认身份包含 QQ；`bootstrap.sh` 会配置 AstrBot 并复制插件，不适合新角色。
- `svc.py:33/43` 与 `core/procs.py:21` 按脚本识别进程，旧 daemon/boot/watchdog 使用全局路径；不能让新实例调用这些旧运维入口去碰其他实例。

ADR：在原 paths 中增加可选 AQI_INSTANCE（绝对目录）作为新角色配置入口，派生 data/runtime/config；仍支持既有环境变量，但新实例的可写资源及凭据必须在自己的目录内，拒绝越界/符号链接指向外部。未设置 AQI_INSTANCE 时保留旧默认；设置 AQI_RUNTIME 后主链临时文件使用它。新实例初始化为空库/空关系/空地图/空技能，仅写基础身份，不导入旧经历；模型配置和游戏账号只生成无密钥模板。

新角色为 MUD-only；不读取旧 AstrBot 配置或账单。共享的只读游戏操作说明继续复用。旧 svc/daemon/boot/watchdog 暂不接管新实例，入口明确拒绝；后续生活调度阶段再迁移其运行逻辑。此限制避免实现一半的多实例服务管理误停旧角色。

验证：两个临时实例独立子进程往返 SQLite 记忆、人物关系、world、唤醒、token 日志和假凭据；同时持有驱动/身体锁和本地 socket，验证同实例互斥、异实例可并存；缺配置不回退、越界/符号链接拒绝、旧默认路径兼容。只使用模拟服务器和假凭据，不连接真实账号或模型。

## 验证结果

已完成主链及反思路径隔离，未部署到真实服务器。

- 新增 `test_instance_isolation.py` **10/10** 通过：独立子进程读写记忆/人物卡/世界/唤醒/费用；同时持有两份 driver/身体锁和 socket；同实例锁互斥，外来 token 被拒；假凭据不串读；配置缺失不回退；越界、软链接越界和重复初始化拒绝。
- 新实例只包含基础身份，grown、关系、地图与技能为空；旧默认 socket、模型配置、费用日志和数据目录兼容测试通过。MUD-only 不读 QQ 消息、不执行 chat 模型调用；旧启动脚本被拒。
- 定向运行 38 个相关测试文件：初次 37 通过，核心 **178/178**；唯一失败是旧反思隐私 fixture 仍写源码目录。改为临时 runtime 后单独重跑通过，公开消息包含/私聊排除断言未改。不是新全量 CI 结果。
- Shell 语法检查及 git diff 空白检查通过。Linux `/proc` 进程环境隔离用 mock 覆盖新↔新、新↔旧及读取失败；本机 macOS，未宣称通过真实 Linux 进程管理验收。
- 本次生成了一个实际空实例：交付目录 `outputs/aqi-new/`，只有独立 SQLite 角色卡、目录和无密钥模板。未填账号、未复制私人数据、未调用游戏或模型。

## 使用与后续

初始化入口（Python 3.12；代码路径与角色数据分离）：

```sh
bash bootstrap.sh --instance /绝对路径/新实例
source /绝对路径/新实例/env.sh
```

目标目录必须尚不存在，父目录需已存在；目录过长无法容纳 Unix socket 时会拒绝。若当前 shell 已设置其他实例的 AQI_DATA/AQI_RUNTIME 等覆盖项，先在新的 shell 中清除它们，或明确设为新目录内的路径；不会静默接受外部资源。每个进程固定一个实例，不在进程内切换。

| 资源 | 新实例位置 |
|---|---|
| 记忆、意图、角色卡 | `data/store.db` |
| 世界、情绪、关系、地图、bus | `runtime/` |
| socket、身体锁、driver 锁/token、唤醒、日志 | `runtime/` |
| 游戏凭据（维护者提供独立账号） | `config/mud.json`，由同名 `.example` 手动配置 |
| 模型配置（维护者提供独立额度） | `config/model.json`，沿用既有 provider_sources 格式 |

不设置 AQI_INSTANCE 的旧实例仍保留默认部署行为；显式设置 AQI_RUNTIME 时主链运行资源随它隔离。AQI_INSTANCE 模式进一步检查资源归属、禁用 QQ 默认身份和聊天账单。profile 目录 0700、模板和 env.sh 0600；不提供凭据，不导出密钥。

支持 `cli_service → cli_brain → brain → turn` 主链和 reflect3 的独立路径。旧 svc 的进程匹配按实例过滤，新实例仅允许其 CLI 身体入口；旧 daemon/boot/watchdog/health 与 QQ 服务拒绝执行，等待后续生活调度改造。原有旧工具与未接入的旁路并非操作系统沙箱，不声称隔离任意手工运行的历史脚本或抵抗同一用户恶意篡改路径。

下一步继续阶段 1 的预算预留、实际结算和失败闭锁，再接稳定事件编号/重放及恢复。**当前没有实现每日 30 元硬上限，也未完成生活调度；本实例尚不能按最终方案验收自主运行。** 真实环境验证仍按用户授权暂缓。本子阶段等待审核后 commit，未 push。
