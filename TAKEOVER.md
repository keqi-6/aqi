# 阿栖项目接手报告

> **2026-10-29 10:00 注**：本报告快照是 10-28 17:30，已过期。
> 当前 P1-R 真相层返工进展见 `mud/REQUIREMENTS_LEDGER.md` §117；代码改动未 commit。

> 快照时间：2026-10-28 17:30 CST  
> 代码基线：`main` @ `476075a`（`origin/main` 同步，347 commits）  
> 原则：**代码与运行态是事实，文档只是索引。** 本报告是快照，不是永久真理；每条结论都标了证据位置。  
>
> **2026-10-28 修订（第 2 版）**：已核对主会话 `7a2d964d` 的 357 条真人消息与 347 次提交。最新方向是 **CLI-first 完全重建**（10-28 09:12）；需求对照、被否决做法与接手规划以 [`mud/REQUIREMENTS_LEDGER.md`](mud/REQUIREMENTS_LEDGER.md) 为准，本文保留现状快照。

---

## 0. 接手结论（先看这五条）

1. **“工作区”不是项目本体。** 代码与运行数据在 `/opt/qqbot`（git 远端 `keqi-6/aqi`）；`default-workspace` 里是人设、接入指南、模板等设定资料；QQ 宿主在 `/opt/astrbot` 与 `/opt/QQ`。
2. **代码测试是绿的，但运行中的只是半套。** `175/175` + aqi2 的 8 个测试套件全过；但游戏循环 `daemon`、旧 `session.py`、`keepalive` 都没在跑，只有 AstrBot / QQ / Xvfb / emb / CLI / inner / spont / pilot / panel 在跑。
3. **预算已经封顶；即使把 `daemon` 拉起来，它也会在每轮预算检查处跳过。** 今日游戏花费 `2.061/0.95` 元，总花费 `2.784/1.0` 元；当前 `daemon` 进程也不在。
4. **身体状态已经停在最后一次 `brain.py` 回合。** `brain.py` 16:30 之后没有新回合；CLI 服务只回显/解析、不落 `world`，所以“身体”当前没有持续被观察（`spontaneous.py` 只会更新 `last_proactive_ts`，不更新 `last_state`）。
5. **最该修的不是功能，是“多真相源 + 文档状态失真”。** 同一件事至少有两套账：两份人设正文（md / AstrBot DB）加一份 `card.py` 风格常量、三条事件流、两套身体路径、两套并行代码、72 个 `mud` 数据文件（含运行态与 archive）入库。

---

## 1. 项目到底是什么

阿栖不是单一程序，而是三层拼起来的：

| 层 | 位置 | 职责 | 是否在 git |
|---|---|---|---|
| 游戏身体/心智 | `/opt/qqbot/mud`（`aqi/`） | 北大侠客行登录、观察、决策、动作、学习 | 是 |
| QQ 人格/表达 | `/opt/astrbot` + `plugins/astrbot_plugin_persona_live` | AstrBot 接 NapCat，注入人格、近况、群聊判断 | 部分（插件在仓库，宿主不在） |
| 协议/图形宿主 | `/opt/QQ`、Xvfb `:99`、NapCat | Linux QQ + OneBot 11 | 否 |
| 设定/部署资料 | `default-workspace` | 人设定稿、OC 模板、接入指南、AstrBot 配置模板 | 否（独立目录） |
| 外部观测 | `mud/mcp_server.py`、`mud/mcp_qq.py`、`panel.py` | 把身体/QQ 暴露给 DSH agent | 是 |

一句话数据流：

```
QQ 群/私聊
  → NapCat（OneBot 11, :6199）
  → AstrBot :6185（linxi + persona_live + angel_heart）
  → state.json / selfstate.json / world.json / store.db
  → 回复

北大侠客行
  → MudCLI / CLI service（aqi2）
  → raw 回显
  → aqi Body/Observer → world.last_state
  → brain.py 决策（当前未运行）
  → 动作 → 学习 → store / world / bus
```

**关键断点**：`aqi2/cli_service.py` 只返回 `{cmd, raw, parsed}`，不写 `world`；`mcp_server._act()` 也只返回 raw。`world.json` 的写入方只有 `brain.py` 和 `spontaneous.py`（后者只写 `last_proactive_ts`）。所以旧 `brain` 停了，世界就不再更新。

---

## 2. 代码地图

### 2.1 实盘代码 `aqi/`（130 个文件，9096 行）

| 子包 | 行数 | 只负责 | 状态 |
|---|---:|---|---|
| `aqi/core` | 598 | paths / runtime / store / registry / worlds | 在用 |
| `aqi/transport` | 132 | MUD CLI 连接、登录、提示符 | 在用 |
| `aqi/body` | 466 | canon / capture / parse / state / effects / containers | 在用 |
| `aqi/world` | 323 | 房间、地图、地点事实 | 在用 |
| `aqi/game` | 1056 | observe / refresh / decide / execute / learn / turn | 在用（仅 brain 驱动时） |
| `aqi/mind` | 4318 | 需求、效用、意图、计划、习惯、注意、自我 | 在用，最大也最杂 |
| `aqi/memory` | 960 | store 外的记忆门面、配方、教训、整合 | 在用 |
| `aqi/social` | 1243 | QQ 心智、关系、情绪、群策略、人格卡 | 在用 |

依赖检查（本次用 AST 重新扫描 190 个模块）：
- `aqi.core` 没有反向 import `mind/game/social`（`ARCHITECTURE.md` 里这条旧问题已不成立）。
- 未发现 import 环。
- 入度最高：`aqi.core.paths`(42)、`aqi.core.num`(14)、`aqi.core.store`、`bus`(17)。

### 2.2 重建代码 `aqi2/`（28 个文件，1091 行）

| 模块 | 实际用途 | 证据 |
|---|---|---|
| `transport.py` / `observe/` | CLI 连接与 raw→Observation | 被 `cli_service.py:4-5` 使用 |
| `cli_service.py` | 常驻 Unix socket，供 DSH 发命令 | 正在运行（PID 26978） |
| `app.py` / `mind.py` / `feedback.py` / `commands.py` / `capabilities.py` | 重建实验、离线测试、探针 | 没有被 live 循环 import |

结论：**`aqi2` 目前只是“新的身体观察层”，不是 `aqi` 的替代品。** `REBUILD.md` 说“旧游戏 loop 已停止”，但 `daemon.sh` 仍然调用 `brain.py`；当前是预算让它停，不是架构切换。

### 2.3 入口与工具（`mud/` 根目录，27 个 py，2156 行）

- 运行入口：`brain.py`、`daemon.sh`、`inner_tick.py`、`spontaneous.py`、`pilot_run.py`、`aqi2/cli_service.py`
- 观测/工具：`mcp_server.py`、`mcp_qq.py`、`smoke.py`、`audit.py`、`behavior_metrics.py`、`callgraph.py`、`budget.py`
- 学习/整理：`reflect3.py`、`consolidate.py`、`memory_os.py`
- 旧物：`legacy/`（旧登录）、`archive/`（已退役 JSON）、仓库根 `legacy/`（更早的 agent/client）

---

## 3. 运行地图（2026-10-28 17:24–17:30）

### 3.1 进程

| 服务 | 状态 | 证据 |
|---|---|---|
| AstrBot | 运行 | PID 18629，:6185 |
| QQ / NapCat | 运行 | PID 6529 等，:6199 / :6099 |
| Xvfb | 运行 | `:99` |
| 嵌入服务 | 运行 | PID 8102，:8765 |
| CLI 身体 | 运行 | PID 26978，`/tmp/aqi2_cli.sock` |
| inner tick | 运行 | PID 26075 |
| spont | 运行 | PID 9073 |
| pilot | 运行 | PID 20887（每 120s，仅群里有新消息才跑） |
| panel | 运行 | PID 9086，:8770 |
| **daemon（游戏循环）** | **未运行** | `svc.py status`；`/tmp/mud_cycle.log` 最后 16:37 |
| **session.py（旧文件队列）** | **未运行** | 同上 |
| keepalive | 未运行 | `svc.py status`（CLI 模式下本应停） |

### 3.2 体检

`python3 healthcheck.py`（17:24）：

```
QQ进程 ✅ / QQ登录 ❌ (login_phase=reconnecting)
AstrBot ✅ / 适配器 ✅ / 面板 ✅
MUD会话 ❌ / MUD守护 ❌
模型API ✅
```

注意：`status.json` 在 17:19 还是全绿，17:24 就变成上面这样。**体检结果有时效，不能拿旧 `status.json` 当现状。**

### 3.3 预算

```
游戏：507 次 | 入 1,445,224 出 33,124 | 2.061 元（封顶 0.95）
聊天：38 次 | 入 358,331 出 800 | 0.583 元
试点：8 次 | 入 181,050 出 13,000 | 0.140 元
合计 2.784 元（高峰） | 预算 1.0 元
```

`daemon.sh:15-26` 在 `budget.py --check-game` 失败时只写日志并跳过；所以“她不动了”在日志里表现为安静，不是报错。

### 3.4 世界状态的新鲜度

- 最后一次 `brain.py` 日志：16:30（`/tmp/brain.log`）。
- 最后一次主动 QQ：17:01（`spontaneous.py` 写入 `last_proactive_ts`）。
- `world.json` 的 `last_state` 停在 16:29–16:30 的回合；`selfstate.json` 仍每分钟根据这份旧 `world` 刷新。
- 因此：**QQ 里的“近况”可能是旧的，游戏里的“身体”也没有在推进。**

---

## 4. 真相源矩阵（接手必须记住）

| 事实 | 当前真相源 | 写入方 | 备注 |
|---|---|---|---|
| 记忆/知识/技能/事件 | `data/store.db` 的 `docs` 表（1660 行） | `aqi/core/store.py`、`memory_os`、`reflect3` | 有 events 566 / self 240 / plans 238 / skills 207 / facts 199 |
| 当前身体状态 | `mud/world.json` 的 `last_state` | `brain.py:63,321`、`spontaneous.py:96` | **brain 停后不再更新** |
| 当前自我视图 | `mud/selfstate.json` | `inner_tick.py` | 每 60s 用旧 world 重算 |
| 事件流水 | `mud/bus.jsonl` + `world.log` + `store.events` | 多处 | 三套账，字段/读者不同（`MIND_AUDIT.md` 已指出） |
| 人格 prompt | **AstrBot `/opt/astrbot/data/data_v4.db` 的 `personas` 表（id=2, aqi, 1455 字）** | AstrBot WebUI / 手工 | 仓库里只有插件与快照，没有人格正文 |
| 人设定稿 | `/root/Documents/deepseek-harness/default-workspace/人设-定稿.md`（正文约 1000 字） | 人工 | **与线上 1455 字版本不一致** |
| 群聊策略 | `mud/qq_policy.json` + `/opt/astrbot/data/config/linxi_config.json` + `patches/linxi_config.json` | 人工/补丁 | 三处需要同步 |
| 运行凭据 | `mud_creds.json`（已 gitignore）、AstrBot 配置 | 人工 | `napcat.env` 仍在版本库，含 quick login 的 MD5 |
| 预算 | `/tmp/token_usage.jsonl` + AstrBot `provider_stats` | brain/astrbot | `/tmp` 重启即丢 |

---

## 5. 冲突与失真清单

| # | 文档/界面说 | 实际 | 证据 |
|---|---|---|---|
| 1 | `DEV.md`：测试 40 项；`ROADMAP`：78；`QQ_REVIEW`：137；`ARCHITECTURE`：153/164 | **175/175 + 8 个 aqi2 套件** | `DEV.md:32,63`；`mud/ARCHITECTURE.md:66,151`；本轮实跑 |
| 2 | `ARCHITECTURE.md`：105 模块 / 8292 行；`core/worlds.py` 反向依赖 `mind/understand.py` | **130 文件 / 9096 行；无反向依赖、无 import 环** | 本次 AST 扫描；`wc -l` |
| 3 | `REBUILD.md`：旧游戏 loop 已停止 | `daemon.sh` 仍调 `brain.py`；当前停是预算原因 | `mud/REBUILD.md:43`；`mud/daemon.sh:15-26` |
| 4 | `README.md`：启动顺序含“MUD 会话”，改 `session.py` | CLI 模式 `boot.sh` 直接跳过 session | `README.md:20-22`；`mud/boot.sh:3-5`；`mud/SERVICES.md:11` |
| 5 | `ROADMAP.md`：P0/P1 八项全 ✅ | `REQUIREMENTS.md`：20/22 仍“部分/未完成/被静默丢失”（仅 19、20 完成） | `ROADMAP.md:29-78` vs `REQUIREMENTS.md:8-29` |
| 6 | `REQUIREMENTS.md`：`workspace.tick(..., qq=[])`、`heard` 进入游戏决策 | 代码仍是如此，说明“统一心智”未完成 | `brain.py:181`、`brain.py:172,342` |
| 7 | `人设-定稿.md`：不说明来历；被问 AI 用自己方式带过 | 线上 persona：可以直说“我是程序”，不遮掩 | `/root/Documents/deepseek-harness/default-workspace/人设-定稿.md:53-58` vs AstrBot personas id=2 |
| 8 | `smoke.py` 全绿 | 只证明数据“有/新鲜”，不证明进程活着；daemon 停时它仍可全绿 | `smoke.py` 检查项 vs `svc.py status` |
| 9 | `status.json` 17:19 全绿 | 17:24 已三项红；文件是快照 | `status.json` vs 17:24 体检 |
| 10 | 测试不得写真实数据 | 已修 2 个写 `world.json` 的用例；`inner/commitments/intentions/selfstate` 仍会写后恢复 | `mud/tests/test_core.py`；本次修复 |
| 11 | 代码是唯一事实 | 仓库 `mud/*.md` 有约 2230 行，其中大量状态声明已过期；人格正文还在 AstrBot DB | `wc -l mud/*.md` |
| 12 | 单人维护 | 347 commits / 3 天（14/145/188），全部作者 `aqi`；典型的高频重构期 | `git log --format=%ad` |

---

## 6. 风险排序

### P0：会破坏事实或让系统“假活”

1. **身体路径分裂**：`aqi2` CLI 与 `aqi` Body 各连一条 MUD；CLI 不落 `world`，只有 `brain` 落。最新指令是 **CLI-first 完全重建**：让 `aqi2` 成为唯一身体，旧 `aqi` 归档；不再二选一。
2. **预算硬停没有显式状态**：`daemon` 停了，QQ 还在说话，`smoke` 还绿；外部看到的是“她还在”，实际游戏已停。
3. **人格双源**：改 `人设-定稿.md` 不会改线上；改线上也不会回写仓库。必须先定“哪份是正文”。
4. **测试仍会写生产运行态**（world 已修，其余是“写后恢复”）；与 live 进程并发时仍可能覆盖。

### P1：维护性

5. **72 个 `mud` 数据文件（含运行态与 archive）入库**：`world/state/selfstate/affect/...` 每轮都变，`git status` 长期 30+ 改动，真正代码改动被淹没。
6. **文档状态通胀**：ROADMAP 的 ✅ 不可信；AGENTS 要求的 ARCH/RETRO/ROADMAP 本身就在 `mud/` 下且互相矛盾。
7. **死代码/死数据**：`audit.py` 报 12 个无人引用模块、19 个无人引用 JSON（部分是动态加载误报，需要人工复核）。
8. **`napcat.env` 入库**：含 `NAPCAT_QUICK_PASSWORD_MD5`；建议移出版本库并轮换。
9. **事件三套账**：`bus.jsonl` / `world.log` / `store.events`；`MIND_AUDIT.md` 已指出，尚未合并。

### P2：结构性

10. 目标系统四套（objectives/intentions/commitments/tasks）；群上下文四套（group_memory/qq_mind/ambient/chat_summary）。
11. `aqi2` 重建没有明确“替换/共存/退役”的验收标准。
12. 文档缺少权威索引：23 篇 mud/*.md 各自为政；已用 `REQUIREMENTS_LEDGER.md` + 本报告收敛，不再另建维护型索引。

---

## 7. 本次接手已做的事

### 7.1 安装工程 skill

装在用户级 `/root/.dsh/skills`，当前会话已能加载：

| skill 包 | 来源 | 版本 | 用途 |
|---|---|---|---|
| `superpowers`（15 个 skill） | [obra/superpowers](https://github.com/obra/superpowers) | `2ce8aa1` | 计划、执行、调试、验证、TDD、代码评审 |
| `codebase-analysis` | [Ycsyyds/codebase-analysis-skill](https://github.com/Ycsyyds/codebase-analysis-skill) | `7ab93d6` | 反幻觉的代码库梳理，强制 `[VERIFY: file:line]` |
| `code-archaeologist` | [udaybandaru/code-archaeologist](https://github.com/udaybandaru/code-archaeologist) | `fc4bf4c` | git 历史考古：revert、热点、god object、模式漂移 |
| `aqi-learning-gate` | 本项目规则（按 357 条真人消息的失败模式写成） | 本地 | **改代码前强制学习简报**：四源证据 + 方法/skill + ADR + 验证 |
| `spec-kit`（参考副本） | [github/spec-kit](https://github.com/github/spec-kit) | `222a973` | SDD 产物链（constitution → spec → plan → tasks → implement）；只做参考，不往仓库塞模板 |

已用 `code-archaeologist` 扫过 `mud/aqi`：识别到 2 次 revert、170 次近期改动、风险 HIGH；这与 git 日志里的两次 `revert:` 一致。  
`aqi-learning-gate` 已在本会话加载；它把“先学习、再实现”设为硬门槛，详见 `mud/REQUIREMENTS_LEDGER.md` 的 M0。

### 7.2 基线

```bash
export AQI_ROOT=/opt/qqbot AQI_MUD=/opt/qqbot/mud AQI_DATA=$(mktemp -d) AQI_EMBED_DISABLED=1
python3 mud/tests/test_core.py          # 175/175
for t in mud/aqi2/tests/test_*.py; do python3 "$t"; done   # 8 套全过
python3 mud/audit.py                    # 12 个未引用模块、19 个未引用 JSON
python3 mud/smoke.py                    # 10 项全绿（只代表数据层）
python3 mud/budget.py                   # 2.784 / 1.0 元，超支
```

### 7.3 已落的第一处修复

- 文件：`mud/tests/test_core.py`
- 改动：`test_observe_room_isolation()` 与 `test_npc_place()` 改用内存 `runtime` 替身，不再写生产 `mud/world.json`。
- 验证：全量 `175/175` 通过；运行前后 `world.json` 的 **sha256 与 mtime 均未变化**。
- 这符合 `AGENTS.md` 的“测试不得写真实 store/runtime 数据”。

### 7.4 本次工作树变化（未 commit）

| 文件 | 变化 |
|---|---|
| `TAKEOVER.md` | 新增：本报告（第 2 版已按 357 条真人消息校正） |
| `mud/REQUIREMENTS_LEDGER.md` | 新增：需求台账（唯一控制表）+ M0 学习前置 |
| `README.md` | 顶部加入 TAKEOVER / 需求台账指针 |
| `AGENTS.md` | 增加“0. 学习门槛”：无学习简报不许改代码 |
| `mud/tests/test_core.py` | 两个用例改用内存 runtime，不再写生产 `world.json` |
| 用户级 skill | `aqi-learning-gate`（强制学习简报）+ `spec-kit` 参考副本 |
| `mud/aqi2/persist.py` | **P1 新增**：Observation → `world.last_state`（observed_at/source） |
| `mud/aqi2/cli_service.py` | **P1**：每条命令后持久化；响应带 `persisted`/`persist_error` |
| `mud/aqi/mind/selfstate.py` | **P1**：QQ 看到“观测于 N 分钟前” |
| `mud/aqi2/observe/parsers.py` | **P1**：jq 过滤谣言/闲聊，避免把谣言当任务 |
| `mud/aqi2/tests/test_persist.py` | **P1**：内存 runtime 隔离测试；CI 已加 |
| `mud/aqi2/catalog.py` | **P1.1**：139 命令目录 + 2 实测补充；只读/危险分类 |
| `mud/aqi2/observe/parsers.py` | **P1.1**：skills/localmaps/help/date/look NPC/list/ask/move + score 扩展 |
| `mud/aqi2/tests/test_observe_full.py` | **P1.1**：目录 141、parse_status、缺失 parser 回归；CI 已加 |
| `mud/aqi2/result.py` | **P1.3**：`ActionResult.known`；移动/语义问话没证据就不判成败 |
| `mud/aqi2/learn.py` | **P1.3**：只学 known 的动作；help 原文进 actions |
| `mud/aqi/mind/mind.py` | **P1.3**：决策上下文注入命令说明/试过命令/动作经验 |
| `mud/aqi2/tests/test_action_learning.py` | **P1.3**：动作契约与“不写假失败”回归；CI 已加 |
| `mud/aqi2/loop.py` | **P1.4/P1.5**：observe→decide→act→judge→learn；默认 dry-run；live 前预算/时长/失败/socket 门禁；走 CLI socket |
| `mud/aqi2/tests/test_loop.py` | **P1.4/P1.6**：dry-run/移动/ask not_listed；测试不写 production |
| `mud/aqi2/context.py` | **P1.6**：只读 ContextPack（任务/意图/路线/缺口/话题/help/试过） |
| `mud/aqi2/ask.py` | **P1.6**：ask all 发现、回答分类、5s 节流、npc_topics |
| `mud/aqi2/stagnation.py` | **P1.6**：A-B-A-B 警告→第二次停；不强制 |
| `mud/aqi2/tests/test_ask_protocol.py` | **P1.6**：ask 协议/not_listed/目标校验；CI 已加 |
| `mud/aqi2/tests/test_context.py` | **P1.6**：ContextPack 只读；CI 已加 |
| `mud/aqi2/tests/test_stagnation.py` | **P1.6**：停滞误判/停机；CI 已加 |
| `mud/aqi2/tests/test_look_targets.py` | **P1.6**：look 不把聊天/物品当 NPC；CI 已加 |
| `mud/aqi2/cli_body.py` | **P3**：CLIBody，复用旧 Body，只换 socket 传输 |
| `mud/aqi2/cli_brain.py` | **P3**：brain.main + CLIBody；决策/动作仍用 turn/action_runner |
| `mud/aqi2/tests/test_cli_body.py` | **P3**：CLI 身体适配；CI 已加 |
| `healthcheck.py` | **P1**：`MUD会话` 改为 `CLI身体`（cli_service + socket），不再把旧 session 当唯一身体 |

原有 30+ 个运行态文件改动仍在工作树里（`data/store.db`、`mud/*.json`、`status.json` 等），本次**没有**清理、没有提交、没有推送。

---

## 8. 接手顺序（历史校准版）

上一版这里写的是“恢复 daemon 或 aqi/aqi2 二选一”，已被 10-28 09:12 的「直接就用 CLI，把 DSH 接到 CLI 上」推翻。最新方向：**停止旧 aqi 游戏循环，以 aqi2 CLI-first 重建；旧实现归档不删，能力对照达标一条退役一条。**

| 阶段 | 做什么 | 验收 |
|---|---|---|
| **P0 需求基线**（1–2 天） | 以 `REQUIREMENTS_LEDGER.md` 为准，逐条标证据；做旧 aqi→aqi2 能力对照；冻结新功能 | 每条 R 有文件/测试/真实样本；Top 10 断点可复现 |
| **P1 真相层**（第 1 周） | aqi2 成为唯一身体：Observation → `world.last_state`（带 `observed_at`）；DSH 走 CLI socket；人格单一源；体检进程感知；测试隔离。**P1.1–P1.6 冻结；P3 已接 CLIBody + brain/turn；driver lease、解析统一、hp TTL、localmap guidance/出口观察、needs/affect/appraisal、ask absent、生存路线去硬编码/自动 intent 已落地；当前尚武堂水 114/食物 202，jq 帮武师买钢剑/烧刀子；P3 代码已提交 b6f14df，CI 修复 8b91666；新增单身体存活门禁 78d5bfb；CI 修复 f2d9fa5；run 40708389128 success** | 只有一个进程写 world；QQ 读到新鲜状态；无强制行为；地图/记忆仍待接 |
| **P2 QQ 像真人**（第 2 周） | 7 天真实群聊样本；p95 延迟/字数/气泡/接话时机/跨世界问路；2 气泡、无空行、私聊独立、统一语域 | p95 < 10s；无 3 条挤 1 气泡；无群里问游戏路；人工评分达标 |
| **P3 MUD 像真人玩家**（第 3–4 周） | 补全 CLI 观测；world/map → 需求/意图 → 动作 → 结果/反馈 → 记忆；配方原子化；路线承诺；禁源码作弊 | 24h ≤ 1 元；无打转/重复问/渴死；完成一条 jq 链；无强制命令 |
| **P4 动态人设 + 自进化**（第 5 周） | 动作级 + 夜间两级反哺；群友卡；承诺；有限自改先过评测 | 一周后能引用经历/价值；技术话题不污染自我 |
| **P5 退役旧实现 + 跨设备** | 能力对照达标后归档 `brain.py`/旧 aqi；运行态快照/恢复；真机 clone 验证 | 一台设备一个实例；clone 后人设/世界/记忆一致 |

P0 已于 2026-10-28 完成：能力矩阵、外部对照与 ADR-001 见 [`mud/REQUIREMENTS_LEDGER.md`](mud/REQUIREMENTS_LEDGER.md) §9。完整验收、被否决做法、设计张力与工作协议也在台账。本报告不再重复。

---

## 9. 复现与验证命令

```bash
# 代码状态
cd /opt/qqbot && git status -sb && git log --oneline -5

# 服务真实状态（不要只看 status.json）
python3 mud/svc.py status
python3 mud/svc.py health
for p in qq AstrBot Xvfb; do pgrep -af "$p" | head -2; done

# 预算
python3 mud/budget.py
python3 mud/budget.py --check-game; echo $?

# 测试（隔离数据）
export AQI_ROOT=/opt/qqbot AQI_MUD=/opt/qqbot/mud AQI_DATA=$(mktemp -d) AQI_EMBED_DISABLED=1
python3 mud/tests/test_core.py
for t in mud/aqi2/tests/test_*.py; do python3 "$t"; done

# 静态审计
python3 mud/audit.py
python3 mud/smoke.py
```

---

## 10. 证据索引

- 代码结构：`mud/aqi/**`、`mud/aqi2/**`；本报告的行数由 `find ... | xargs wc -l` 得出。
- 运行态：`mud/svc.py status`、`healthcheck.py`、`/tmp/mud_cycle.log`、`/tmp/brain.log`、`/tmp/token_usage.jsonl`。
- 预算：`mud/budget.py`、`mud/daemon.sh:15-26`。
- 世界写入：`mud/brain.py:63,321`、`mud/spontaneous.py:96`、`mud/aqi2/cli_service.py:27-30`、`mud/mcp_server.py:43-45`。
- 人格：AstrBot `/opt/astrbot/data/data_v4.db` 的 `personas` 表（id=2, aqi）；`/root/Documents/deepseek-harness/default-workspace/人设-定稿.md`。
- 测试：`mud/tests/test_core.py`（本次修复 `test_observe_room_isolation`、`test_npc_place`）。
- 文档冲突：`mud/ROADMAP.md`、`mud/REQUIREMENTS.md`、`mud/ARCHITECTURE.md`、`mud/REBUILD.md`、`DEV.md`、`README.md`。
- 需求台账：`mud/REQUIREMENTS_LEDGER.md`（唯一控制表）。

> 维护方式：每次大改后更新本文件顶部的快照时间与基线 commit；不要把“计划”写成“现状”。
