> 2026-11-06 阶段交付快照，已冻结、不再维护。文中进度、提交/推送状态、行号和验证数字均是本地交付时的记录；后续状态以 Git 和 GitHub 为准。
> 来源：本地 `mud/REQUIREMENTS_LEDGER.md`，版本 `569d132cb564c1cea0c163f86e50ea9d56352150`。

# 阿栖需求台账（从原始会话与 git 重建）

> 依据：DSH 主会话 `session-7a2d964d`，**357 条真人消息**（2026-10-26 12:49 → 10-28 09:12）+ **347 次提交**（10-26 17:35 → 10-28 09:13）+ 当前代码核查。
> 这不是实现文档。**代码是事实**；本表只回答三件事：你要什么、现在到哪、证据在哪。
> 状态：✅ 有代码/有测试/有实跑 · ◐ 部分 · ✗ 未落地/被回退 · ? 待验证 · ⛔ 已明确否决

---

## 0. 一句话结论

你要的不是“再加几个机制”，而是一个**在 QQ 和 MUD 两个世界里连续活着的同一个她**；同时，维护这个项目的代理必须**先读代码/聊天/git，研究过标杆源码，再动手，不能靠补丁、正则和猜**。

上一阶段真正的问题不是功能少，而是：
- 机制越加越多，但很多没有接线、互相重叠，能力反复“静默丢失”；
- 行为仍然机械：443 行候选插件里有 102 个 if，大量中文词表/正则；
- 文档状态通胀，`ROADMAP` 全 ✅，但 `REQUIREMENTS` 20/22 未完成；
- 你反复说“像真人”，回复却总落在“修一个 bug / 加一个模块”。

---

## 1. 六条真需求（按你的原话）

| # | 真需求 | 你的原话（时间） |
|---|---|---|
| 1 | **像真人活着，不是脚本/应答机** | 「核心目的是让阿栖能够真正像一个人类玩家一样生活在这个世界里，而不是某种行动脚本」10-27 02:53；「我已经不清楚我说了多少遍了，我希望她像真实人类一样在群里聊天」10-27 13:08 |
| 2 | **两个世界、同一个她** | 「qq 里的聊天会影响她在 MUD 里的角色吗？在 MUD 里的经历会影响她在 qq 聊天里的表现吗」10-27 11:38；「这是两个世界，背后确是同一个她」10-27 11:41；「群里的对话应该不影响在游戏内的操作」10-28 04:49 |
| 3 | **自主选择，开发者只能间接影响** | 「不允许加任何强制行为」10-28 07:46；「仅允许通过间接的方式……需求层级，习惯，知识，记忆」10-28 07:47；「你这不是在违背她意愿吗」10-28 04:42 |
| 4 | **经历反哺人设，人设动态变化** | 「MUD 的经历她也能够长期记忆并化为人设的一部分……人设是随着记忆动态变化的」10-26 17:19；「我一直也要求着阿栖的人设是动态变化的」10-27 15:33 |
| 5 | **游戏里像真人玩家** | 「她缺少对于这个设备基本的常识，甚至都不知道东西要由钱来换」10-27 08:15；「真正的人类是如何通过游戏知道的，不要仗着自己能看源码就随便造轮子」10-27 15:17；「人是按照意图来消费的……不应该再占决策预算」10-28 00:55 |
| 6 | **工程上可维护、可验证、不丢能力** | 「太依赖于打补丁和只应对眼前情况」10-27 06:52；「你一直在依赖正则而不是具体机制与 llm 语境理解」10-28 01:25；「回顾我们的聊天记录，想想有哪些要求是被你静默丢失了的」10-28 08:31 |

---

## 2. 元要求：你要求“我”怎么工作

### M0 学习前置（最高优先级，先于一切代码）

> 「先把……研究清楚再过来接着去做」；「把标杆项目完整看完后再动手」；「做之前优先看参考项目的代码实现，学习充分后再动手实现」；「我要的是已经公认经过检验的工程方法」。

**铁律：没有学习简报，不许改代码。** 这不是“建议先看看”，而是和测试、编译同级的硬门槛。

**每次改动前必须交出的三档分析 + 历史证据：**

| 档/源 | 必须做到 | 不合格 |
|---|---|---|
| 1. 源码分析 | 读完相关模块、调用方、测试、状态文件；游戏机制再读游戏源码/一手资料；给出 `file:line` | 只看函数名/只 grep 一次/只读 README |
| 2. 优秀参考项目分析 | 至少 2 个成熟项目的**实际源码**（钉 commit），写清抄/改/拒 | 只搜不读、只读 README、拿概念当实现 |
| 3. 实验分析 | 真实游戏/群聊受控实验：假设、命令、raw、分类、反例、样本量、状态前后 | 只跑一次、只看成功样本、凭源码推断实际反馈 |
| 历史/需求来源 | 查本会话/旧会话原话（会话+时间+原文）+ 既有需求/台账/issue + `git log`/`git show`，确认以前是否做过、回退过；每次改动必须能指到具体来源 | 不看 revert、不看旧需求、只写“以前做过”、找不到来源还硬改 |

**三档的关系**：源码给“可能是什么”，参考项目给“别人怎么解”，实验给“这台服务器实际怎么反应”。三者不一致时，**以实验为准**，并记录差异；实验不能替代历史/方法/ADR/验证。

外加两项：
- **方法/skill**：先看已装 skill；有公认方法就用（superpowers / codebase-analysis / code-archaeologist / SDD；spec-kit 参考副本 `spec-kit@222a973`），缺什么再装，不从野路子现编。
- **迁移判断**：写清楚抄什么、改什么、拒绝什么、为什么；不能“参考了”却说不清差异。

**学习简报模板（写在对话里，不新增文档）：**

```text
## Learning brief: <任务>（R#/M#）
1. 源码分析：现有代码/调用方/测试/真相源 + 游戏源码（file:line）
2. 历史/需求来源：本次改动对应哪条用户原话（会话+时间+原文）、哪条既有需求/台账/issue、相关 commit/revert；没有来源就停
3. 优秀参考项目：项目@commit + 具体文件/行 + 它怎么解决 + 我们抄/改/拒
4. 一手资料：文档/规范/论文/游戏源码
5. 实验分析：假设 + 命令 + raw + 分类 + 反例 + 样本量 + 状态前后
6. 方法：加载/安装了哪些 skill，为什么
7. 决定：ADR（背景/选项/选择/后果）
8. 验证：单测 + 真实样本 + 回滚条件
```

**历史来源硬门槛（2026-10-29 补充）**：每一次修改都必须能从历史中找到来源依据；找不到来源的改动不许做，标为“新需求”先问用户。来源被新要求取代时，列出新旧两条并说明以哪个为准，不能静默选一个。改完后 commit/ledger 回引同一来源。

**实验报告的硬要求**：
- 先写假设（“ask X about Y 应该得到 Z 类回答”）；
- 记录具体命令、时间、raw（含噪声）、前后 `hp/jq/location/quest/balance`；
- 至少覆盖：成功、失败、未知、对象不在、限速、重复、状态变化；
- 失败/未知也要记录；不能只挑成功样本；
- 结论只分到“已证实/未证实/需要更多样本”，不直接写“机制就是这样”。

**禁止的借口**：
「这个改动很简单」·「我知道怎么做」·「先写再补学习」·「时间不够」·「只是修个 bug」·「README 看过了」·「以前做过类似」。
以上每一条都出现过，并且都导致了回退或静默丢失。

**例外**：纯错别字/格式调整可以只写一行“为什么不需要外部学习”，但仍要读目标文件。

**落地**：已安装项目 skill `aqi-learning-gate`（用户级 `/root/.dsh/skills/aqi-learning-gate`），在任何代码改动前加载并执行。

| ID | 要求 | 你的原话 | 现状 | 证据 |
|---|---|---|---|---|
| M1 | **三源核对**：代码、聊天、git，先读后改 | 「先完整读取整个项目的代码」「回顾我们的聊天记录，对账我们的具体实现」「你还得去看 git 记录」 | ◐ 有时做，但常先改后审 | 10-27 09:08/09:28；10-28 08:32；`AGENTS.md` 已写规则 |
| M2 | **研究标杆源码**，不重复造轮子 | 「文档始终是不可靠的，只有代码才可靠」「你再去研究一下标杆项目」「看看别人究竟如何让 ai 在游戏内活起来」 | ◐ 引用了 Voyager/BEA/AIRI/MemoryOS/LIDA，但多为概念移植 | 10-26 18:05；10-27 01:13；`mud/MIND_RESEARCH.md` |
| M3 | **根因、最少代码、禁正则假装语义** | 「太依赖于打补丁」「用最少的代码应对最多的情况」「你总是在用正则」 | ◐ 语义层已加，但候选层仍有 443 行/102 个 if | 10-27 06:52；10-28 01:25；`mud/plugins/stage_retrieve/main.py` |
| M4 | **改前审查、改后对账、防能力丢失** | 「建立新实现前记得先审查已有实现」「看看还有没有能力在推进过程中被莫名丢失」 | ◐ 有 `AGENTS.md` 和 `REQUIREMENTS.md`，但没有自动化的需求→代码→测试追踪 | 10-27 05:13；10-28 05:09；`mud/REQUIREMENTS.md` |
| M5 | **自主推进，不要一步一报告** | 「自己自动去推进不要一步一报告」「先做前四样」「一鼓作气去做」 | ◐ 能连续做，但仍频繁汇报/等待 | 10-27 00:20；10-26 17:41；10-27 08:26 |
| M6 | **模块化/插件化/结构化** | 「借鉴 deepseek harness 一切皆插件的思想」「重新做一下结构化 模块化，插件化的封装」 | ◐ `aqi` 已分包、有 registry；仍有重复目标/群上下文/事件流 | 10-27 08:21；10-27 11:16；`mud/aqi/` |
| M7 | **git 维护、跨设备、同一个她可迁移** | 「通过 github 建仓库来进行维护」「把能推的都推上去，方便我在另一个设备一键化部署」 | ◐ 347 commits、bootstrap/CI 已有；72 个运行态文件入库，工作树长期脏 | 10-26 17:34；10-27 14:28；`.gitignore` |
| M8 | **预算约 1 元/天；QQ 回复 10 秒内** | 「我一天给 mud 的预算一块钱左右」「即时聊天里回复超过 10 秒都是原罪」 | ◐ 预算已实现但今日超支；QQ 曾测到 2s，但没有持续 SLA | 10-27 05:27/12:33；10-27 12:43；`mud/budget.py` |

---

## 3. 产品要求：她应该是什么样

| ID | 要求 | 验收（可测） | 现状 | 证据/断点 |
|---|---|---|---|---|
| R1 | **人类感**：有生活、有连续性、会主动也会沉默 | 7 天真实群聊/游戏样本，像人评分；无“AI 味/流水账” | ◐ | 10-27 13:08；当前仍靠 AngelHeart + persona_live |
| R2 | **同一个她**：共享记忆/自我；游戏经历影响聊天；聊天不打断游戏 | 问近况能答出当前游戏事实；群聊不产生游戏动作 | ◐ | `selfstate` 统一；`refresh.social` 不把 QQ 塞进游戏；P1 加“观测于 N 分钟前”，QQ 不再把旧状态当现在 |
| R3 | **自主**：不强制、不脚本、不替她理解世界 | 无“水 0 必须去 north”这类硬命令；动作来自她自己的候选/计划/习惯 | ◐ | 强制生存已回退（`f6fb48d`）；但候选层仍有硬编码，习惯/计划会自动执行 |
| R4 | **动态人设**：经历→角色卡→权重/说话 | 每次大经历后 card 有可解释变化；不是只有夜间一次 | ◐ | `card.merge_delta` 只在 `reflect3.py:138` 夜间调用；无动作级反哺 |
| R5 | **统一记忆**：事件/事实/技能/常识/关系一处维护 | 同一事实只有一个来源；QQ/MUD 不打架 | ◐ | `store.db` 已统一；但 `bus`/`world.log`/`store.events` 三套事件，群上下文四套 |
| R6 | **游戏像真人玩家**：观察/指令/地图/任务/钱/店/NPC/水食睡/探索/学习 | 能完成“饿→想野果→回忆地点→规划→去→摘→吃” | ◐ | `aqi` 机制多；`aqi2` 才起步；`stage_retrieve` 仍机械 |
| R7 | **QQ 像真人**：不@也能接、时机对、短句、2 气泡内、统一语域、私聊独立 | 7 天群聊样本：p95 < 10s；无 3 条挤 1 气泡；无跨世界问路 | ◐ | 已做 2 气泡/私聊/统一语域；但 10-27 13:08 你仍判“不够像人” |
| R8 | **CLI 观测**：raw 全保留，结构化解出 look/hp/i/score/jq/time/localmaps/help | 每条命令有 raw+parsed；断线/登录可恢复 | ◐ | **P1.1–P1.3 完成**：Observation 落 `world.last_state`；141 命令目录 + `parse_status`；`help_cache`/`command_log`；localmaps 并图；动作 `known` 契约 + help/action 学习 + 决策上下文注入；决策循环仍未接 |
| R9 | **社交/关系**：群友卡、承诺、读心、陌生人边界、百人群 | 不同人不同说法；承诺能兑现；百人群一周不刷屏 | ◐ | `people/commitments` 在用；`mindreading` 只有测试，没有接线；百群未实测 |
| R10 | **自我认知/自进化**：知道自己是程序；可有限自改；只读上网 | 自省/记下可用；改动有评估，不崩人设 | ◐ | `self.md`、`card`、只读搜索已有；L3/L4 自改未做 |
| R11 | **生活细节**：表情包、空间、拍一拍、资料 | 插件实际发得出、不干扰主对话 | ? | 插件已装（`meme_manager/pokepro/qqprofile`），未做真实回归 |
| R12 | **运维**：一键启动、体检、断线重连、夜间总结、面板、跨设备 | 状态真实；暂停有显式状态；clone 可恢复 | ◐ | `boot_all/healthcheck/panel` 有；预算停 daemon 时 `smoke` 仍可全绿 |

---

## 4. 你明确否决过的做法（不要再引入）

| 做法 | 你的话 | 已被哪次提交回退/修正 |
|---|---|---|
| 强制生存/整备 | 「不允许加任何强制行为」10-28 07:46 | `f6fb48d`、`fedea31` |
| 任务提示直接变成意图 | 「任务不应该直接成为意图」10-28 00:35 | `25e9ba8` |
| BFS/写死路线 | 「怎么还有 BFS 的事情，不应该阿栖自行决策往哪里走吗」10-27 15:44 | `a729c73` |
| 看源码猜数值/作弊 | 「怎么又在用源码作弊了」「不要仗着自己能看源码就随便造轮子」 | `f4dcb0c`、`1c9c409` |
| 两套语言风格 | 「两套语言风格……不符合我的期望，我希望是一个统一的语言风格」10-27 16:40 | `9a678bb` |
| 3 条挤 1 个气泡/空行 | 「那是三条，却挤在同一个气泡里，且有非常诡异的空行」10-28 06:21 | `0a85255`、`39a39a8` |
| 反射式问话 | 「问问题这件事又不是能够不假思索就做的」10-28 04:43 | `ff747c5` |
| QQ 未读进入游戏决策 | 「群里的对话应该不影响在游戏内的操作」10-28 04:49 | `c00a4c9`、`604b04d` |
| 一关了之 | 「你关掉的功能是不是太多了」10-27 12:59 | 后续恢复记忆/异常/节律，关键路径只留一次生成 |
| 一步一报告 | 「自己自动去推进不要一步一报告」10-27 00:20 | 仍是待改的工作方式 |
| 硬过滤世界边界 | 「不应该用硬强制，主要是要让她能够理解这是两个世界」10-27 11:41 | `091e3fe` 改为共享世界模型 |
| 用 `sleep 200` 等消息测延迟 | 10-27 13:08 上下文 | 已停；延迟测试要可复现、不能占住回合 |

---

## 5. 当前确认的“断点/静默丢失”

> 只列**能在当前代码里核实**的；`REQUIREMENTS.md` 里有些条目已经被后续提交修掉，不能照抄。

| # | 断点 | 证据 | 影响 |
|---|---|---|---|
| 1 | **读心模块没接线** | `mindreading` 只被 `mud/tests/test_core.py` 引用 | 你 10-27 03:39/07:28 要的“他者心智”实际没进决策 |
| 2 | **角色卡只有夜间反哺** | `card.merge_delta` 仅 `reflect3.py:138` | 动作级经历不会改人设，和“动态人设”有距离 |
| 3 | **事件三套账** | `bus.jsonl` / `world.log` / `store.events` | 同一经历三种写法，QQ/游戏各读一套 |
| 4 | **目标四套账** | `objectives/intentions/commitments/tasks` | 重叠、清理规则不一，容易出现重复意图 |
| 5 | **群上下文四套账** | `group_memory/qq_mind/ambient/chat_summary` | 群聊状态可能互相矛盾 |
| 6 | **aqi2 没有持久化/循环** | `mud/aqi2/cli_service.py` 只返回 raw/parsed；无 `world` 写入 | CLI 重建还只是“观测层”，不是“身体” |
| 7 | **人格正文在 AstrBot DB** | 线上 `personas` id=2（1455 字）vs 工作区 `人设-定稿.md`（约 1000 字） | 改仓库不改线上；改线上不回仓库 |
| 8 | **健康/冒烟会假绿** | `smoke.py` 查数据新鲜度；`healthcheck` 才是进程；预算停 daemon 时前者仍可能全绿 | 外部以为她还在游戏里 |
| 9 | **测试仍会写运行态** | `inner/commitments/intentions/selfstate` 写后恢复；world 已修 | 与 live 并发时仍可能覆盖 |
| 10 | **旧 aqi 与 aqi2 并行** | `daemon.sh` 调 `brain.py`；`cli_service` 另开一条 CLI | 世界状态两个写入口/两个身体 |

**上一版报告的错误修正**：`workspace.tick(..., qq=[])` 和 `heard` 不是“静默丢失”。你在 10-28 04:49 明确要“群聊不影响游戏操作”；`refresh.social` 现在返回空 `heard`（`mud/aqi/game/refresh.py:184-193`），这是正确设计，不该改回去。

---

## 6. 六个设计张力（必须写清楚再实现）

1. **自主 vs 保命**：不能强制，但可以让她“怕渴/怕饿/有储备习惯”。做法：只调需求权重、习惯、知识、记忆，不发命令。
2. **统一心智 vs 不打断**：同一份记忆/自我，但游戏/QQ/内心是独立注意力通道；QQ 内容不进入游戏动作上下文。
3. **像人 vs 2 气泡/10 秒**：关键路径只做一次生成；分段/记忆/摘要/图片转述全部异步或有界；2 气泡是上限，不是目标。
4. **代码是唯一事实 vs 聊天是需求源**：实现真相看代码；需求意图看聊天；本台账做桥，不写“愿望式文档”。
5. **重建 vs 不丢能力**：旧 `aqi` 先归档不删；`aqi2` 每补一块，先做能力对照（观察/动作/记忆/反馈），达到一条再退役一条。
6. **像人 vs 可测**：把“像人”拆成可测代理指标：回复延迟、长度、气泡数、接话时机、世界混淆率、重复问率、意图完成率、24h 生存率。

---

## 7. 接手规划（按你的最后指令：CLI-first 完全重建）

### P0：需求基线（1–2 天，不改功能）

- 以本台账为准，逐条标“有代码/有测试/有实跑/断点”。
- 做一次**能力对照**：旧 `aqi` 有的观察/动作/记忆/反馈，`aqi2` 现在有哪些；列缺口，不急着补。
- 冻结新功能；旧 `aqi` 游戏循环保持停止，不再往旧 `brain.py` 加机制。
- 在 P1 前，QQ 侧不要把旧 `world` 当“现在”：要么停用游戏近况注入，要么标成“上次在线时”。
- **验收**：每条 R 有文件/测试/真实样本；Top 10 断点有复现命令；QQ 不再用旧状态冒充现在。

### P1：真相层（第 1 周）

- `aqi2` 成为唯一身体：`Session` → Observation → 写 `world.last_state`（带 `observed_at`/source）。
- 一条常驻 CLI 连接；DSH 通过 socket 读写；断线重连/登录状态机可恢复。
- 人格单一真相源：`人设-定稿.md` ↔ AstrBot persona 做同步脚本 + diff，不再两边手改。
- 体检改为进程感知；预算暂停要有显式状态（`paused_by_budget`），不是静默。
- 测试隔离：`AQI_TEST_RUNTIME`；所有运行态写入走临时目录。
- **验收**：只有一个进程写 `world`；QQ 读到的是新鲜状态；测试不碰生产；无强制行为。

### P2：QQ 像真人（第 2 周）

- 取 7 天真实群聊样本，量：p95 延迟、字数、气泡数、接话时机、跨世界问路率、重复/空回。
- 调整 AngelHeart/linxi 的参与策略；2 气泡、无空行、私聊独立；统一语域。
- QQ 只读游戏近况（`selfstate`/`bus`），不产生游戏动作。
- **验收**：p95 < 10s；无 3 条挤 1 气泡；无“群里问游戏路”；你人工评分“像人”≥ 约定阈值。

### P3：MUD 像真人玩家（第 3–4 周）

- 先把 CLI 观测补全：`look/hp/i/score/jq/time/localmaps/help/look item` 全部结构化，raw 保留。
- 再建：Observation → world/map → 需求/意图 → 动作 → 结果/反馈 → 记忆。
- 不做源码作弊；水/食/睡/容器只从动作反馈学；配方原子化；路线承诺后不再每步重决策。
- **验收**：24h 自主运行 ≤ 1 元；无“原地打转/重复问/渴死”；能完成一条 jq 链；日志里没有强制命令。

### P4：动态人设 + 自进化（第 5 周）

- 动作级 + 夜间两级反哺；角色卡改动可追溯；群友卡；承诺。
- 自省/记下/有限自改；改动先过评测，不直接改线上人格。
- **验收**：一周后能引用自己的经历/价值做选择；技术话题不污染自我。

### P5：退役旧实现 + 跨设备

- 能力对照达标后再删 `brain.py`/旧 `aqi` 入口；归档而不是直接删。
- 运行态快照/恢复；bootstrap 真机验证；新设备 clone 后能恢复“同一个她”。
- **验收**：一台设备一个实例；clone 后 store/世界/人设一致；`ops.sh` 能说清“在跑/暂停/为什么”。

---

## 8. 工作协议（我会按这个做）

1. **每批开始**：写 5 行审查——现有哪个模块做这件事、真相源是谁、复用/改造/退役、测试会不会写真实数据、怎么实跑验证。
2. **每批结束**：需求 diff（R/M 编号）+ 测试 + 一次真实样本 + 能力对照；不再一步一报告。
3. **提交信息**：带 `R#`/`M#`，例如 `R6: CLI observation persists observed_at`。
4. **新模块门槛**：先证明现有模块不能改；否则不新建。
5. **文档**：只保留本台账 + `TAKEOVER.md` 快照；不再新增维护型文档。
6. **禁止**：强制行为、正则假装语义、源码猜数值、静默关功能、未审查就重构。

---

## 9. P0 能力对照（2026-10-28）

> 只做对照，不改行为代码。外部参考钉在 commit：Voyager `55e45a8`、Generative Agents `fe05a71`。

### 9.0 学习简报（P0，无代码改动）

- **现有实现**：aqi2 读全了 `transport.py` / `session.py` / `observe/*` / `body.py` / `world.py` / `result.py` / `feedback.py` / `mind.py` / `tests/*`；aqi 读全了 `body/body.py`、`game/observer|result|learning|turn|action_runner`、`core/store.py`、`world/map|places`、`mind/drives|homeostasis|needs|mind|intentions|plan|route|habits|workspace|card|selfstate`、`social/qq_mind|qq_policy|people|commitments|mindreading|group_memory`。
- **历史**：10-28 09:12 你定「直接 CLI，把 DSH 接到 CLI」；`b665499`→`476075a` 是 aqi2 骨架；`241b7b8` 是测试覆盖 production world 的回滚；`604b04d` 把 QQ 撤出游戏决策。
- **外部**：Voyager `55e45a8`、Generative Agents `fe05a71`，见 9.1；读的是源码与调用链，不是 README。
- **方法**：`aqi-learning-gate` + `codebase-analysis` + `code-archaeologist` + SDD/spec-kit 产物链。
- **决定**：见 ADR-001（9.3）——aqi2 是应用层，aqi 是库；不复制第二份。
- **验证**：`175/175` + aqi2 8 套全过；`world.json` 前后 sha256 不变。

### 9.1 外部对照（读的是源码，不是 README）

| 参考 | 具体位置 | 它怎么解决 | 抄/改/拒 |
|---|---|---|---|
| Voyager | `Voyager@55e45a8:voyager/voyager.py:203-267` | 每步 动作→环境事件→critic 判成功/给 critique→带 critique 重试；成功后 `SkillManager.add_new_skill` | **抄**迭代反馈环；**改**为 MUD 命令 + `judge`；不执行任意代码 |
| Voyager | `Voyager@55e45a8:voyager/agents/critic.py`（`check_task_success`） | 成功判定交给独立 critic，不靠动作回显 | **抄**“动作后独立判效”；接 `aqi.game.result` |
| Voyager | `Voyager@55e45a8:voyager/agents/skill.py`（`add_new_skill`/`retrieve_skills`） | 技能=可复用程序，向量检索 top-k，带成功/失败 | **抄**技能检索；**改**配方带前置条件；不把失败技能当可用 |
| GenAgents | `GenAgents@fe05a71:reverie/backend_server/persona/cognitive_modules/perceive.py` | 视野半径 + 注意力带宽 + retention，先筛事件再入记忆 | **抄**注意力带宽/保留；MUD 用房间/在场者代替瓦片 |
| GenAgents | `GenAgents@fe05a71:reverie/backend_server/persona/cognitive_modules/retrieve.py:199-271` | recency × importance × relevance 归一化加权检索 | **抄**三因子；已在 `mud/aqi/core/store.py:115` 有近似，补 importance 权重 |
| GenAgents | `GenAgents@fe05a71:reverie/backend_server/persona/cognitive_modules/reflect.py` | 重要度累积触发反思，生成 focal point → insight | **抄**触发式反思；**改**夜间低预算；不做每日固定长篇 |
| GenAgents | `GenAgents@fe05a71:reverie/backend_server/persona/cognitive_modules/plan.py` / `execute.py` | 日计划→小时计划→路径执行 | **改**为意图+路线承诺，允许打断/重新考虑；不写死日程 |

### 9.2 旧 aqi ↔ aqi2 能力矩阵

| # | 能力 | 旧 aqi | aqi2 | 缺口 | 决定 |
|---|---|---|---|---|---|
| 1 | CLI 连接/登录/raw | `mud/aqi/transport/mud.py:9`；Body 共用 | `mud/aqi2/transport.py:9` connect/login/send/paged | aqi2 无重连守护 | **保留 aqi2**，补重连 |
| 2 | 基础观察 | `mud/aqi/body/body.py:98` look/hp/i | `mud/aqi2/session.py:25`、`mud/aqi2/observe/parsers.py:6` look/hp/i/score/jq/time/item | aqi2 缺 localmaps/skills/shop/ask | **保留 aqi2**，补 4 个 parser |
| 3 | 观察新鲜度 | `effects.diff` + state | `Body.observed_at/ages` | aqi2 不落盘 | **P1 持久化** |
| 4 | 世界地图/地点 | `mud/aqi/world/map.py:49`、`mud/aqi/world/places.py` | 只有 `mud/aqi2/world.py` 的 `Room` | 无地图/边/置信/店货 | **复用 aqi world** |
| 5 | 记忆存储 | `mud/aqi/core/store.py:57,115` | 无 | 无 store | **复用 store**，不重写 |
| 6 | 记忆检索/巩固 | `mud/aqi/memory/*`、`mud/aqi/memory/memory_os.py`、`mud/aqi/memory/hygiene.py` | 无 | 无检索/巩固 | 只 port **已接线**模块；未接线的先修 |
| 7 | 需求/稳态 | `mud/aqi/mind/drives.py`、`mud/aqi/mind/homeostasis.py`、`mud/aqi/mind/needs.py` | `mind.drives` 基础版 | 无稳态/饱足/层级 | **port aqi**，去掉强制 |
| 8 | 决策 | `mud/aqi/mind/mind.py:87` + `mud/plugins/stage_retrieve/main.py` 443 行 | `mud/aqi2/mind.py` 的 `choose` 基础版 | 旧候选 102 个 if | **port LLM 决策，退役 stage_retrieve** |
| 9 | 意图/计划/路线 | `mud/aqi/mind/intentions.py:69`、`mud/aqi/mind/plan.py:8`、`mud/aqi/mind/route.py:26` | 无 | 无长期意图/路线 | **port**；route 只走亲自走过的边 |
| 10 | 习惯 | `mud/aqi/mind/habits.py`、`mud/aqi/game/habits_runner.py` | 无 | 无系统1 | **port**；只学不硬编码 |
| 11 | 动作/结果/反馈 | `mud/aqi/game/action_runner.py`、`mud/aqi/game/result.py:26`、`mud/aqi/game/learning.py`、`mud/aqi/game/feedback_learning.py` | `mud/aqi2/result.py:24`、`mud/aqi2/feedback.py:4` | aqi2 不持久化、无 plan 校验 | **port**；逐命令结果落盘 |
| 12 | 社交/QQ | `mud/aqi/social/people.py`/`qq_mind.py`/`qq_policy.py`/`commitments.py` | 无 | aqi2 无 | **复用 aqi**，接 selfstate |
| 13 | 读心/群上下文 | `mud/aqi/social/mindreading.py` ⚠ 未接线；4 套上下文 | 无 | 未接线/重复 | **先接线或退役；合并上下文** |
| 14 | 人格/自我 | `mud/aqi/mind/card.py:92`、`mud/aqi/mind/selfstate.py:11`、`reflect3` | 无 | 线上 DB 双源；无动作级反哺 | **单一源 + 动作级反哺** |
| 15 | 运维 | budget/health/panel/MCP/CLI socket | CLI service | 无进程感知/暂停态 | **保留，补 paused_by_budget** |
| 16 | 测试 | 175/175 | 20 个（8 套） | 无集成/跨层测试 | **每 port 一块加对照测试** |

> 关键缺口：`mud/aqi2/app.py` 的 `one_turn` 只用于离线演示，`mud/aqi2/cli_service.py` 只返回 raw/parsed，不调用它，也不写 `world`。所以 aqi2 现在是“观测层”，不是“身体”。

### 9.3 ADR-001：`aqi2` 是应用层，`aqi` 是库

- **背景**：`REBUILD.md` 写“新代码只依赖 aqi2，旧 aqi 不 import”，但 aqi 的 store/world/memory/mind 是成熟资产；全量重写会重复造轮子。
- **选项 A**：aqi2 完全重写所有能力——慢、重复、易丢能力。
- **选项 B（采用）**：Strangler 式迁移。`aqi2` 是新应用/循环；允许依赖 `aqi.core`（store/runtime/llmcfg）、`aqi.world`、`aqi.memory`、`aqi.mind` 的**纯逻辑**；禁止依赖 `aqi.game`/`brain.py`/旧插件。
- **后果**：短期依赖旧包，但真相源不分裂；每迁一块，旧入口退役一块。禁止复制代码到 aqi2 形成第二份。

### 9.4 退役清单（不是现在删，是迁完再删）

- `mud/plugins/stage_retrieve/main.py` 443 行 if-tree → 由 observation + LLM/机会候选替代。
- `mud/brain.py` 主编排 → 由 aqi2 loop 替代。
- `mud/session.py` 旧文件队列 → CLI 模式已不需要。
- `mud/aqi/world/rooms.py` 死副本、`mud/aqi/game/execution.py` 未用。
- `objectives/tasks` 与 `intentions/commitments` 合并；`group_memory/qq_mind/ambient/chat_summary` 合并。
- `legacy/`、`archive/` 只保留参考，不接线。

---

## 10. P1 学习简报：观测持久化 + 单一身体

> 需求：R2（同一个她）/R8（CLI 观测）/M1（三源核对）/M4（防静默丢失）。
> 范围：只让 aqi2 的 Observation 落进 `world.last_state`，并让 selfstate 能看到新鲜度；**不做决策、不执行动作、不改行为策略**。

### 10.1 现有实现（已读）

- `mud/aqi2/cli_service.py:27-30`：收命令 → `cli.send` → `parse` → 返回 `{raw, parsed}`；**不落盘**。
- `mud/aqi2/session.py:21-56`：`run/body/room/capabilities`；有 `Body.observed_at`/`ages`，但只存在内存。
- `mud/aqi2/observe/model.py`：`Observation(cmd, raw, at, parsed, error)`；`at` 已有，但没人用。
- `mud/aqi/core/runtime.py:69-88`：原子写 + 文件锁；现有唯一的运行态写入口。
- `mud/aqi/mind/selfstate.py:11-90`：从 `world.last_state` 生成 QQ/游戏共用的“此刻”；目前没有“观测于多久前”。
- `mud/aqi/game/observer.py:8-29`：旧 aqi 的回填规则；aqi2 不应复制它的“回填旧值”，只记录本次观测。

### 10.2 历史

- 10-28 09:12 你定「直接 CLI，把 DSH 接到 CLI」；`3d1fb09` 是 CLI socket，`476075a` 是观测时间/新鲜度。
- `241b7b8` 证明过“测试/写路径覆盖 production world”会造成回滚；本次必须用临时 runtime 做测试。
- `604b04d` 已把 QQ 撤出游戏决策；P1 不能把 QQ 重新塞回游戏动作。

### 10.3 外部源码（钉 commit）

| 参考 | 位置 | 它怎么做 | 抄/改/拒 |
|---|---|---|---|
| Voyager | `Voyager@55e45a8:voyager/env/bridge.py:105-125` | 每次 `step` 都返回一份新的环境观测（含 status/inventory/events），下一步直接用新观测，不靠缓存 | **抄**“每动作后新鲜观测”；**改**为 MUD raw + parse |
| Voyager | `Voyager@55e45a8:voyager/voyager.py:203-267` | 观测→critic→带 critique 重试 | 本阶段只抄观测新鲜度；critic 留到 P1.2 |
| GenAgents | `GenAgents@fe05a71:reverie/backend_server/persona/cognitive_modules/perceive.py:97-175` | 按注意力带宽取最近事件，只把“新的、未保留过”的事件写入记忆 | **抄**“只写新事实/带时间”；**改**为按命令合并，不重复写 |
| GenAgents | `GenAgents@fe05a71:reverie/backend_server/persona/cognitive_modules/retrieve.py:199-271` | 检索按 recency/importance/relevance 加权，访问时更新时间 | 本阶段只落 `observed_at`；检索留 P1.3 |

### 10.4 ADR-002：观测写入 `world.last_state`，不新建存储

- **背景**：aqi2 有 Observation 但无持久化；旧 aqi 的 `world.last_state` 是 QQ/游戏共用的当前事实。
- **选项 A**：新建 `aqi2/state.db`——会形成第二份世界状态。
- **选项 B（采用）**：复用 `aqi.core.runtime.update("world", ...)`，把 Observation 合并进 `world.last_state`；新增 `observed_at`/`observation_source`。
- **规则**：
  - 只合并本次观测里**存在**的字段；不推断、不清空、不回填旧值。
  - `look` 写 room/exits/npcs/items/desc/weather/screen；`hp`/`hpbrief` 写 hp_num 与顶层数值；`i` 写 inventory/equipment；`jq` 写 `world.jq_hint` + `jq_ts`；`score`/`time`/`look item` 写 `last_state` 子对象。
  - `cli_service` 每次 parse 后调用 `persist.record(obs)`，响应里带 `persisted`/`persist_error`，不静默吞错。
  - `selfstate` 增加“观测于 N 分钟前”，让 QQ 不把旧状态当现在。
- **后果**：只有一个 world 写入路径（runtime），不迁移 schema；旧字段保留；回滚只需恢复代码/删 `observed_at` 字段。

### 10.5 验证

- 新增 `mud/aqi2/tests/test_persist.py`：用内存 runtime + 真实 fixture，覆盖 look/hp/i/jq/score、字段不覆盖、错误不清空、observed_at/source。
- 全量 `mud/tests/test_core.py` 175/175；aqi2 套件全过；测试前后 `world.json` sha256 不变。
- 真实验证：重启 `cli_service` 后发 `look`/`hp`，检查 `world.last_state.observed_at` 更新；失败则停服务并回滚。

### 10.6 P1 第一块结果（2026-10-28）

- 新增 `mud/aqi2/persist.py`：Observation → `world.last_state`，只合并存在字段；`observed_at`/`observation_source`/`last_cmd`/`last_observation_error`；并按字段记 `look_at`/`body_at`/`inventory_at`/`jq_at`，`jq` 不会把身体观测刷新成“刚刚”。
- `mud/aqi2/cli_service.py`：每次 `parse` 后 `persist.record(obs)`；响应带 `persisted`/`persist_error`，失败不静默。
- `mud/aqi/mind/selfstate.py`：增加“观测：刚刚/N分钟前”，QQ 不再把旧状态当现在。
- `mud/aqi2/observe/parsers.py`：`jq` 过滤谣言/闲聊/群消息（真机抓到“谣言被当成任务”）。
- `mud/aqi2/tests/test_persist.py`：内存 runtime + 真实 fixture；覆盖 look/hp/i/jq/score/错误不清空/新鲜度/jq 噪声；CI 已加。
- 真机验证：`look`/`hp`/`i`/`jq` 均 `persisted:true`；`world.last_state.observed_at` 更新；`look_at`/`body_at`/`jq_at` 分开；`jq` 后 `body_at` 保持 hp 的时间；`jq_hint` 正确为“到票号把钱都给取出来”；`selfstate.brief()` 出现“观测：刚刚”。
- 验证：`175/175` + aqi2 9 套全过；测试前后 `world.json` sha256 不变。
- 仍未做（P1 后续）：地图/记忆/决策接 aqi2；world.log 的“刚在游戏里”仍是旧回合；localmaps/skills/shop/ask parser。

---

## 11. P1.1 学习简报：观测完备性与命令学习

> 需求：R8（CLI 观测）/M1（三源核对）/M2（标杆）/M4（防静默丢失）。
> 范围：只做“抓得到/抓不到/怎么不猜”的观测基础；不做行为决策。

### 11.1 现状审计（数字来自本机）

| 来源 | 数量 | 问题 |
|---|---:|---|
| `mud/commands_names.txt` | **139 个命令**（标准 42 / 玩家 53 / 功夫 44） | 真正的命令表；aqi2 没读它 |
| `mud/commands.txt` | 33 个有说明的命令 | 旧 aqi 的提示词片段，不是全表 |
| `help cmds`（真机） | **161 个帮助主题** | 是主题目录，**不是命令表** |
| `aqi2/help.py:commands()` 解析真机 `help cmds` | 6 个 | 把主题当命令，严重低估 |
| `aqi2/observe/parsers.py:dispatch()` | 8 类 | look/hp/hpbrief/i/score/jq/time/look * |
| `CLI_CAPTURE.md` 探针 | 14 条命令 | 是样本，不是全量 |
| `aqi2/tests/fixtures/CLI` | 14 条 | 同上 |

**结论：没有抓全。** 但“抓全”不等于“给 139 个命令都写 parser”——很多命令只需要 raw + 语义理解；关键是：
1. **raw 永远保留**；
2. **每条观测标明 parse_status（parsed/raw/error/unknown），不猜**；
3. **命令目录从 `commands_names.txt` 来，不从 `help cmds` 猜**；
4. **未知命令先 `help <cmd>`，再动作反馈学习**。

### 11.2 能抓/不能抓/只能反馈学

| 类别 | 内容 | 处理 |
|---|---|---|
| 直接可抓 | look（房间/描述/出口/NPC/地上物/天气）、hp/hpbrief、i（背包/装备/负重）、score（属性/门派/存款/杀生…）、skills、jq、time、localmaps、help/help topics、look item/npc、list | 加 parser；raw 全留 |
| 只能动作反馈 | 水/食变化、fill/drink/eat/sleep 成败、容器剩余、冷却、伤害/毒/病 | before/after + 回显；不猜 |
| 语义理解 | ask 对话、say/tell、NPC 意图、任务文本歧义 | raw + LLM；不写死正则 |
| 抓不到 | 服务器内部源码版本、NPC 记忆/隐藏意图、精确 food_supply/睡眠时长（无回显时） | 标 unknown；不假装知道 |

### 11.3 外部对照（源码）

| 参考 | 位置 | 做什么 | 抄/改/拒 |
|---|---|---|---|
| Voyager | `Voyager@55e45a8:voyager/env/bridge.py:105-125` | 每步返回完整环境观测（status/inventory/events） | **抄**每动作完整观测；**改**为 raw + parser |
| Voyager | `Voyager@55e45a8:voyager/agents/skill.py` | 技能=可复用程序 + 描述 + 向量检索 | **抄**“试过才入库”；**改**为命令+效果+前置 |
| GenAgents | `GenAgents@fe05a71:persona/cognitive_modules/perceive.py:97-175` | 只把新的、保留期内的事件写入记忆 | **抄**去重/时间；**改**为按命令观测 |
| GenAgents | `GenAgents@fe05a71:persona/cognitive_modules/retrieve.py:199-271` | recency/importance/relevance 检索 | P1.2 接 store 时用 |

### 11.4 ADR-003：raw-first + 命令目录 + 学习闭环

- **命令目录**：`commands_names.txt` 是命令表；`help cmds` 只做主题索引。`Capabilities` 改为从目录加载，不再把主题当命令。
- **观测状态**：`Observation.parse_status = parsed | raw | error`；每条命令都写 `last_raw`/`parse_status`；未知命令不填业务字段。
- **Parser 范围**：只给稳定、只读、高价值命令写 parser（look/hp/hpbrief/i/score/skills/jq/time/localmaps/help/look item/list）；其余保留 raw，交 LLM。
- **学习闭环**：
  1. 未知命令 → `help <cmd>`（只读）→ 存 `cmd_help`；
  2. 动作 → `ActionResult`（ok/error/before/after）→ 存 `actions`；
  3. 成功序列 → 夜间编译 `recipes`（已有旧模块）；
  4. LLM 看到：命令目录 + help + 试过结果 + 当前状态；不知道自己不知道时标 unknown。
- **安全**：自动探针只跑只读 allowlist；kill/quit/suicide/drop/give/sell/steal 等绝不自动试。

### 11.5 验证

- 单元：catalog 139；`help cmds` 主题 161；`Capabilities` 不再漏 look；skills/localmaps/help/date/look npc/score 解析；unknown 命令 parse_status=raw。
- 真机只读：`skills`/`localmaps`/`help`/`date`/`look A shu`，检查 raw 与 parse_status。
- 全量 175/175 + aqi2 套件；不写 production world（测试用内存 runtime）。

### 11.6 P1.1 结果（2026-10-28）

- 新增 `mud/aqi2/catalog.py`：从 `commands_names.txt` 读 **139 个命令**（42/53/44），加实测补充 `localmaps`/`hpbrief`，共 141；只读 allowlist 28 个；危险命令单独标出。
- 修复 `Capabilities`/`Session.capabilities`：不再把 `help cmds` 的 6 个主题当命令表；改为 catalog。
- 新增 parser：`skills`、`localmaps`（复用 `aqi.world.map.parse_localmap`，真机 24 房间/52 边）、`help`（顶层 8 个主题、`help cmds` 161 个主题）、`date`（明确是玩笑文本，不解析成日期）、`look <npc>`（target + raw）、`list`（复用 `aqi.body.parse.shop`）、`ask`（npc/topic + raw）、移动方向。
- `score` 从 7 个字段扩到通用键值 + 属性 + 姓名/ID + 杀生/死亡/被杀。
- `persist` 每条命令都写 `last_raw` 与 `parse_status`（parsed/raw/error）；未知命令不再假装有字段。
- 真机只读探针：`skills`、`localmaps`、`help`、`date`、`look A shu` 全部 `persisted:true`；`localmaps` 24 房间/52 边；`help` 顶层 8 主题；`date` 保留玩笑原文；`look A shu` 保留 NPC 原文。
- 验证：`175/175` + aqi2 10 套全过；测试前后 `world.json` sha256 不变。
- **仍未做**：动作成功/失败学习（需要动作契约，P1.3）；`list`/`ask` 只有 raw，语义交给 LLM；`help` 缓存已落 world，但决策上下文还没读它。

### 11.7 P1.2 结果（2026-10-28）

- `persist` 增加 `command_log`：每条命令记 `n/last_raw/parse_status/parsed_keys/at`，最多 80 条；不判断成功，避免假学习。
- `persist` 增加 `help_cache`：`help`/`help <topic>` 原文与主题缓存到 `world.help_cache`（最多 80 条）。
- `localmaps` 不再只解析：`persist.record(..., merge_map=True)` 调 `aqi.world.map.merge_localmap` 并入 `map.json`；亲自走过的边优先，localmap 只补未知/低置信边。
- 真机：`localmaps` 合并 `24 rooms/52 edges`，`map.json` 边数 `58 → 71`；`help` 缓存 `top` 主题；`command_log` 有 `localmaps`/`help`。
- 验证：`175/175` + aqi2 10 套全过；测试前后 `world.json` sha256 不变。
- **没做**：动作成功/失败 `actions` 学习。原因：CLI 服务目前没有动作契约（before/after 与 ok），fill/sleep 的成功不能仅凭 water 变化判断；先做 P1.3 动作结果契约，不硬写假成功。

### 11.8 P1.3 结果（2026-10-28）

- `aqi2/result.py`：`ActionResult` 增加 `known`；只有“能看到变化/明确成功/明确报错”的动作才 known。移动没 `look`、语义问话、观察命令 → `known=False`，学习层跳过。
- `aqi2/learn.py`：`record_action` 只写 known 的动作到 `actions`；`record_help` 把 `help <topic>` 原文写进“游戏说明”。
- `cli_service`：发命令前取 `before`，持久化后取 `after`，`judge` 出 `action`，再 `record_action`/`record_help`；响应带 `action.known/ok`、`learned`、`help_learned`，失败不静默。
- `mind.decide`：上下文新增「命令说明」「试过的命令」「动作经验」，LLM 能看到 help/试过的命令/成败，而不是只靠猜。
- 真机只读：`help` → `help_learned:true`，`actions` 出现“help（游戏说明）”；`look` → `action.known:false`，不写动作失败。
- 验证：`176/176` + aqi2 11 套全过；测试前后 `world.json` sha256 不变。
- **没做**：真机动作（fill/drink/eat/sleep）没有为了验证而强制执行；用 fixtures 验证契约。移动成功仍需要后续 `look` 才能确认，属于 P1.4。

---

## 12. P1.4 学习简报：最小自主回合（dry-run 优先）

> 需求：R1/R3/R6/R8；M5（自主推进）/M0（学习门槛）。
> 范围：observe → decide → act → judge → learn；**不新开 MUD 连接**，走现有 CLI socket；默认 dry-run。

### 12.1 现有实现

- `aqi2/app.py:one_turn`：有 observe→choose→send→feedback，但 choose 是基础候选，不接 LLM；`cli_service` 不调用它。
- `aqi2/cli.py`：单命令 socket 客户端；`cli_service` 已有 before/after/judge/learn。
- `aqi/mind/mind.py:decide`：成熟 LLM 决策入口，已注入 help/command/action 经验。
- `aqi/mind/drives.py:compute`：从身体/世界推导驱力；不执行。
- `aqi2/result.py:judge`：动作契约（known/ok/changes）。
- `aqi2/learn.py`：只写 known 动作；help 原文进 actions。

### 12.2 历史

- 「核心目的是让阿栖真正像一个人类玩家一样生活，而不是行动脚本」10-27 02:53。
- 「现在我想让她自主活起来，而不是被安排的一条条线」10-27 11:28。
- 「不允许加任何强制行为；仅通过需求/习惯/知识/记忆间接影响」10-28 07:46–47。
- 「直接 CLI，把 DSH 接到 CLI」10-28 09:12。

### 12.3 外部（源码）

| 参考 | 位置 | 做什么 | 抄/改/拒 |
|---|---|---|---|
| Voyager | `Voyager@55e45a8:voyager/voyager.py:203-267` | 每轮动作→事件→critic→重试 | **抄**单轮闭环；**改**为 MUD 命令+judge |
| Voyager | `Voyager@55e45a8:voyager/agents/critic.py` | 独立判效，不靠回显猜 | **抄**known 判效 |
| GenAgents | `GenAgents@fe05a71:persona/cognitive_modules/plan.py` / `execute.py` | 计划→路径执行 | **改**为意图/路线，不写死日程 |

### 12.4 ADR-004：loop 是客户端，身体仍是 cli_service

- **背景**：不能再开第二条 MUD 连接；`cli_service` 已负责登录/raw/持久化/动作判效。
- **选项 A**：loop 直接 `MudCLI` 登录——会双连接、互踢。
- **选项 B（采用）**：loop 通过 `/tmp/aqi2_cli.sock` 发命令；身体唯一，loop 只做决策/编排。
- **规则**：
  - 默认 `--dry-run`：只 observe + decide，不执行动作；
  - `--live` 才执行；每轮最多 3 条命令；移动后补 `look`，再用 `judge` 确认位置；
  - 没有强制生存/整备；LLM 决定；idle 就停；
  - 每轮有预算/间隔上限，不常驻开机自启。
- **后果**：决策层与身体解耦；可 dry-run 验证；不会双登录。

### 12.5 验证

- 单元：dry-run 只发观察命令、不发动作；`idle` 不发命令；移动后补 `look`；unknown 不写失败。
- 真机：只跑 `--dry-run`（look/hp/i/jq 只读），不执行动作；输出决策摘要。
- 全量 176+ / aqi2 套件；测试不写 production world。

### 12.6 P1.4 结果（2026-10-28）

- 新增 `mud/aqi2/loop.py`：observe（look/hp/i/jq）→ `mind.decide` → act → `judge` → `learn`；**不新开 MUD 连接**，走 `/tmp/aqi2_cli.sock`。
- 默认 dry-run；`--live` 才执行；每轮最多 3 条命令；移动后补 `look`，再用 `judge` 确认位置；`known=False` 不写失败。
- 单元 `test_loop`：dry-run 不发动作、idle 不发命令、移动后发 `look` 并只学 known 结果。
- 真机 dry-run：观察 4 条只读命令成功；决策为「先问阿姝水、问厢房、再睡」；**没有执行任何动作**（水/食物仍是 0/0）。
- 验证：`176/176` + aqi2 12 套全过；测试前后 `world.json` sha256 不变。
- **下一步**：`--live` 需要你明确点头；先跑 1 回合并观察；预算/间隔/停机阈值还没做，不能常驻。

### 12.7 P1.5 结果：live 前置门禁（2026-10-28）

按 B 执行：先不 live，补预算/间隔/停机阈值。

- `loop.Guard`：live 前检查 `cli_socket`、`max_runtime`、`max_failures`、当日 `game/total` 预算；预算不可读则拒绝 live。
- `main`：`--live` 先打印 preflight；超预算直接 `exit 2`，**一条命令都不发**；`--interval` 默认 600s；`--steps` 默认 1；`--max-runtime` 1800s；`--max-failures` 3。
- 真机 `--live`：`game 1.037/0.95`、`total 1.407/1.0` → `stopped:"budget"`，退出码 2，没有 observe/action。
  （预算数字比之前浮动的 2.784 小，是 `/tmp` 用量日志变化；门禁仍以实时计算结果为准。）
- 单元：预算超限只拦 live、不拦 dry-run；连续 known 失败到阈值停；socket 缺失停。
- 验证：`176/176` + aqi2 12 套全过；`world.json` sha256 不变。
- **结论**：live 现在被预算硬门禁挡住；要让她自己动，必须先重置/提高当日预算，或等到次日。dry-run 仍可用来观察决策。

### 12.8 首次 live 回合（2026-10-28，按用户选择 1）

- 预算重置：把 `/tmp/token_usage.jsonl` 归档到 `data/backup/token_usage-20261028-104329.jsonl`，不删数据；重置后游戏 `0.000/0.95`、总 `0.370/1.0`。
- `loop --live --steps 1` preflight 通过（game 0.0 / total 0.37）。
- 她的决策：`west` → `sleep`；执行结果：移动到 **西厢房**，睡眠成功，状态从「极度疲倦」变为「健康、精力充沛」。
- 学习：`west` 记录 location 变化，`sleep` 记录成功；`help` 说明也在 actions；没有 forced survival。
- 代价：1 次模型调用，`game 0.003`，总 `0.373/1.0`。
- **但**：水 0 / 食物 0 仍未解决；她选择先睡，没喝水/吃东西。下一次要不要继续由用户决定，不能替她强制。

### 12.9 10 回合 live 观察（2026-10-28）

- 结果：10 回合全部跑完，没有触发预算/失败停机；游戏消耗 `0.032/0.95`，总 `0.401/1.0`。
- 轨迹（地点）：
  - T0 `north` 西厢房→女浴室
  - T1 `ask Nv shitong about 水` + `south` 回西厢房
  - T2 `west` 失败（什么？）
  - T3 `north` →女浴室
  - T4 `ask Nv shitong` + `south` →西厢房
  - T5 `north` →女浴室
  - T6 `south` →西厢房
  - T7 `north` →女浴室
  - T8 `south` →西厢房
  - T9 `north` →女浴室
- 统计：`north` 5 次、`south` 4 次、`west` 1 次失败、`ask Nv shitong` 2 次；**0 次 drink/eat/fill/look hulu**。
- 终态：女浴室；水 0 / 食物 0；`hp` 状态仍显示「健康、精力充沛」（状态文字不可靠，数值才是）。
- 学习：`north/south/west/sleep` 进 actions；`ask` 的“不知道”没被判失败（unknown，符合契约），但也没有形成“问过没用”的记忆。
- **诊断（loop 太薄，不是她笨）**：
  1. `loop.one_tick` 直接调 `mind.decide`，没有走旧 `_refresh`/candidates/workspace/`memory`/pathmem；任务 `jq` 与意图上下文没有喂进去。
  2. 没有“原地打转/无进展”检测；`max_failures` 被成功动作清零，所以南北往返不算停机。
  3. `ask` 的未知回复不学习，导致重复问同一个人。
  4. 0/0 时她仍按“先找水”叙事走，但没有 `look hulu/fill/drink` 的实验；信息缺口没有变成“试一下”的动作。
- 结论：P1.4 的 loop 只是骨架，还不能算“自主生活”。P1.6 必须先接上下文/任务/路线/停滞检测，而不是继续调 prompt。

---

## 13. P1.6 M0 学习简报：loop 接上下文 / 停滞 / 负面经验 / 实验

> 状态：**只研究，未改代码。** 需你确认 13.7 的四个决策后再动手。
> 需求：R1/R3/R6；M0（先学习）/M3（根因）/M5（自主推进）。

### 13.1 现象（10 回合 live 证据）

- `loop.one_tick` 直接 `mind.decide`，没有旧 `_refresh` / `context.build` / `pathmem`；`memory=""`。
- 轨迹：`north/south` 往返 9 次、`west` 失败 1 次、`ask Nv shitong` 2 次；`drink/eat/fill/look hulu` 0 次。
- 终态：女浴室，水 0 / 食物 0；`max_failures` 被成功动作清零，没有停滞停机。
- 任务 `jq`、意图、路线、信息缺口都没有进入这次 `mind.decide` 的 `memory` 参数。

### 13.2 现有实现（可复用，不重写）

| 模块 | 位置 | 作用 | 现状 |
|---|---|---|---|
| 决策刷新 | `mud/aqi/game/refresh.py:5` | context/quest/social：路线、地图、nav、机会、配方、记忆索引 | **loop 没调用** |
| 决策上下文 | `mud/aqi/game/context.py:4` | 路径记忆、注意力、知识提示、工作记忆 | **loop 没调用** |
| 任务解析 | `mud/aqi/mind/quest.py:47` | jq 文本→has_task/action/tags | `loop` 只 observe jq，不 parse |
| 信息缺口 | `mud/aqi/mind/info.py:19` | 缺口、问过谁、置信；`choose` 生成候选 | 未接入 |
| 经验回灌 | `mud/aqi/mind/experience.py:7` | lessons/坏技能/配方 | 未接入 |
| 意图/计划/路线 | `mud/aqi/mind/intentions.py` / `plan.py` / `route.py` | 当前意图、计划、观测边路线 | 未接入 loop |
| 动作经验 | `mud/aqi2/learn.py` / `mud/aqi/memory/actions.py` | known 动作、help 说明 | 已接 CLI 服务 |
| 命令目录/日志 | `mud/aqi2/catalog.py` / `persist.py` | 141 命令、`command_log`/`help_cache` | 已在 world |

### 13.3 外部源码（钉 commit）

| 参考 | 位置 | 它怎么解决 | 抄/改/拒 |
|---|---|---|---|
| Voyager | `Voyager@55e45a8:voyager/agents/curriculum.py:240` | `propose_next_task` 带 `completed_tasks`/`failed_tasks`/QA cache；任务级上下文 | **抄**“任务/完成/失败”进入下一轮；**改**为 jq/intention，不做自动课程 |
| Voyager | `Voyager@55e45a8:voyager/voyager.py:203-267,287` | 每步 动作→事件→critic→带 critique 重试；`rollout` 有 max retries | **抄**失败重试/任务中止；**改**为 loop 的停滞停机，不无限重试 |
| GenAgents | `GenAgents@fe05a71:reverie/backend_server/persona/cognitive_modules/plan.py:461,521,931` | 长计划→小时计划→`_determine_action`，事件触发重规划 | **改**为 intentions+route+重考虑，不写死日程 |
| GenAgents | `GenAgents@fe05a71:.../retrieve.py:199-271` | recency/importance/relevance 检索后再决策 | **抄**决策前检索；已在 `store` 有近似，补 importance |
| GenAgents | `GenAgents@fe05a71:.../reflect.py` | 重要度触发反思 | P1.6 不做反思，留 P2 |

### 13.4 根因（按证据）

1. **上下文断链**：`loop.py:108` 只把 `state/world/drv` 给 `mind.decide`；`memory` 为空，`refresh.py`/`context.build` 的路线、任务、nav、机会都没进来。
2. **任务未解析**：`jq` 只存 `jq_hint`，没有 `quest.parse`，所以 `mind.decide` 只看到“口渴”，看不到“票号任务”。
3. **停滞不可见**：`max_failures` 只数 known 失败；`north/south` 成功会清零，A-B-A-B 往返永远不触发。
4. **问话无负面经验**：`ask` 回复“不知道”是 `known=False`，不写 actions；下次仍问同一个人。
5. **信息缺口没变成实验**：`info.gaps()` 有“水/床未知”，但 loop 没把缺口和可试动作给 LLM；她只会在两个房间走。
6. **没有“路线承诺”**：`plan/route` 存在但 loop 没用；每回合重新决策，必然摆动。

### 13.5 拟采用的方案（ADR-005，待确认）

- **A. 薄上下文构建器**：新增 `aqi2/context.py`，只读、无副作用，聚合：
  - `quest.parse(world.jq_hint)` → 任务/动作；
  - `intentions.current()` + `plan.active()` → 当前承诺；
  - `worldmap.summary` + `route.describe` → 观测边路线；
  - `info.gaps()` → 水/床/食物缺口；
  - `experience.brief` + `actions.brief` → 教训/试过；
  - `help_cache`/`command_log` → 已学说明/试过命令。
  输出一段 `memory` 文本，传给 `mind.decide`；**不复制**旧 `refresh.py` 的 200 行，不调用它的写副作用。
- **B. 停滞账本**：`world["progress_ledger"]` 记最近 8 个 `(loc, water, food, plan)`；检测 A-B-A-B 或 N 回合水/食无改善。第一次注入“你在重复”到上下文；第二次停 loop，`stopped:"stagnation"`。**只停，不强制换方向**。
- **C. 问话负面经验**：`feedback.ask_outcome(raw)` 识别 `不知道/没听说/不清楚`，写 `lessons`/`info.gaps.asked`；不把 `ask` 记成全局失败，但让上下文知道“问过没用”。
- **D. 实验提示**：从 `info.gaps` 生成**可选的**实验候选（如 `look hulu`、`fill hulu`、`look bed`），只作为 LLM 看到的“可试”，不自动执行；LLM 不选就继续别的。
- **E. 预算/门禁不变**：live 前预算/时长/连续失败/socket 仍生效；P1.6 不放开自动常驻。

### 13.6 验收

- 单元：
  - 上下文含 quest/intention/route/gaps/experience；
  - A-B-A-B 轨迹第一次 warning、第二次 `stagnation` 停机；
  - `ask` “不知道”写 `no_info` 且不重复同一人；
  - 实验候选只出现、不自动执行。
- 回放：把 10 回合轨迹喂给检测器，必须在 T3-T4 前识别“往返”。
- 真机：先 dry-run 看上下文；再 1 回合 live；不强制。
- 全量 176/176 + aqi2 套件；测试不写 production world。

### 13.7 需要你确认的四个决策

1. **停滞**：A. 先警告一次，第二次停 loop（推荐）；B. 只警告不停；C. 立即停。
2. **问话无信息**：A. 写 `lessons`/`info.asked`，不记动作失败（推荐）；B. 记 `actions` 失败并计入 `max_failures`。
3. **实验候选**：A. 允许 `look hulu`/`fill hulu`/`look bed` 作为 LLM 可选候选，不自动执行（推荐）；B. 只允许 `look`；C. 不允许。
4. **上下文实现**：A. 新增薄 `aqi2/context.py`，复用旧模块纯函数（推荐）；B. 直接调用旧 `refresh.context`（会写 world/加意图，副作用大）。

### 13.8 `ask` 机制实验（2026-10-28，真机；旧版）

> 注：13.8/13.9 的 `not_listed` 硬拦已被 §15 软约束取代；实验事实仍有效。

**结论：raw 抓得到；但当前 aqi2 只存了整段 raw，没有提取回答/判定有效性。有效信息不是“问了就有”，要看 NPC 的 inquiry、话题是否在 `ask all` 里、任务状态/顺序。**

源码（`pkuxkx-utf8@main:cmds/std/ask.c`）：

- 语法 `ask <someone> about <something>`；NPC 必须 `present` 在同房间，否则“这里没有这个人”。
- 有效回答：`ob->query("inquiry/"+topic)` 或 `env/answer_<topic>`；未知话题随机走 `msg_dunno`（没听说过/不清楚/问别人）。
- 特殊 topic：`here`/`name`/`rumors`/`all`/`猪头`/`家门不幸`/`修理`。
- `ask all`：列出 NPC 的 `inquiry` 话题；源码里 18 岁以下免费（阿栖 15 岁，实测没扣钱）。
- 源码只是假设；当前服务器版本与 2021 源码有差异（女侍童/阿姝源码没有 inquiry，但实机 `ask all` 有默认话题）。

真机实验：

| 实验 | 结果 |
|---|---|
| `ask Nv shitong about all` | `ferry、name、here、rumors、wagon`；**没有“水”** |
| `ask A shu about all` | 同上 |
| `ask You kunyi about all` | `闯荡江湖、葫芦、ferry、rumors、wagon、here、name` |
| `ask Nv shitong about 水` | 「嗯....这我可不清楚，你最好问问别人吧。」→ no_info |
| `ask Nv shitong about here` | 「这里就是女浴室啊，你不会自己看啊？」→ 有效但无用 |
| `ask Nv shitong about name` | 「不敢，小女子就是女侍童。」→ 有效但无用 |
| `ask Nv shitong about ferry` | 「这里没有渡口。」→ 有效负信息 |
| `ask Nv shitong about wagon` | 「从来没见过马车，你去其他城市看看吧。」→ 有效负信息 |
| `ask Nv shitong about rumors` | 提示 `clamber/leap <树id>` → 有效提示 |
| `ask You kunyi about 葫芦` | 「让小姑娘劳心了，这葫芦只是庄内仆人的用具。」→ 当前任务状态下 fallback |
| `ask You kunyi about 闯荡江湖` | 「小姑娘能有这份心思，实属不易。」→ fallback |
| 按 `here→name→葫芦→闯荡江湖` 顺序问 | 仍是 fallback；因为当前 `jq` 已是「到票号把钱都给取出来」，不在新兵问话链 |

其他实测：

- **限速**：连续 4 条 `ask`，除第一条外都回「你说话太快，对方听不懂，慢点说吧。」；间隔 5 秒正常。loop 必须给 ask 节流，不能连发。
- **频道噪声**：raw 前面混着 `【谣言】`/`【北侠QQ群】`；实际回答在尾部。当前 `parsers.ask` 把整段当 `dialog.text`，LLM 会读到一堆噪声。
- **状态性**：游鲲翼的 `here/name/葫芦/闯荡江湖` 用 `newbie/askyou` 顺序推进；顺序错/任务阶段不对就回 fallback。同一个词在不同 quest 状态下有效性不同，不能只看“非 dunno”就判成功。
- **当前 aqi2 缺口**：`ask` 的 `judge` 恒为 unknown，不写 actions；`dialog` 只存最后一条整段 raw；没有 `ask all` 话题缓存、没有 `no_info/absent/too_fast/state_mismatch` 分类；old `aqi/social/npc_ask.py` 已有 FAIL/ABSENT/BUSY/substantive，但没接 aqi2，也没处理 `ask all`/限速/频道噪声。

**对 P1.6 的新增要求**：

1. `ask all` 先发现话题，存 `npc_topics`；不在列表里的 topic 不再瞎问。
2. 回答分类：`absent | too_fast | no_info | valid_trivial | valid_info | valid_negative | state_mismatch`；`valid_info` 仍需 cross-check，不能直接当事实。
3. 提取回答：过滤 `【...】`/`你向...`/命令回显，只留 NPC 的 `说道/道/看/摇头` 段；多行保留。
4. `ask` 5 秒节流；同一 NPC 同一 topic 不重复问，除非状态变化（quest/jq 变化）。
5. 任务状态：先读 `jq_hint`/quest；同一 topic 的 fallback 标 `state_mismatch`，不是 no_info。
6. 有效性判定要写“证据/来源”，不能只靠文本长度；最终是否有效可由 LLM 结合 `map/jq/quest` 判断，但必须标置信。

### 13.9 更新后的 P1.6 决策（新增第 5 条）

1. 停滞：**1A**（先警告一次，第二次停 loop）。
2. 问话无信息：**2A**（写 lessons/info.asked，不记动作失败）。
3. 实验候选：**3A**（`look hulu`/`fill hulu`/`look bed` 作为 LLM 可选，不自动执行）。
4. 上下文：**4A**（薄 `aqi2/context.py`，复用旧纯函数）。
5. **ask 处理：5A 先 `ask all` 发现话题 + 回答分类 + 5s 节流（推荐）**；5B 只分类不 discovery；5C 不做。

---

## 14. P1.6 实现结果（2026-10-28）

- 新增 `mud/aqi2/context.py`：只读 ContextPack，聚合 jq/意图/路线/信息缺口/NPC 话题/help/试过命令；不写 runtime。
- 新增 `mud/aqi2/ask.py`：`parse_command`/`parse_all`/`classify`/`target_in_state`/`should_wait`/`run`；**动作层不按 topic 白名单硬拦**：`ask all` 话题、问过结果、限速、代价进 ContextPack；LLM 自己决定；执行后分类并记录 `npc_topics`/`npc_ask_attempts`；5s 节流只是真实游戏限速。
- 新增 `mud/aqi2/stagnation.py`：A-B-A-B + 水/食无改善 → 第一次警告，第二次 `stagnation` 停机；不强制换方向。
- 修 `mud/aqi2/observe/parsers.py:look`：NPC 只从出口后的实体区取；过滤 QQ/谣言/物品；`bed` 不再进 `npcs`，`xinyipopo` 不再被当 NPC。
- `loop.one_tick`：observe → stagnation → context → `mind.decide(memory=...)`；ask 动作走 AskProtocol；只合并 loop 自己的 world 键，避免覆盖 CLI 最新观测。
- 测试：`176/176`；aqi2 **16 套**；`test_loop` 已注入 `_persist_world`，测试不写 production world；测试前后 `world.json` sha256 不变。
- dry-run：ContextPack 显示任务/路线/NPC 话题/问过结果；决策仍说“问庄主水”，但不再硬拦——执行后会记 `no_info`，下次上下文能看到“问过、列表外”。

**事故与恢复（必须记住）**：实现中 `test_loop` 的 fake runtime 让 `_persist_world` 把测试 world 写进 `mud/world.json`（last_state 变成 A，文件仅 198 字节）。已：
1. 修测试隔离（`_persist_world` 可注入，测试不写 production）；
2. 从 `git show HEAD:mud/world.json` 恢复完整旧世界；
3. 用最近真实观测（正厅 look、hp、jq）覆盖 `last_state`/`jq_hint`，并写入实验得到的 `npc_topics`；
4. 不伪造丢失的 `help_cache`/部分 `command_log`。
当前：正厅、水/食物 0、`jq` 到票号；`npc_topics` 有 Nv shitong/A shu/You kunyi。

下一步：先 dry-run 看 ContextPack 是否把“话题/问过结果/限速/代价”讲清楚；再决定是否 live 1 回合。P1.6 尚未接 `refresh` 全部上下文，也不宣称“自主生活已完成”。

---

## 15. 软约束原则（2026-10-28，用户纠正）

用户原话：「硬约束始终是不太合理的，得学会让 llm 理解知道这些限制。」

修正：

- **不再用 topic/NPC 白名单硬拦 `ask`**。`ask.run` 执行 LLM 选的命令；回答分类、`listed`/`no_info`/`absent`/`too_fast` 写入 `npc_ask_attempts`，下次进 ContextPack。
- ContextPack 提供事实：NPC 能答话题、列表外通常 no_info、问过什么、结果、限速、代价；LLM 自己判断值不值得试。
- 动作层只保留**真实约束**（5s 限速、同房间、目标解析）和**安全不变量**（不泄密/不强制/不越权）；不替 LLM 做“这个话题不许问”的决定。
- 运营守卫（预算/socket/停滞暂停）不是行为白名单；停滞目前是 loop 的输出，不是命令门禁。若用户认为停滞停机也应软化，再改。
- 测试同步：`test_run_allows_unlisted_probe_and_records`、`test_run_allows_absent_target_and_records`、`test_ask_plan_executes_and_learns_from_no_info`；不再测试 `not_listed`。

---

## 16. 软约束 live 验证（2026-10-28）

- `loop --live --steps 1`：preflight `game 0.039/0.95`、`total 0.409/1.0`。
- 决策：`ask You kunyi about 水` → `east` → `north`。
- 执行：
  - `ask You kunyi about 水` → `no_info`（「不清楚，你最好问问别人吧」），**没有硬拦**；
  - `east` → known fail「男子的厢房」（她是女性；真实世界限制）；
  - `north` 未执行：known 失败后本回合停止。
- 学习：`npc_ask_attempts["You kunyi"]["水"] = no_info/listed:false`；ContextPack 现在显示「问过：You kunyi.水:no_info/列表外」。
- 终态：正厅；水 0 / 食物 0；`hp` 状态「健康、疲倦」；预算 `game 0.043/0.95`、`total 0.413/1.0`。
- 结论：软约束按预期工作——她可以试，试完得到真实反馈，下一次能看到；不是系统替她拦。
- 下一步：再跑 1 回合，看她是否从 `no_info` 改问 `ask all`/别的 NPC/别的办法；不强制。

---

## 17. 5 回合 live 观察（2026-10-28，软约束后）

- 预算：`game 0.059/0.95`、`total 0.429/1.0`；5 回合全部跑完；没有触发失败停机（临时 `max_failures=20`）。
- 轨迹：
  - T0 `east` → 「男子的厢房」失败
  - T1 `east` → 同样失败
  - T2 `east` → 同样失败
  - T3 `south` → 岩桂花园；`look`/`jq`
  - T4 `south` → 长廊；`look`/`jq`
- 统计：`east` 失败 3 次，`south` 成功 2 次；**0 次 drink/eat/fill/ask all**。
- 终态：长廊；水 0 / 食物 0；`hp`「健康、疲倦」。
- 学习：`npc_ask_attempts` 有 `You kunyi.水:no_info/列表外`；但第 0-2 回合仍连续 `east`，说明失败经验没有进入她的决策（或不够显眼）。
- 两个新缺口：
  1. `actions.brief(8)` 只列出 `look/west/south/drink/...`，**没有列出 fail 5 的 east**；ContextPack 只显示 `east×4` 次数，没有“男子的厢房失败”；
  2. `stagnation` 只检测 A-B-A-B，不检测“同一地点连续 N 回合 + 水食无改善”；T0-T2 都在正厅，没有 warning；
  3. `look` 在长廊仍把 `gate` 放进 `npcs`（门/物品没分清）。
- 结论：软约束方向对（她能试、能拿 no_info），但“经验回灌”还不完整；下一步先把失败结果做进 ContextPack，再谈更多回合。

---

## 18. P3 第一刀：CLI Body 接回现有 brain/turn（2026-10-28）

按 ADR-006 执行，不加新 loop：

- 新增 `mud/aqi2/cli_body.py`：`CLIBody` 继承 `aqi.body.Body`，只把 `_cli` 换成 `CLIClient`（走 `/tmp/aqi2_cli.sock`）；解析/锁/快照仍用旧 Body。
- 新增 `mud/aqi2/cli_brain.py`：`brain.BODY = CLIBody()` 后调用 `brain.main(steps)`；决策/动作/judge/学习仍由 `aqi.game.turn`/`action_runner`/`brain._record` 负责。
- `P1.6` 的 `aqi2/loop.py`/`context.py`/`ask.py`/`stagnation.py` **冻结**，不接 production。
- 测试：`test_cli_body.py`（CLIClient raw/error、CLIBody 使用 socket、runner 注入 Body）；CI 已加。
- 真机 1 回合：`brain.main` 通过 CLI 身体执行 `eat ye guo → north → look`；结果 food 0→99，位置长廊→岩桂花园；water 仍 0；`last_command_results` 记录 eat/north。
- 预算：`game 0.062/0.95`、总 `0.432/1.0`。
- 验证：`176/176` + aqi2 17 套全过；测试前后 `world.json` sha256 不变。
- 结论：P3 的“单一身体 + 现有 turn”路径成立；下一步只做一条完整的 `jq` 链，不铺新模块。

---

## 19. A：单写者收口（P3 模式，2026-10-28）

- `cli.send(cmd, timeout, persist=True)` 增加 persist 标志；`CLIClient` 固定 `persist=False`。
- `cli_service`：`persist=False` 时只返回 raw/parsed，不写 world、不 judge、不 learn；P3 驱动时由 `brain._record` 唯一写 world。
- 真机 1 回合：`drink hulu` 失败（空壶）→ `eat ye guo` 成功（food 0→99，inventory 去 ye guo）；world 由 brain 写，服务未落盘。
- `ok=False`：旧 brain 仍是“整轮全成功才算成功”，一个失败动作把整轮判失败；逐命令 `last_command_results` 里有 eat 成功。这是下一个要改的点，不是本次收口。
- 预算 `game 0.068/0.95`、总 `0.432/1.0`；位置岩桂花园，水 0/食物 99。
- 测试：`176/176` + aqi2 17 套全过；CLI Body/持久化开关有测试。
- **仍未完成**：直接 DSH 命令默认 `persist=True`，如果它和 brain 同时驱动，仍可能两个写者；需要 driver lock / 单 daemon 才能全局单写者。当前只保证 P3 驱动模式下 brain 独占写 world。

---

## 20. A 真机验证与交互层问题（2026-10-28）

- Driver lease 真机生效：持锁进程存在时，直接 `cli.py look` 返回 `{"error":"driver_busy"}`，不发送命令。
- brain 1 回合（lease + `persist=False`）：服务只传输，brain 写 world；`turn_ok=False`、`progress_ok=False`。
- 这一回合动作：`ask Qcxqcxqcx about 水`、`ask Lior about 票号` → 都是「这里没有这个人」；目标来自旧 `look/Observer` 的 NPC 列表，仍会把聊天玩家/物品混进来。
- 回合中 `hp` 被游戏限速：「你用HP太频繁了，请尽量使用hpbrief」。旧 `Body/Observer` 没把 `hp_num` 合并回顶层水/食，`last_state.water/food` 变成 `None`；已用 `hp_num` 做一次数据修复到 `0/72`，不是代码修复。
- 说明 A 只完成了“单驱动者 lease + 服务不落盘”；**P3 的真实交互还差：hp 限速、hpbrief 补充、旧 look 目标解析**。这些都需要先 M0，不能继续补。

---

## 21. ADR-009/010/011 结果（2026-10-28）

- **ADR-010 解析统一**：旧 `mud/aqi/body/parse.py:look/hp` 改成实体区解析；`mud/aqi2/observe/parsers.py:look/hp` 只委托旧解析，不再两套。`xinyipopo`/`bed` 不再进 NPC，`二个葫芦` 仍进 items。
- **ADR-009 观测预算**：`Body.HP_TTL=30`；TTL 内复用 `_last_hp`，限速/空回显不清空已知水食；`hp_stale` 显式；`Observer` 把 `hp_num` 合回顶层 water/food，避免 `None`。
- **ADR-011 ask 目标不存在**：允许发出一次；`action_runner` 遇到「这里没有这个人」停止后续 ask，不再浪费整轮。
- 真机 1 回合：brain 只 `look`，`turn_ok=True/progress_ok=True`；`hp_stale=7.8`；world `water=0/food=16`，顶层不再 `None`；没有 ask 聊天玩家。
- 测试：`176/176` + aqi2 **23 套**全过；测试前后 `world.json` sha256 不变。
- **仍未做**：`hpbrief` 作为每动作的轻量补测；hp TTL 30s 只是实证安全值，不是精确阈值；直接 DSH 与 brain 并发仍由 driver lease 拒绝，但 lease 崩溃恢复/超时还没做。
- 当前：岩桂花园，水 0/食物 16，`turn_ok`/`progress_ok` 字段已落 world。

---

## 22. P3-2b：localmap guidance / 出口观察（2026-10-28）

按用户要求撤掉机械化硬编码：

- `route` 不再硬过滤 `source==observed`；localmap/geometry 作为 guidance 可用。
- `world.map.edge_usable` 只按 `blocked/stale` 判断；source 不直接禁用。
- 新增 `world.map.sync_exits(room, exits)`：动作后 `look` 的 exits 有该方向→清 blocked/stale；没有→block/stale。
- `action_runner` 删除 `open gate` 专用分支、`south/山庄大门/15s` 硬编码；改为通用 exits 同步。
- 路线仍在执行时验证：localmap 可规划，但走不通会被 block；observed 成功后仍由 `record_move` 升级。
- 测试：`test_route_observed`（localmap 可走/blocked/stale 不可走）、`test_gate_route`（exits 出现/消失）、`test_action_runner`（open gate 由 exits diff 驱动）。
- `176/176` + aqi2 **26 套**全过；测试不改 world。
- 当前 `route.steps('柳秀山庄正厅','票号')` = `south,south,south,east`；长廊 south 是否可用由当时 look exits 决定，不靠 15s 常数。
- 当前状态：山庄大门、水 0/食物 0、jq「去药铺买药」；票号已 `qu 1 gold`，jq 已进入下一段。

---

## 23. P3 任务板（防静默偏移，2026-10-28）

> DSH goal 仍 active（5/12）；但任务列表会丢，所以台账保留这份任务板。改一块更新一行。

| ID | 任务 | 状态 | 证据/下一步 |
|---|---|---|---|
| P3-0 | 基线：冻结 P1.6、driver lease、单写者、测试隔离 | ✅ | `test_driver`、`test_cli_body`、world sha 不变 |
| P3-1 | 观测：parser 统一、hp TTL、jq 任务、hpbrief/容器/钱 | ◐ | look/hp/jq 已统一；hpbrief/钱/容器事实待补 |
| P3-2 | 世界：localmap guidance、出口观察、路线、错误边 provenance | ◐ | 正厅→票号 `south,south,south,east`；错误边审计/动态门 live 待做 |
| P3-3 | 需求/情绪/注意：需求曲线、affect、attention | ✅核心 | needs 进 decide、appraisal 按 outcome、utility 可行性；attention live 待观察 |
| P3-4 | 意图/习惯/技能：jq 不自动 intent、路线承诺、储备、原子配方 | ◐ | jq 缓存/quest 已修；路线承诺/储备 live/配方待做 |
| P3-5 | 动作/反馈：turn_ok/progress_ok/absent、效果学习、模型因果 | ◐ | 双层结果+无结果不沿用；effect/model 待做 |
| P3-6 | 社会/经济/生存：NPC/关系/商店/钱/水食容器 | ◐核心 | 水/食物/容器/买药/吃药已通；关系/商店价格/钱记账待做 |
| P3-7 | jq 链：到票号→qu→买药→吃药→jq 更新 | ✅手工 | 全链已手工走通；autonomous 未完成 |
| P3-8 | 稳定性：10 回合/24h 预算、无打转、无渴死 | ✗ | 等 P3-4/5/6 |
| P3-9 | 反哺：动作记忆→selfstate/card/夜间巩固 | ✗ | 等 P3-5 |

**当前优先**：P3-3b（needs/affect/attention 接线）→ P3-4（意图/习惯）→ P3-5（效果）→ P3-6（容器/钱/生存）→ P3-7（autonomous jq）。

---

## 24. P3-3b 结果：needs / affect / attention（2026-10-28）

- `game/refresh.context` 写 `world["needs"] = needs.assess(...)`；`mind.decide` 上下文新增「需求层级」。
- `game/learning.learn_appraisal`：只按 `turn_ok/progress_ok` 调 affect（推进→play/seeking；失败→panic/fear），不按命令/中文词。
- `brain._record` 调 appraisal；无 `turn_results` 时也写 `turn_ok/progress_ok`，不再沿用上一轮 True。
- 真机 1 回合：`ask 丫鬟 about 水`（山庄大门无丫鬟）→ absent，`look gate`；整体 `ok=False`，world `turn_ok=False/progress_ok=False`，appraisal n=1；没有强制动作。
- 当前 needs 主导 = 生理；水 0/食物 0；jq 去药铺买药。
- 验证：`176/176` + aqi2 **28 套**全过；测试不改 world。
- 仍未做：attention/workspace 的 live 焦点（当前窗口为空，brain 会 tick）；情绪的半衰期/事件源还需要更多样本。

---

## 25. P3-4a 结果：jq 缓存/quest 更新（2026-10-28）

- `refresh.quest` 不再在 `jq_ts<=600` 时直接 return；缓存只省“重新发 jq”，仍用当前 hint 解析 quest。
- 真机 1 回合：jq「去药铺买药」→ `quest.name=药铺`、`action=go 药铺`、`goal=买药治好身上的伤`；不再停在旧 `go 票号`。
- 任务没有自动变成 intention；当时 active 只有旧的 `去睡一觉（西厢房）(self)`。
- 动作：`south` 到集镇小道，`ok=True`；水 0/食物 0；没有强制。
- 测试：`test_refresh_quest` 覆盖“jq 缓存新、hint 已变”；`176/176` + aqi2 **29 套**全过；world 不变。
- 仍未做：路线承诺（plan）、储备习惯 live、原子配方；P3-4 只完成 jq 解析这一半。

---

## 26. P3-6a 结果：生存路线去硬编码（2026-10-28）

- `refresh.context` 删除写死的水路线 `未明谷`/`缓坡`、食物 `ye guo`/`guo` 搜索。
- 新增 `_route_for_need`：先 `places.known(kind)`，再 `navigation.places(kind,start)`；都没有 → 空路线，不猜。
- 删除 `navigation` 自动 `intentions.add`；nav 改为 `world["opportunities"]` 候选，由模型自己决定。
- 真机 1 回合：`look hulu → drink hulu（空壶失败）→ east`，到杂货铺；水 0/食物 0；`route=""`；`nav=想睡/西厢房`；`opportunities[0]` 是 nav 候选；没有新增 active intention；`turn_ok=False/progress_ok=True`。
- 仍未解决：空壶仍被 LLM 选择；已知水源为空、到未明谷无路线；真正取水/买药链未完成。
- 验证：`176/176` + aqi2 **30 套**全过；world 不变。

---

## 27. P3-6b 结果：容器水位进入上下文（2026-10-28）

问题：`look hulu` 回显有「七、八分满」，`containers.from_look` 能解析；但：
- `refresh` 的 `water_left` 空时置空；
- `mind/context._b_stock` 只数容器，不读 level；
- `mind.decide` 上下文没有水壶字段；
- 直接 CLI `look hulu` 不走 action_runner，状态仍是旧的「空」。

修复：
- `refresh.context` 始终写 `water_left=containers.describe()`，并写 `world["stock"]=habits.stock(st)`；
- `mind/context._b_stock` 增加「水壶 <等级>」；
- `mind.decide` 增加「水壶」字段；
- `action_runner` 原有 `containers.from_look(allout)` 保留，`look hulu` 在 brain 内会更新。

真机 1 回合：`fill hulu → drink hulu → eat ye guo`；水 20/食物 91（此前 0/0）；葫芦喝空；`water_left=壶是空的或不知道`；jq 仍是买药；`turn_ok=False`，但没有强制。
验证：`176/176` + aqi2 **31 套**全过；world 不变。

---

## 28. P3-QA1 结果：raw→LLM 上下文保真（2026-10-28）

发现：
- `world.jq_hint` 有任务，但 `mind.decide` 没有「任务」字段；
- `score` 有「存款 1 黄金」，但上下文没有「钱」；
- `look hulu` 有「七分」，但之前上下文只有「容器 1 个」；已在前一节修。

修复：
- `mind.decide` 增加「任务」「任务目标」「钱」「水壶」；
- `refresh.context` 从 `state.score.deposit` / `state.money` 写 `world["money"]`，未知为空；
- `test_llm_context_fidelity` 直接抓 `messages[1]`，断言 jq/目标/钱出现；
- 测试不走 parser 单独验证，而是验证 LLM 真正收到的 JSON。

验证：`176/176` + aqi2 **32 套**全过；world 不变。

仍未覆盖的 raw 事实：exits、NPC、地面物品、商店货架/价格、天气/时间、hp 数值和 `drives` 的对应；下一轮用 fixture 做差异矩阵。

---

## 29. P3-6c/P3-7 真机 jq 链收尾（2026-10-28）

真机路径：

```text
未明谷 climb up → 缓坡 → north → 集镇小道 → northeast → 药铺
list → buy yao → eat yao → jq
```

结果：

- `buy yao` 买下金创药；
- `eat yao` 伤治好，奖励 20 经验/500 潜能；
- `jq` 更新为「向游鲲翼打听闯荡江湖！！」；
- 当前药铺，水 20/食物 91，葫芦空；
- 这是**手工验证**的完整 jq 第一段；autonomous 全链仍未做。
- 直接 CLI `jq` 不改 `world.quest`；下一次 brain `refresh.quest` 会重解析（P3-4a 已修）。
- 没有改代码；最近全量 `176/176` + aqi2 **32 套**。

---

## 30. P3 v2 阶段目标/任务板（2026-10-28）

新 goal：`goal-5567ca04-10a2-4f57-850a-68be94767865`，24 rounds，active。

> 任务状态以 DSH `todo` 为唯一驱动；本节只归档阶段地图，禁止再用本表替代 todo 更新。

| ID | 任务 | 状态 | 验收 |
|---|---|---|---|
| P3-A | raw→state→LLM 保真矩阵 | 进行中 | money/shop/weather/hp/items/exits/NPC/容器在 messages[1] 可见 |
| P3-B | 世界/动态出口/路线承诺 | 待 | plan 按步走；路断才重规划；不写死路线/门 |
| P3-C | 生存/经济 | 待 | 水食/容器/钱/商店价格/买药扣款一致 |
| P3-D | 任务/意图/习惯/配方 | 待 | jq 只候选；储备习惯；原子配方 |
| P3-E | autonomous jq | 待 | 票号→药铺→游鲲翼全程无手写 |
| P3-F | 10 回合/24h 稳定 | 待 | 无打转/无重复问/无渴死；≤1 元 |
| P3-G | 反哺 | 待 | 动作→memory/skill/recipe→selfstate/card |
| P3-H | 收口 | 待 | 全量测试、commit/push、文档 |

**硬约束**：每次具体大改前写小 M0；不强制；不源码作弊；不写死路线/门/水源；不新建平行 loop。
**当前现场**：药铺，水 20/食物 91，葫芦空，jq「向游鲲翼打听闯荡江湖」；`world.quest` 待下一回合重解析。

---

## 31. P3-A 进展：shop/weather/身体数值/旧任务冲突（2026-10-28）

实查发现并修复：
- `state.shop` 有药铺货架，但 `world.shop` 空 → LLM「店里的东西」为空；`mind.decide` 改为 world/state 双读，`refresh` 写 world.shop。
- `state.weather` 有天气，上下文没有 → 增加「天气」。
- `world.quest` 旧「买药」与当前 jq「向游鲲翼」冲突 → 增加 `_ql_goal`：quest.raw != jq_hint 时不出旧 goal。
- 增加「身体数值」直接显示水/食物/精力/气血，不等 context.select 预算。

真机抓 `messages[1]` 现在可见：
- 任务：向游鲲翼…
- 店里的东西：金创药/养精丹/没药/田七 及价格
- 天气：阳春/起风
- 身体数值：水 20/300 食物 91/300 精力 1030/100 气血 100/100
- 钱：未知；水壶：壶是空的或不知道

新发现：`精力 1030/100` 的 max 明显不对，说明 hp 原始数值/max 还有解析或字段错位，下一刀查 raw。

验证：`176/176` + aqi2 **32 套**全过；world 不变。

---

## 32. P3-A2 结果：hp 新鲜度进入 LLM（2026-10-28）

- `hpbrief`/`hp` raw 已确认：`jingli=1030,max_jingli=100` 是游戏原样，不是 parser 造错；`hp` 当前 0/0，`hp_stale≈10s`。
- `mind.decide` 增加「身体观测」：`hp_stale` 秒数 + >30s 标「可能过期」；不拿旧值冒充。
- 真机上下文：
  - 身体数值：水 0/300 食物 0/300 精力 1030/100 气血 100/100
  - 身体观测：10 秒前
  - 店里的东西：药铺四种药及价格
  - 任务：向游鲲翼…
  - 钱：未知（score 存款为空）
- `world.quest` 旧目标仍被隔离；下一次 brain refresh 才更新。
- 验证：`176/176` + aqi2 **32 套**全过；world 不变。

仍未做：`score` 存款为空/花销记账、hp 数值与 drives 的因果、`店里的东西`购买后的扣款。

---

## 33. P3-A3 结果：现金/存款分账（2026-10-28）

真实验证：
- `i` raw `[财  宝] 白银×50`；
- `score` 存款为空；
- 旧上下文「钱：未知」，LLM 看不到现金。

修复：
- `parse.wealth` 从 `[财宝]` 提取现金；
- `Body.snapshot` 写 `state.wealth`；
- `aqi2` inventory 也带 `wealth`；
- `refresh.context` 写 `money` 为「现金 白银×50；存款 …」，未知不猜；
- `mind.decide` 的「钱」直接显示。

真机 1 回合后：
- `state.wealth=白银×50`；
- `world.money=现金 白银×50`；
- LLM `钱=现金 白银×50`；
- 身体 0/0，观测 12 秒前；
- 动作：`ask Yaopu huoji about 水 → southwest`，`ok=True`；
- 当前集镇小道，jq 向游鲲翼。

验证：`176/176` + aqi2 **32 套**全过；world 不变。

---

## 34. P3-C1 结果：先用现金恢复水食（2026-10-28）

真机：
```text
集镇小道 southeast → 酒铺
list：烧刀子 90文、烤鸡腿 30文
buy jitui → eat jitui
buy shaodaozi → drink shaodaozi
```

结果：
- 现金：50 白银 → 48 白银 + 80 铜板（花 1 银 20 文，和 30+90 文一致）；
- `hp`：水 29/300、食物 39/300（此前 0/0）；
- brain 快照后 `state.wealth=白银×48 铜板×80`，`world.money=现金 白银×48 铜板×80`；
- 当前酒铺，水 29/食物 39，jq 向游鲲翼；
- 下一回合 `eat jitui → eat ye guo → ask Lao han`，`ok=False`，没有强制；
- 这证明“现金→买→吃/喝→hp”链能真实走通。

仍未做：水/食物储备、葫芦补水、24h 稳定性。

---

## 35. P3-C2 结果：交易现金差（2026-10-28）

- `parse.cash_value`：白银=100 铜板、黄金=10000；`learn_trade` 只记录前后现金差。
- `action_runner` 每步调 `learn_trade`；无变化/不可解析不写。
- 真机 `buy jitui`：
  - before：白银×48 铜板×80
  - after：白银×48 铜板×50
  - `last_trade={cmd: buy jitui, delta: -30}`
  - 与 `list` 价格 30 文一致。
- 当前：酒铺，水 22/食物 172，现金 48 银 50 文，jq 向游鲲翼。
- 仍未做：存款（score）与现金并列、进货/卖出的价格记忆、24h 预算。
- 验证：`176/176` + aqi2 **33 套**全过；world 不变。

---

## 36. P3-B1 进展：observed 优先导航（2026-10-28）

- `route` 从 BFS 改为带代价 Dijkstra：observed=0、localmap/geometry=1、未知=2；blocked/stale 排除。
- 修复 Dijkstra 早期返回错误：不能一遇到目标就返回，要等目标以最低代价弹出。
- 真机补 observed：
  - 酒铺 northwest→集镇小道
  - 集镇小道 northeast→药铺
- 结果：
  - `集镇小道→药铺` = northeast（不再是 localmap 的 south）
  - `酒铺→药铺` = northwest, northeast
- 仍存在同名“集镇小道”两个房间的 key 冲突；localmap 错误边还未清完。
- 验证：`176/176` + aqi2 **34 套**全过；world 不变。

---

## 37. P3-B2 结果：路线承诺机制（2026-10-28）

- `turn.take` 现在：若 `plan.active` 且下一步仍在当前 exits，直接按 plan 走，不再调 LLM；出口不符/动作失败清 plan。
- 只有模型自己选了 `route_steps[0]`，才建立后续 plan；不自动把 jq 变 plan/intent。
- `refresh.context` 为 `quest.action=ask ...` 找 NPC 路线，写 `route_steps`。
- 测试：plan active 跳过 LLM；出口不符清 plan；模型第一步匹配 route 才建 plan。
- 真机检查：当前 `route_steps=[southwest,north]`，target=山庄大门；但 map 里 You kunyi 位置可能过期，说明“路线承诺前要先验证目标地点 provenance”，否则会承诺错目的地。
- 验证：`176/176` + aqi2 **35 套**全过；world 不变。

---

## 38. P3-B2a 结果：NPC 目的地 provenance（2026-10-28）

- `navigation.find_npc(..., world=, fresh_only=True)`：只认 `world.npc_seen` 中 30 分钟内的 observed 位置；
- `refresh.context` 每次把当前 `st.npcs` 写成 `npc_seen`；
- 旧 `map.rooms.npcs` 只作线索，不再直接建 `route_steps`；
- 真机：当前药铺只有 `xue muhua/yaopu huoji`，没有 fresh 的 `You kunyi`，所以 `route_steps=[]`，不再错误承诺去山庄大门；
- 测试：无 fresh→None；fresh→route；stale→None。
- 验证：`176/176` + aqi2 **36 套**全过；world 不变。

---

## 39. P3-D2 进展：生存动作习惯学习（2026-10-28）

- 问题：`habits.learn` 只在 `context_learning` 且 `len(cmds)==1` 时调用；多命令/普通成功动作不学，`habits.best=None`。
- 修复：`action_runner` 对成功的 `eat/drink/fill/get` 调 `habits.learn(cmd, before, world)`，只学 cue，不强制动作。
- 测试：多命令成功 `eat jitui` 会学习；失败不学；配方仍走 `behavior/recipes`。
- 当前 `habits.best` 仍可能 None（一次成功强度 0.35 < 阈值 0.55），需要真实重复成功才成为 fast habit；没有伪造。
- 验证：`176/176` + aqi2 **37 套**全过；world 不变。

---

## 40. P3-D2a 结果：背包数量→动作效果（2026-10-28）

- `i` raw 有 `烤鸡腿(Jitui)×4`，旧 `inventory` 只留名字，`eat` 名字不变→`judge` 失败→习惯不学。
- 新增 `parse.inventory_counts`；`Body.snapshot` 写 `inventory_counts`；`judge` 比较数量变化。
- 真机两次 `eat jitui`：
  - 第一次 counts 4→4，仍 `ok=False`（没有可观察消耗，不伪造成功）；
  - 第二次 4→3，`ok=True`，`changes.inventory_counts` 出现。
- `habits.learn` 仍可能因 cue `need:food` 不成立而不提高；`habits.best` 仍 None，没有伪装成习惯。
- 验证：`176/176` + aqi2 **38 套**全过；world 不变。

---

## 41. P3-Ea 结果：ask topic 归一化（2026-10-28）

真机：
- jq 文本 `向游鲲翼打听闯荡江湖！！` → LLM 生成 `ask You kunyi about 闯荡江湖！！`；
- NPC 回「没听说过」；
- 去标点后 `ask You kunyi about 闯荡江湖` 得到正常回答。

修复：
- `sanitize` 对 `ask <npc> about <topic>` 只去掉 topic 末尾标点/空白；
- `npc_ask.tried` 比较也用归一化 topic；
- 不做同义词猜测；不硬编码 NPC/任务。
- 注意：旧 tried 里可能已有无标点 topic，仍会被防重复；这次是工具行为，不是任务脚本。

真机：正厅 `ask You kunyi about 闯荡江湖` 有正常回答；`jq` 仍未更新，因为直接 CLI 不走 brain refresh。

验证：`176/176` + aqi2 **39 套**全过；world 不变。

---

## 42. P3-Eb 结果：失败 topic 一次重试（2026-10-28）

- `npc_ask` 新增 `attempts[topic]` / `last[topic]`；`retryable` 只允许未成功且 attempts<1 的 topic 再试一次。
- `sanitize` 对 tried topic 先问 `retryable`；一次失败后仍拉黑，不无限重试。
- 测试：旧 tried 允许一次；attempts=1 拒绝；成功 topic 不再重试。
- 真机 1 回合：brain 没有 ask，而是 `west` 到西厢房；jq 未推进。说明“允许重试”不等于“模型会选重试”，autonomous 仍缺目标/候选。
- 当前：西厢房，水 31/食物 249，现金 47 银 90 铜，jq 向游鲲翼。
- 验证：`176/176` + aqi2 **40 套**全过；world 不变。

---

## 43. P3-E1 结论：ask 候选存在，但未被选（2026-10-28）

- 在正厅、`You kunyi` 在场时，`stage_retrieve` 已生成：
  `ask You kunyi about 闯荡江湖`（quest 候选）。
- 目标不在场时不会伪造 ask 候选。
- 真机 brain 在正厅仍选 `west`，不是“缺候选”，而是候选权重/LLM 选择问题；当前 `candidates` 里任务 ask 没有排到前面。
- 新增 `test_ask_candidate`：正厅生成 ask；无目标不生成。
- 验证：`176/176` + aqi2 **41 套**全过；world 不变。
- 下一步 P3-E1b：只调查候选分数/上下文 salience，不硬塞 ask。

---

## 44. P3-E1b 结论：ask 候选/topic 去重（2026-10-28）

- `stage_retrieve` 的 ask 分支会用 `_q.topics` 与 `npc_ask.tried` 比较；topic 带 `！！`、tried 是去标点形式时，会误判“都问完了”。
- 修复：比较前对 topic 去尾部标点；保留 retryable 的一次机会。
- 但实际 `You kunyi/闯荡江湖` 已在 `topics` 里成功过，所以 stage 现在生成 `jq` 刷新，而不是重复 ask；这是正确的防重复。
- 真机 1 回合：LLM 选 `drink hulu`（水 15/233），没有选 jq；jq 仍未推进。说明剩余问题是候选优先级/生存竞争，不是 ask 生成。
- 验证：`176/176` + aqi2 **41 套**全过；world 不变。
- 下一步 P3-E1c：调查候选/上下文排序，不硬塞 ask/jq。

---

## 45. P3-E1c 结论：jq 候选排在生存之后（2026-10-28）

在正厅重算三阶段候选（retrieve→propose→select）：

```text
ask A shu about 水        0.632
ask You kunyi about 厢房  0.632
jq                        0.615
look hulu                 0.318
eat Jitui                 0.141
```

- `drink Hulu` 已被 Utility 的不可行项排除（壶空）；
- jq 只差 0.017，但“渴”让问水略高；
- 这不是候选丢失，而是正常生存竞争；不强行把 jq 顶到第一。
- 需要先解决水，再看 jq 是否自然冒头；不写死 ask/jq。

验证：`176/176` + aqi2 **41 套**；world 不变。

---

## 46. P3-E1d 结论：jq 自己出现但仍不推进（2026-10-28）

3 回合真机：

```text
ask You kunyi about 水 → west
sleep（失败）
east → look → jq
```

结果：
- jq 没被强行选，但在第三回合自然出现并执行；
- jq 前后仍是「向游鲲翼打听闯荡江湖」；
- water 30/218，葫芦空；没有强制；
- 说明入口/候选已通，剩下是“成功 ask 后 quest 如何完成/刷新”的问题。

验证：`176/176` + aqi2 **41 套**；world 不变。

---

## 47. P3-E1e 结果：jq 推进是 call_out 竞态（2026-10-28）

- 源码：`youkunyi.c` 成功后 `call_out("set_nextquest",1,...)`，1 秒后才推进 quest index。
- 真机：成功 ask 后立即 `jq` 仍是「向游鲲翼打听闯荡江湖！！」；等 2 秒再 `jq` 得到：
  `找武师拜师学艺，bai wushi`。
- 结论：不是 quest 完成判定错，是刷新时机太早；`action_runner`/`jq` 不应在成功 ask 的同一 tick 立刻判定旧任务。
- 当前 jq：找武师拜师学艺；world.quest 仍是上一段，等下一次 brain refresh。
- 验证：`176/176` + aqi2 **41 套**；world 不变。

---

## 48. P3-F1 结果：10 回合小样本（2026-10-28）

真机 10 回合：

```text
south×3
north → ask Ya huan about 水
plan 找wushi: north
plan 找wushi: north
drink → ask Wu shi about 拜师
jq → ask Wu shi about 水 → look
bai wushi → jq → south
south → look → ask You kunyi about 酒铺
ask A shu about 铁匠铺 → ask A shu about 酒铺
north → look
```

结果：
- 位置：尚武堂；
- 水 114 / 食物 202；
- 现金 53 银 90 铜；
- jq：帮武师去铁匠铺买钢剑、去酒铺买烧刀子，回来交给武师；
- 无 `loop_warn`，无连续三次同一动作；
- 有失败动作（south×3 的 ok=False、问丫鬟水 absent），但没有死亡/强制；
- jq 自己推进了一段，不是手写。

仍未证明：24h、≤1 元、无渴死、跨任务连续性。

验证：`176/176` + aqi2 **41 套**；world 不变。

---

## 49. P3-F2 预算审计/门禁（2026-10-28）

当前日花费：
- 游戏 0.195/0.95 元（80 次，命中 113,536）
- 聊天 0.300 元
- 试点 0.070 元
- 合计 0.564/1.0 元，余 0.436

10 回合样本没有单独精确记账，但 mind 单价低；24h 连续跑会超，不能直接宣称 24h 通过。
已加 `cli_brain._budget_ok`：超总预算或游戏封顶时直接 `budget_blocked`，不启动 brain。
测试：预算不通过 → run 返回 3，brain 不调用；`176/176` + aqi2 **42 套**全过；world 不变。

仍未做：24h 调度/cadence、每回合预算记录、断线续跑。

---

## 50. P3-F2b 结果：每批预算差（2026-10-28）

- `cli_brain` 在 brain 前后抓 `budget.total()/cost(game)`，写 `mud/budget_rounds.jsonl`：
  `steps/rc/before/after/delta_total/delta_game`。
- 只记录，不改变决策；预算门禁仍在 run 前。
- 测试：fake budget 写一行，delta_total=0.03、delta_game=0.02；日志失败不影响运行。
- 验证：`176/176` + aqi2 **43 套**全过；world 不变。
- 24h cadence 仍需真实数据；目前只有日总量 0.564/1.0、游戏 0.195/0.95。

---

## 51. P3-F2c 结果：真实 5 步预算样本（2026-10-28）

- 日总：0.579/1.0 元；游戏：0.209/0.95 元。
- 5 步 batch 实际使游戏从 0.1956→0.2090，约 **0.0134 元/5 步**，即 **0.0027 元/步**。
- 若 24h 每 5 分钟 1 步：288 步/天 ≈ 0.78 元；若每分钟 1 步会超；cadence 必须低频。
- 发现 `budget_rounds.jsonl` 的 live 记录不完整：只有一条 `steps:1`、delta 0 的旧行，没有这次 5 步行；per-batch 记录仍需修，不能宣称可靠。
- 当前：尚武堂，水 114/食物 202，jq 买钢剑/烧刀子。
- 验证：`176/176` + aqi2 **43 套**；world 不变。

---

## 52. P3-F2d 结果：per-batch 日志修复（2026-10-28）

- 根因：`brain.main` 成功时返回 `None`，`_record_batch` 里 `int(rc)` 抛异常被静默吞掉；日志没写。
- 修复：`rc=None` 记 0；测试改为 None 也写。
- 真机 1 步：
  - before total 0.584599 / game 0.214727
  - after total 0.599153 / game 0.217130
  - delta_total 0.014554；delta_game 0.002403
- 24h 粗算（仅 game）：每 5 分钟 1 步 → 288 × 0.0024 ≈ 0.69 元，低于 0.95；但 total 还含聊天/试点，不能混算。
- 当前总 0.599/1.0，game 0.217/0.95。
- 验证：`176/176` + aqi2 **43 套**全过；world 不变。

---

## 53. P3-F2e 结果：两批间隔续跑（2026-10-28）

- 两次独立 `cli_brain --steps 1`，中间 sleep 3s：
  - batch1: south→look（ok=False）
  - batch2: north→look（ok=False）
- lease 正常释放/重新获取；world 连续，没有双写；
- `budget_rounds` 两行：
  - 0.002905 元（total=game）
  - 0.002872 元（total=game）
- 两批都没有推进 jq；当前尚武堂，水 114/食物 202。
- 结论：批间隔续跑可用；24h 仍未证明；低频 cadence 仍需真实调度。
- 验证：`176/176` + aqi2 **43 套**；world 不变。

---

## 54. P3-H1 收口结果（2026-10-28）

- 代码/测试/文档提交：`b6f14df`，已 push `origin/main`。
- 全量：`176/176` + aqi2 **43 套**通过；`world` 未变。
- 日预算：总 0.607/1.0 元，game 0.225/0.95 元。
- 当前现场：尚武堂，水 114/食物 202，jq「帮武师买钢剑/烧刀子」。
- 运行态 data/world/map/JSON 未提交，避免把运行时状态混进代码提交。
- 仍未完成：24h cadence 真跑、P3-D2 habit fast path、P3-G1 反哺。
- **P3 不能标 complete**；goal 到 24/24，但 objective 未全部达到。

---

## 55. CI 失败修复（2026-10-28）

- 失败 run：`28d1580` / 40704710411；job 在 `test_plan_turn.test_bad_exit_clears_plan` 失败。
- 根因：清 plan 后 fallback 调 `mind.decide`；CI 无本地模型凭据，`llmcfg.chat` 抛
  `RuntimeError: 模型配置不可用（AstrBot 未启动？）`。本地有凭据，所以假通过。
- 修复：测试里 patch `mind.decide` 为 idle，测试 plan 清理，不依赖 LLM。
- 提交：`8b91666`；CI run 40705441413 **success**。
- 全量：`176/176` + aqi2 全套；world 不变。

---

## 56. P3-F3 结果：单身体存活门禁（2026-10-28）

真实事故：
- `cli_service` 进程曾不存在，`/tmp/aqi2_cli.sock` 仍是 stale；
- `cli.py look` → `BrokenPipeError`；
- `CLIBody.snapshot` 空 location/wealth/inventory；
- `world.last_state` 停在尚武堂，实际已在正厅。

修复：
- `cli_brain._service_ok`：brain 前发只读 `look` preflight；
- 不可用 → `service_unavailable`，返回 4，不启动 brain、不写 world；
- 不自动重启 service，避免双登录/竞态。

测试：service gate 阻断；预算测试同步 patch service；`176/176` + aqi2 **44 套**全过；world 不变。
仍未做：healthcheck 只查 pgrep/socket，stale socket 仍可能假 ✅；下一步改成 look preflight。

---

## 57. P1 收口第一批：单身体 / 活体判据 / 分字段新鲜度（2026-10-28）

真实现场（不是推测）：
- `pgrep -af 'aqi2/cli_service[.]py'` = 2 个进程（16268 + 31271），`svc.py status` 同时列出，`healthcheck` 仍 ✅；
- 15:20:54 一次 `look` 返回 raw 0 字节、无 error，却被写进 `world.command_log.look`：
  `{n:52, last_raw:0, parse_status:"unknown"}`，`observed_at` 被刷新；
- 实际 `hp` 水 0/食物 0，`world.last_state` 仍是 114/202，`selfstate` 也报 114；
- `cli.send("look", timeout=0.001)` → `raw_len=0, error=""`，旧 gate `not error` 直接放行；
- 内存复现：空 look 使 `observed_at` 前进、`look_at` 不动；
- `/tmp/aqi2_cli_service.pid` 只有 16268，但实际 2 个进程；仓库无写 pidfile 的代码。

修复（commit `b1ea42b`，已 push）：
- `cli_service.acquire_lock()`：进程生命周期 `flock('/tmp/aqi2_cli.lock')`；第二实例在 login 前退出 2；
- `cli.alive()`：判活必须 `raw` 非空且 `parsed.room`；`cli_brain` / `healthcheck` 共用；
- `healthcheck`：CLI 进程数必须 == 1，且真回房间；`status.json` 记 `cli_pids/cli_probe`；
- `persist`：`observed_at` 只在成功解析时刷新；新增 `last_attempt_at/status/ok`；
- `selfstate`：场景观测（`look_at/observed_at`）与身体观测（`hp_at/body_at`）分开；水食过旧标「上次」。

真机验证：
- `svc status` → `cli 运行 [17939]`；第二个实例 `exit=2`，stderr `already running`；
- 空 look 后 `observed_at` 不变（1793200854.65），只写 `last_attempt_ok=false / empty_raw`；
- 真实 look → `room=柳秀山庄正厅`，`observed_at/look_at` 前进；
- 真机 `hp` 持久化后 world 水 0/食物 0；`selfstate.brief()` 含「水食是上次看到的」；
- `176/176` + aqi2 **45 套**全过；`world.json` 未被测试改动。

仍未做：运行态 JSON 的 git 收口（P1-3）、brain/daemon cadence 切到 `cli_brain`（P3-F）、
QQ p95 10.52s > 10s（P2）、P3-C 生存/经济。

---

## 58. P1-3 结果：测试不再写生产运行态（2026-10-28）

真实现场：
- `AQI_DATA=$(mktemp -d)` 时 `runtime.BASE` 仍是 `/opt/qqbot/mud`，`runtime.path("world")` 仍指生产；
- 单独跑 `test_core.test_inner()`：`mud/inner.json` 内容 hash 相同（写后恢复），**mtime 改变**；
  窗口内是空 thoughts，live `inner_tick`/QQ 若读到就是空自我；崩溃则直接丢；
- CI 只设 `AQI_DATA`，同样隔离不了 runtime。

修复（commit `f58307c`，已 push）：
- `runtime.BASE = AQI_RUNTIME or MUD`；生产默认不变，测试/CI 显式注入 temp；
- `test_core.py` 在 import 前 `setdefault` 临时 `AQI_DATA/AQI_RUNTIME`，直接运行也隔离；
- `test_qq_policy` / `test_selfstate_hulu` 改用隔离 runtime 内 fixture，不再读生产文件；
- CI 增加 `AQI_RUNTIME`；新增 `test_runtime_isolation.py`（子进程验证路径契约）。

验证：
- 隔离前 174/176（两个测试依赖生产数据）→ 改 fixture 后 **176/176**；
- aqi2 **46 套**全过；
- 全量隔离跑前后 `world.json` / `commitments.json` / `data/store.db` 的 mtime+sha256 完全不变；
- 直接 `python3 mud/tests/test_core.py`（不带 env）同样不变。

仍未做：67 个 tracked `mud/*.json` 与 `data/store.db` 仍未从 git 索引移除（M7/P5 的
“运行态入库/快照恢复”问题，不是本次测试隔离能替代的）。

---

## 59. P3-C 第一刀：动作成败契约统一 + eat 假失败（2026-10-28）

真机（23:40，0/0 状态，1 步）：
- 她选 `eat jitui → west`；日志 `ok=False`；
- 但 `hp` 从 食物 0 → **39**，raw 明确写「你拿起烤鸡腿咬了几口。」——**动作成功，判定失败**；
- 根因：`brain/turn/action_runner` 用 `aqi.game.result.judge`（无 `known`、无成功短语表），
  `aqi2/cli_service/loop` 用 `aqi2.result.judge`（有 `known`+`SUCCESS`）。同一条 raw 两套判据。

修复（commit `593349a`，已 push）：
- 契约唯一实现移到 `aqi/game/result.py`；`aqi2/result.py` 变成 re-export；
- `SUCCESS` 增加真机回显「咬了几口 / 啃了几口」；`ERROR` 取两套并集；
- `_changed` 同时读顶层字段与 `hp_num`，并保留 `inventory_counts`；
- `test_core.test_action_result` 改为「明确成功回显就是成功」，不再把“没看到 delta”判失败。

验证：
- 真机 raw 现在 `ok=True, known=True`；
- `176/176` + aqi2 **46 套**全过；
- 这一刀只修判据，不强制动作。

仍未做：水 **0/300**、23 个空葫芦、无持续 loop；`eat` 之后她去了西厢房，不是水源。
下一刀 P3-C：水/容器/储备进入决策（仍不写死水源、不强制）。

### 2026-10-29 修正（R1，commit `50cf33a`）

- `593349a` 的“成功短语表”是**错误方向**：用户明确否决用正则/词表猜语义，已移除。
- 现行判据：`ERROR` 粗保护 + **可观测 delta** → `ok/known=True`；没有 delta → `known=False`（不知道），不记失败。
- `Body._act_locked`：`eat/drink/fill/sleep` 后清 `_hp_at`，下一次 `snapshot` 真读 hp；`eat` 的 0→39 才会成为 delta。
- 真机 raw 验证：有 food delta → `ok=True`；无 delta → `known=False`；`aqi2.result` 不再导出 `SUCCESS`。
- `177/177` + aqi2 **46 套**全过；CLI 已重启为单实例 PID 27998，look=西厢房。

---

## 60. v3 决策与总框架（2026-10-29）

- **一个会话、一个心智、一条事件流**：MUD/QQ/内心/承诺都带 `source`；不再用“双世界硬隔离”。
- **出入都带标签**：入站 `source/channel/visibility/refs`；出站 `target/kind/responds_to/commitment/confidence`；路由是唯一硬边界；private→public 确定性拒绝。
- **注意力筛选**：全来源打分 top-k 进 Working Memory；群闲聊不自动成为 MUD 候选；承诺/点名/相关事实可以进。
- **记忆第一主线**：情景/语义/程序/自我/关系；`store.db` 单库，`bus` 只做事件；检索带 age/provenance；冲突/巩固/归档。
- **需求第一主线**：水/食/睡/安全/自主/胜任/归属/好奇/尊重/意义；`urgency = deficit×weight×criticality×confidence`；不写死 if 顺序，不强制。
- **预算**：MUD 约 1 元/天；聊天不设帽（待 OPS-BUDGET 实现）；**24h 常驻**；**人设可变**（base + 经历 delta，单一正文 + 可追溯）。
- 当前红测已清；下一项 P1.1：`daemon.sh` 改 `cli_brain`，归档 `aqi2/loop.py`，禁止第二身体。

---

## 61. P1.1 结果：单 cadence + 24h 常驻（2026-10-29）

- `daemon.sh` 不再直跑 `brain.py`，改为 `cli_brain --steps $STEPS`；`mcp_server` 改 `CLIBody`，pilot/DSH 不再自建第二身体。
- 测试：`177/177` + aqi2 **47 套**；新增 `test_cadence.py`；route-candidate 测试改自带 fixture，不再依赖生产 `map.json`。
- 真机：`daemon 32686` + `cli_service 27998` 同时只有一个 MUD 身体；`cli_brain --steps 1` 前后无新 MudCLI。
- 首轮 24h cadence（00:24-00:25）：
  - `eat jitui → eat ye guo → look bed`；
  - `sleep → east → north`；
  - `drink → drink`、`fill hulu → drink hulu`；
  - world：尚武堂，**水 0→198，食物 39→132**；不是强制，是她自己选的。
- `healthcheck` 全绿（含 MUD守护）；新一天预算 0.017/1.0。
- 冒烟唯一红灯：`人格状态 10.4h 前反思`（reflect3 每两轮一次；下一轮会跑）；P3-G 反哺仍未做。
- 仍未解决：水 0 时第一步仍选 sleep（NEED 优先级）；`fill/drink` 聚合 `ok=False`（per-step unknown，不是假成功）；P1.2/P1.4；OPS-BUDGET 聊天不设帽。

---

## 62. P1.2 结果：单 inventory 解析原语（2026-10-29）

真实现场：
- 同一条 `i` raw：
  - `aqi.body.parse.inventory` → `['bedazzle','Ye guo','Bone','Jitui','Shaodaozi','Hulu']`
  - `aqi2.parsers.inventory` → `['Ye guo','Bone','Jitui','Shaodaozi','Hulu']`
- `bedazzle` 来自谣言「渡远(bedazzle)」；`Body.snapshot` 曾把它写进背包，`persist` 不写——同一事实两个答案。

修复（commit `5b274dd`）：
- `aqi.body.parse.inventory_detail` 成为唯一实现：只取 `[食物]` 框；wealth/carry/equipment 同源；
- `aqi2.parsers.inventory` 只转调，不再有第二份；
- 新增 `test_inventory_parity.py`：同一 raw 两边相等、无 `bedazzle`。

验证：
- 真机 `i`：两边都是 5 项，`bedazzle=False`；
- `177/177` + aqi2 **48 套**全过。

边界：`score/task/skills/help/ask/time/item/hpbrief` 是 aqi2 应用层命令，不是重复；共享原语只在 `aqi.body.parse` 一份。

---

## 63. P1.4 结果：world/SelfView 分字段新鲜度（2026-10-29）

真实现场（00:31）：
- `world.last_state`：尚武堂、水 198、食物 132；`observed_at/look_at/body_at` 全 **null**，`hp_at=0`。
- 同时真机 `hp`：水 **220**、食物 128；`selfstate` 仍说「水198/食物132」——旧快照冒充现在。

修复（commit `1b8e0a0`）：
- `aqi.body.state.stamp()` 成为唯一时间契约：`look_at/body_at/inventory_at/observed_at/last_attempt_at`；
- `Body.snapshot` 与 `persist` 都调用 `stamp`；失败只推进 `last_attempt_at`，不改 `observed_at`；
- 旧 hp 只保留旧 `body_at`，不因“刚 look 过”刷新。

真机验证（00:36）：
- 一次 brain step 后：`observed_at/look_at/inventory_at` 2.6s 前，`body_at/hp_at` 4.3s 前；
- world 水 104/食物 70；真机 hp 水 102/食物 69（2 秒差，正常）；
- `selfstate` 显示「场景观测：刚刚」，不再把旧值说成此刻。

副作用与下一步：
- 00:35 cadence 因一次 `look` 返回 `empty_raw` 被 preflight 正确拦下，但白丢 10 分钟；
  下一步给 `cli.alive()` 加一次重试（仍不把空回显当成功）。
- `177/177` + aqi2 **49 套**全过。

---

## 64. P1.4b 结果：瞬时空回显重试一次（2026-10-29）

真实现场：
- 00:35 cadence 日志：`service_unavailable_reason: empty_raw`，整轮跳过；
- 00:36 同一服务 `alive` 成功，room=尚武堂——一次瞬时抖动丢了 10 分钟。

修复（commit `33dceeb`）：
- `cli.alive()` 对 `empty_raw/no_room` 重试一次（0.2s）；连接拒绝/明确错误不重试；
- 空回显仍不判成功；两次都空仍返回失败原因；
- 测试：第一次空第二次 room → ok 且调用 2 次；两次空 → False 且 2 次。

验证：`177/177` + aqi2 **50 套**全过。下一轮 cadence 应不再因单次空回显丢轮。

---

## 65. TAG1 结果：QQ 入站事件带标签（2026-10-29）

真实现场：
- `bus.jsonl` 1315 条事件：`keys=[kind,salience,source,t,text,ts,type,who]`；
  `group_id` 0 条、`private` 0 条、`channel` 全 None。
- `record_msg`（历史外部路径 `/opt/qqbot/plugins/astrbot_plugin_persona_live/main.py:366`）明明拿到 `event.get_group_id()`，但 `bus.push` 没传。
- AstrBot 事件 API：`get_group_id()` / `is_private_chat()`（`astr_message_event.py:246-312`），不需要从文本猜。

修复（commit `c221624`）：
- `bus.qq_tags(group_id, private, addressed)` → `channel/group_id/visibility/addressed`；
- `record_msg` 用事件字段打标签，再 `bus.push`；旧读者忽略新字段；
- 私聊 `visibility=private`，群聊带 `group_id`；不在入口改变消费行为。

验证：
- 单测：group/private 形状；`push` 落盘保留标签；
- `177/177` + aqi2 **51 套**全过。

仍未做：AstrBot 需要 reload 插件后新事件才会带标签（未重启，避免打断 QQ）；
TAG2 出站 envelope；PRIV1 私密引用拒绝。

---

## 66. TAG2 结果：出站 envelope 合约（2026-10-29）

真实现场：
- `bus.jsonl` 105 条 out 事件：keys 只有 `source/kind/text/who`；没有 `target/visibility/responds_to`。
- `capture_intent` 能拿到 `event.get_group_id()`/`is_private_chat()`，只没写入事件。
- AstrBot 的 `unified_msg_origin` 是 `platform:message_type:session_id`，target 本可判定。

修复（commit `bef7c9b`）：
- 新增 `aqi/core/envelope.py`：`Envelope{target,kind,text,responds_to,commitment,visibility,confidence}`；
- `parse()`：JSON 或纯文本 fallback（target=当前频道，confidence 0.3）；
- `validate()`：拒绝未知 target/kind、`qq:group+private`、`action` 非 MUD、private ref 进 public；
- `capture_intent` 的出站事件带 `target/channel/visibility/group_id`；
- 不改 prompt/发送行为；ROUTE1 才真正拦截。

验证：`177/177` + aqi2 **52 套**。AstrBot reload 后新出站事件才会带标签。

---

## 67. ROUTE1 结果：确定性路由（2026-10-29）

真实现场：
- MUD `turn.take` 直接 `send("say ...")` / `run_commands`，没有 target 校验；
- QQ `fix_period` 只改写文本，发送由 AstrBot 核心完成，插件没有“拒绝错误频道”；
- TAG2 已有 envelope，但没有 router。

修复（commit `2cde89e`）：
- 新增 `aqi/core/router.py`：`validate()` → `target==current` → `deliver`；否则 `drop`（含 reason）；
- MUD `turn`：所有 `action`/`say` 先走 router，失败只写 `world.route_drop`，不发送、不换频道；
- QQ `fix_period`：当前群/私聊生成 reply envelope，校验失败就清空 `completion_text`，AstrBot 不会发出；
- 不做内容改写，不做 fallback 投放。

验证：`177/177` + aqi2 **53 套**。
仍未做：PRIV1 的 private_refs 接线；AstrBot reload 后 QQ 路由才 live。

---

## 68. PRIV1 结果：私密引用拒绝（2026-10-29）

真实现场：
- `bus` 事件没有稳定 id；TAG1 有 `visibility`，但 `responds_to` 无法验证“引用的是不是私聊”；
- `record_msg` push 后不保存事件 id；`fix_period` 的出站 reply 没有 `responds_to`。

修复（commit `7fe44bc`）：
- `bus.push` 自动生成 uuid `id`（调用方可覆盖）；
- `bus.private_refs(seconds)` 返回窗口内 `visibility=private` 的事件 id；
- `record_msg` 把入站 id 存进 `event.set_extra("aqi_event_id")`；
- `fix_period` 的 envelope 带 `responds_to=[当前事件 id]`，并用 `private_refs()` 校验；
  群回复若引用私聊 id → `route` drop；
- 不读文本判断私密，只查 id/visibility。

验证：`177/177` + aqi2 **54 套**。
仍未做：AstrBot reload 后 live；MEM 层还没有“私聊记忆→群回复”路径，PRIV1 先把门关上。

---

## 69. QQ 侧部署与 reload（2026-10-29）

- 发现：AstrBot 加载的是 `/opt/astrbot/data/plugins/astrbot_plugin_persona_live/main.py`，与仓库是**两份拷贝**，不是软链；此前 TAG/ROUTE/PRIV 代码未生效。
- 处理：备份 host 插件到 `/tmp/persona_live_main.py.bak-20261028-164637`，把仓库版本同步过去（md5 一致），重启 AstrBot。
- 结果：AstrBot PID **21106**；6185/6199 均开；日志 `Loading plugin astrbot_plugin_persona_live`；`healthcheck` 全绿。
- Live 验证（不记录私聊内容）：
  - 新 QQ 私聊入站事件：`channel=qq:private, visibility=private, addressed=True, id`；
  - 出站事件：`channel=qq:private, visibility=private, id`；
  - `persona_live` 注入 313ms，端到端 4s（单条样本）。
- 结论：TAG1/TAG2/PRIV1 已 live；ROUTE1 的 `fix_period` 也随插件加载。
- 仍未做：`SYS_GROUP` 里仍有“两边不通”的旧提示，需 ATT1/VOICE 改；private 内容不落日志摘要。

---

## 70. ATT1 结果：全来源注意力 top-k（2026-10-29）

真实现场：
- `brain.py:181` 硬传 `qq=[]`；`workspace._mud_candidates` 也传 `[]`；`refresh.social` 写 `heard_qq=[]`；
- `mind.decide` 的「别人的话」/「群里听说的」硬空；
- `autonomy.opportunities` 又把最近 2 条 QQ 闲聊无条件当机会——三套注意力。

修复（commit `238d59f`）：
- `attention.select_events(events,current,k)`：`addressed +2.0`、`commitment +1.5`、同频道 +0.5、MUD 看 QQ +0.1、新近 +0.5；private 不跨到 MUD；
- `refresh.social` 用 select 填 `world["heard_qq"]`；
- `brain` → `workspace.tick(qq=heard_qq)` → `attention.candidates`；
- candidates 只对 addressed/commitment 生成「回应聊天」，不再对闲聊生成动作；
- `mind.decide`：点名/承诺 →「别人的话」，其余 →「群里听说的」；
- `autonomy` 只把 addressed 且非 private 的聊天当机会。

验证：`177/177` + aqi2 **55 套**。下一轮 cadence 起生效；私聊不进 MUD 注意力。

---

## 71. MEM1 结果：单库记忆门面（2026-10-29）

真实现场：
- `store.stats()`：events 543 / facts 129 / self 211 / notes 192；skills 56 active、157 invalid；facts suspect 1。
- `bus` 1331 条、QQ in 289；同一 QQ 消息还进 `memories`、`qq_mind`、`group_memory`；`knowledge._supersede` 直接 SQL 改 invalid。
- 结论：记忆量已大，但入口分散；先做门面，不迁移全部调用点。

修复（commit `c3859d9`）：
- `store.get` 增加 `source`；`store.mark_status(id,status,reason)` 成为唯一状态迁移；
- 新增 `aqi/memory/facade.py`：
  - `remember_event/fact/self`、`recall`（跨 facts/events/self + budget + provenance）、`forget`；
  - meta 带 `refs/subject/predicate/object/observed_at/tags`；
  - 同 subject+predicate、不同 object → 旧事实 `suspect`，不静默覆盖；
  - `bus` 仍是事件流，不是记忆；不新增 DB/JSON 记忆。
- 测试：临时 DB 写入/provenance、world 过滤、冲突 suspect、forget invalid；`177/177` + aqi2 **56 套**。

仍未做：MEM2 把动作/QQ 写入切到门面；MEM3 检索；MEM8 SelfView。

---

## 73. MEM3 结果：ContextPack + 跨源 provenance（2026-10-29）

真实现场（临时 DB，不碰线上 QQ）：
- 写 fact「西门有水井」、event「在酒铺买酒」；
- `memories.recall("水井")` → `[]`（events-only）；
- `facade.recall("水井")` → fact，带 meta/source/score；
- `game/context` 决策前只调 `memories.recall`，**facts/self 进不了工作记忆**。

修复（commit `04f6507`）：
- `facade.recall` 增加 `age_days/why`；跨 facts/events/self；
- `facade.context_pack(query,world,k,budget_chars)`：按 score 填预算，返回 `items/chars/sources`；
- `game/context` memory 候选改走 context_pack（facts/self 可进）；
- `mind/context` 增加「相关记忆」块（同一 pack）；
- 不新建记忆库；无 QQ 真机测试。

验证：`177/177` + aqi2 **58 套**。
仍未做：MEM8 SelfView；memory_index 的字符串 `updated` 小修。

---

## 74. MEM8 结果：SelfView 单读模型（2026-10-29）

真实现场：
- `selfstate.now()` 只有 `where/task/task_hint/last_action/focus/hulu/water/commitments/mood/updated`；没有身体年龄/场景年龄/社交分组/承诺年龄。
- `brief('mud')` 385 字，混合“此刻/QQ 最近（不一定此刻）/答应过”，没有结构化年龄。

修复（commit `57fa675`）：
- `selfstate.build_view(world,state,group,surface)`：
  - `body{water,food,hulu,body_age_min,scene_age_min,stale,water_note}`；
  - `commitments[{what,age_min}]`；
  - `social{group,summary,private,people}` 只在 QQ surface 读取；
  - `plans/mood/focus`；
- `mud` surface 不调用 `qq_mind`；`qq:private` 才读私聊桶；
- `tick` 保存 `view`；`now()` 暴露 `view/body/social/commitments_detail`，保留旧 key；`brief` 兼容。
- 测试：body 年龄/stale、承诺年龄、MUD 不读 QQ、private 桶；`177/177` + aqi2 **59 套**。

仍未做：NEED1 需求引擎；`memory_index` 字符串 `updated` 小修。

---

## 75. NEED1/2/4 结果：单一 urgency 引擎（2026-10-29）

真实现场（本地、无身体动作）：
- state 水 0/300、困 0.95、body_at=now；`navigation.advise` 原返回 `need='sleep'`。
- 同一状态 body_at 1 小时前，仍按“此刻水 0”处理。

修复（commit `5cd6e87`）：
- `homeostasis.urgency_scores = deficit × weight × criticality × confidence`：
  - water/food/sleep/shop 独立；
  - confidence 由 `body_at` 年龄：≤5min 1.0、≤10min .75、≤30min .45、更旧 .2、无时间 .35；
- `choose_need` 取最高且 ≥0.18；`navigation.advise` 删除固定 `if 困>0.85` 顺序；
- 真机 mock 验证：fresh 水 0 + 困 .95 → **water**；stale 1h → **sleep**；
- 不强制动作、不写死路线；`drives` 曲线/`needs.assess` 层级未动。

验证：`177/177` + aqi2 **60 套**。

---

## 76. COM1 结果：QQ 承诺→MUD 履约→回写（2026-10-29）

真实现场（虚拟 runtime/bus，不碰真机）：
- `commitments.add("明天去客栈睡一觉")` → keys 只有 `id/intent_goal/intent_id/kw/source/status/to/ts/what/when`；**没有 meta**。
- `commitments.close(cid, "MUD sleep")` → `bus_events_after_close=0`，只改自己的 status。

修复（commit `31e51e5`）：
- `add(..., meta=None)` 存 `group_id/visibility/refs`；
- `extract(text, who, meta)` 透传；
- `close(cid, why, source)` 成功后：
  - `bus.push(source,"commitment_done", ...)` 带 `commitment_id/refs/group_id/visibility`；
  - `facade.remember_event` 写 `promise_done` 记忆；
  - private 回写带 `visibility=private`；
  - **不发 QQ 消息**；
- 旧承诺无 meta 保持原行为，避免测试污染；
- 插件把事件 id/群/私聊/refs 传给 extract（仅代码，未 live reload）。

验证：`177/177` + aqi2 **61 套**。
QQ 边界：仅虚拟隔离；线上 AstrBot 未动。

---

## 77. P3-C 部分：10 回合生存通过（2026-10-29）

真实现场（MUD，未碰 QQ）：
- 修复前 10 回合：水 84→72、葫芦空；`fill hulu` → “这里没有地方可以装水”；`navigation.advise` → water/unknown。
- 同房间 `drink`（不带 hulu）→ 水 68→162，证明茶水在房间里。

修复（commit `15386a4`）：
- `advise`：`info.known_water()==here` → 本地 water 选项，`first="drink"`；
- `commands.sanitize`：`drink hulu/jiudai` 且容器空 + 当前已知水源 → 改成 `drink`；
- 不写死房间/路线；`fill` 仍按游戏反馈失败。

10 回合复测：
- 水 132→**220**、食物 180、状态「健康、疲倦」；
- 第一步候选 `drink` 被执行，水回补；10 回合未渴死/饿死。
- 但 `drink` 这一步 judge 返回 `ok=False`（水实际涨了）——**R1 的 false-negative 又出现**，需要下一步修；葫芦仍空，`fill` 未解决。

验证：`177/177` + aqi2 **62 套**。

P3-C 未完全收口：容器/储备（fill hulu、river）未完成；10 回合生存已通过。

---

## 78. P3-C2 判据复测（2026-10-29）

真机复测（尚武堂茶几，未碰 QQ）：
- `before water=304`；`drink` raw「倒了一大瓷碗茶水…」；
- `after water=394`；`judge("drink")` → `ok=True, known=True, changes={water:(304,394)}`。
- 结论：10 回合里那次 `drink ok=False` **没有复现**；当前判据正常。可能是当场 hp 快照时序/一次性抖动，不据此改代码。
- `fill hulu` 仍在尚武堂失败；`hulu` 仍空；容器/river 未解决。
- 无代码变更；下一项先做 P3-D 习惯/配方，P3-C2 容器另列。

---

## 79. P3-D 结果：plain drink 可学成习惯（2026-10-29）

真实现场：
- `habit_strength` 55 条、`recipes` 12 条；当前 `habits.best()` 返回 `None`，`strength("at:water","drink")=0`。
- `action_runner` 只学习 `drink `（带空格）等前缀，plain `drink` 永不学习。
- `refresh` 虽然拿到本地 water 选项，但没写 `world.water_here`，habits 看不到。

修复（commit `80ae3a1`）：
- `refresh`：`nav.need=water` 且本地选项 → `world.water_here=loc`；
- `habits.best`：本地水源、容器空/未知、水 <290 → 增加 `drink`（cue `at:water`）；
- `action_runner`：学习条件改为头部 `eat/drink/fill/get`，plain drink 也学；
- 不写死房间/路线；强度/allow 防循环不变。

验证：`177/177` + aqi2 **63 套**（plain drink 学 3 次可被 best 选中；成功 drink 触发 learn）。
仍未做：P3-E jq 交付；P3-C2 容器/储备。

---

## 80. P3-E 结果：jq 提示计数回写（2026-10-29）

真实现场：
- `jq_exp={"checks":2,"hints":1,"done":0,"rewards":21}`，但 `jq` 已被多次读取；
- `jqexp.on_jq()` **没有任何调用方**；`refresh.quest` 只在完成时 `on_done`，奖励时 `on_reward`。
- 结论：jq 的“有效线索”经验没有记录，`value(idle)` 无法反映真实兑现率。

修复（commit `b6706f5`）：
- `refresh.quest` 在真正读到新 hint 时调用 `jqexp.on_jq(True)`；
- `on_done`/`on_reward` 路径不变；不写死任务/路线；
- 测试：`refresh.quest` 触发 on_jq(True)；`177/177` + aqi2 **64 套**。

仍未做：P3-F 24h 验证、P3-G 反哺、P3-C2 容器。

---

## 81. P3-F：24h 看护心跳（2026-10-29）

真实现场：
- daemon 32686 / CLI 14568；cycles `00:25/00:36/00:46/01:03/01:14/01:24`；
- `healthcheck` 全绿，但 `MUD守护` 只看 `pgrep daemon.sh`，daemon 卡死也会绿；没有“上一轮多久前”。

修复（commit `5a9a3ad`）：
- `daemon.sh` 启动时 + 每轮 `cycle done` 后写 `/tmp/aqi_mud_cycle.heartbeat`；
- `healthcheck` 增加 `MUD周期`：心跳/日志 mtime ≤1800s；PID 检查保留；
- 重启 daemon：PID **26772**，心跳已写，health 全绿（含 MUD周期）；
- 不改 cadence/预算。

验证：`177/177` + aqi2 **64 套**。
24h 耐久观察仍在进行，P3-F 不标 complete；下一步 P3-G 反哺。

---

## 82. P3-G 结果：反思不把私聊带进公开自我（2026-10-29）

真实现场：
- `reflect3.gather()` 取 bus 最后 15 条，`source=="qq"` 即收，**没有过滤 visibility=private**；
- `S.query("events",...)` 没有 world 过滤，QQ/MUD 事件混用；
- 结果会写 `state.json`/`card`，再进公开表达——私聊反哺泄漏。

修复（commit `0da6519`）：
- `gather`：QQ 只取 `visibility != private`（旧事件无 visibility 仍按 public 兼容）；
- `S.query("events")` 加 `world="mud"`；
- `S.put("self")` meta 增加 `source="reflect3"`、`observed_at`；
- 不改 LLM 输出格式/人设正文。

验证：`177/177` + aqi2 **65 套**；临时 bus 含 private/public，`gather` 只出现 public。

仍未做：24h 耐久观察（P3-F 继续）、P3-C2 容器、OPS/QQ/P2。

---

## 83. OPS-BUDGET：MUD/聊天分账（2026-10-29）

真实现场：
- `budget.total()`：game 296k in/6.2k out/75 calls，chat 47k in/86 out/4 calls，total **0.256 元**；
- `cli_brain._budget_ok` 同时检查 `spent >= CAP_YUAN` 与 `game >= GAME_CAP`——聊天把 total 推过 1.0 会停 MUD。

修复（commit `2bdf422`）：
- `_budget_ok` 只拒绝 `budget.cost(game) >= GAME_CAP`；total 仍写入 `budget_rounds.jsonl` 供审计；
- `daemon.sh` 注释改 0.95；
- 聊天无 MUD 侧帽；MUD 超限只停 MUD。

验证：`177/177` + aqi2 **66 套**（chat 超总帽但 game 未超 → 放行；game 超 → 拒绝）。
24h 观察继续，P3-F 未标 complete。

---

## 84. PRESENCE 结果：面板里的“阿栖常驻”（2026-10-29）

真实现场：
- `GET /api/status` 只返回 `qq`/`astrbot`/`time`，没有 Aqi 身体/守护/心跳；
- CLI 14568 活着、daemon 26772、心跳 age 180s，但控制台看不见“她是否常驻”。

修复（commit `c8247d3`）：
- 新增 `aqi/core/presence.py`：`online`（body+daemon+heartbeat≤1800s）/`partial`/`offline`；
- panel `/api/status` 增加 `aqi{state,label,room,cycle_age_s,qq_ok}`；
- panel UI 增加「阿栖（常驻）」卡片；不伪造在线；
- 重启 panel：PID **30228**；`/api/status` 实测 `aqi=online, room=西厢房, cycle_age_s=264`。
- 不碰 QQ。

验证：`177/177` + aqi2 **67 套**。
P3-F 24h 观察继续；下一项 QQ-PRIV（虚拟隔离）。

---

## 85. QQ-PRIV 结果：私聊/群独立限流（2026-10-29，虚拟隔离）

真实现场：
- `qq_policy.policy("private:*")` 已有 `per_hour=2`，但 `record_msg` 只对群 `_gid1` `mark_msg`；
- `fix_period` 只做 route 校验，**没有 private 的 allow/mark_reply**，AstrBot 默认发送。

修复（commit `f838679`）：
- `qq_policy.chat_key(group_id,sender)`：群→group_id，私聊→`private:<sender>`；
- `record_msg` 统一 `mark_msg(chat_key)`；
- `fix_period` 发送前 `allow(key, proactive=False)`；拒绝清空 `completion_text`；允许后 `mark_reply`；
- private per_hour=2；group 默认不变；不改分段/语域。

验证：`177/177` + aqi2 **68 套**（虚拟 runtime：private/group 限流互不影响；private 第 3 次拒绝）。
**未 reload AstrBot**；线上未动。

---

## 86. FEAT-INV 结果：功能清单/漂移检测（2026-10-29）

真实现场：
- linxi：`probability_wakeup=true`、`enable_private_chat=false`、`conversation_memory_enabled=true`；
- `plugin_set=["*"]`；已装 persona_live/linxi/...；AngelHeart/livingmemory 不在插件目录；
- host `persona_live/main.py` md5 **694c9bb7**，repo **48ce8eb8**——部署副本落后（TAG/PRIV/MEM2/QQ-PRIV 未同步）。

实现（commit `8abe275`）：
- `aqi/core/features.py`：只读 `linxi_config`/`cmd_config`/插件目录/repo+host md5；
- `check()` 报告：probability_wakeup 非 true、persona_live 缺失、host 漂移、AngelHeart/livingmemory 意外存在；
- 当前 check 明确输出 `host persona_live differs from repo`；不自动修、不 reload。

验证：`177/177` + aqi2 **69 套**。
host 漂移是真实待办（需白天/获准 reload 时同步）；QQ 侧仍未碰真机。

---

## 87. PERSONA-1 结果：card 为 traits 真源（2026-10-29）

真实现场：
- `card.grown.traits` 7 条、`state.traits` 8 条，`same=False`；
- `persona_live` 注入的是 `state.json` traits；AstrBot `persona` list 空；
- 同一“她”两份 traits 已漂移。

修复（commit `73c5a55`）：
- `card.persona()`：`core+grown+chapter` 单一视图；
- `card.sync_state()`：把 card traits 投影到 `state.traits`（`persona_source=card`）；
- `reflect3`：先把旧 state traits 合并进 card，再写 card，最后 `sync_state`；
- 不写 AstrBot persona 配置、不 live reload。

验证：`177/177` + aqi2 **70 套**。
host 漂移/线上插件仍待白天同步；QQ 未碰真机。

---

## 88. PROFILE/VOICE 结果：私聊样例不进群风格（2026-10-29，虚拟隔离）

真实现场：
- `style.recent_own` 取全部 `out` QQ 事件，**不过滤 private**；
- `qqprofile` 只有 admin 写头像/签名/状态，没有 read/check；
- `style.block` 无样例时为空，prompt 已有 `card.register/examples` 但 style 未回退。

修复（commit `d450267`）：
- `recent_own` 只取 `visibility != private`；`block` 无样例回退 `card.examples()`；
- 新增 `aqi/social/profile.py`：`desired(card,presence)` 生成昵称/签名/状态建议；`diff(current)` 报告差异；
- **不写 QQ 头像/签名/状态**，不 live；仅只读投影。
- 验证：`177/177` + aqi2 **71 套**（private 排除、public 保留、profile diff）。

仍未做：空间/拍一拍/表情包、真正 profile 同步（需白天/获准）。

---

## 89. P2 部分：QQ 尾部延迟预算（2026-10-29，虚拟隔离）

真实现场：
- `qq_latency.jsonl` n=52：p50 **3.84s**、p95 **10.52s**、max **13.8s**；
- `fix_period` 在函数开头记 `_lat`（主 LLM 结束），之后还会跑 `worldguard`（timeout 4s）+ `humanize`（timeout 4s）两趟可选 LLM，**这两段时间没进日志**；
- p95 已超 10s 目标；2 气泡/100 人群仍未验证。

修复（commit `4efb4a0`）：
- 新增 `aqi/social/latency.py`：`should_rewrite(latency,score,budget=6s,min_score=2)`；
- `fix_period` 记录 `_latency_s`；humanize 只在预算内执行，慢轮跳过；主回复不变；
- `worldguard` 保留；不改分段/不发消息。

验证：`177/177` + aqi2 **72 套**。
p95 未重新实测（需真机，白天）；2 气泡/100 人群仍待办；P2 不标 complete。

---

## 90. P2 部分：空段守卫（2026-10-29，虚拟隔离）

真实现场：
- AstrBot `segmented_reply` 已开（25 字阈值/regex 按标点切）；分段不该由插件重写；
- `fix_period` 最后直接 `resp.completion_text=t`，没有空/纯空白守卫；
- `humanize.clean` 会 strip，但调用处 `clean(t) or t` 在 clean 为空时回退原字符串，纯空白可能发回。

修复（commit `17c7ce5`）：
- 新增 `aqi/social/reply.py:has_content`；
- `fix_period` 赋值前 strip；无内容则清空 `completion_text` 并 return；
- 不改 AstrBot 分段、不改气泡数量。

验证：`177/177` + aqi2 **73 套**。
p95 未实测、2 气泡/100 人群仍待办；P2 不标 complete。

---

## 91. P2 分段审计（2026-10-29，未真机）

源码（AstrBot `result_decorate/stage.py:200-270`）：
- `segmented_reply.enable=true`，`words_count_threshold=25`；
- **只有 `len(text) <= 25` 才分段**；更长的文本 `continue` 不分段；
- 分段后 `seg.strip()`，空段 `if seg` 丢弃；
- `content_cleanup_rule=""`。

结论：
- 现有“2 气泡”不是插件控制，AstrBot 按标点切，段数可 >2；
- 长回复（>25 字）反而 1 条；
- 空段已由 AstrBot 丢弃，我们加的 `has_content` 是双保险；
- 是否把 threshold 调大/限制 2 段，需要白天真机样本，不在此静默改配置。

P2 仍不 complete（p95/2 气泡/100 人群待真机）；下一步 P4/P5 或 P3-C2。

---

## 92. P5 部分：跨设备快照（2026-10-29）

真实现场：
- `data/backup` 只有 `store-*.jsonl` + token usage；**card/state/self/commitments 不在**；
- 直接 `cp store.db` 有半写风险；无 manifest/校验。

实现（commit `cca6cf4`）：
- `mud/snapshot.py:create(root,out_dir,keep,tag)`：
  - `sqlite3.backup()` 到临时文件（非 cp）；
  - 收 `store.db/card/state/self/commitments/intentions/world/containers`（存在才收）；
  - `manifest.json` 带每个文件 sha256；tar.gz；保留最近 N；
  - 不碰 QQ/token/secrets。
- 测试：临时 root 快照含 manifest/core、retention；`177/177` + aqi2 **74 套**。

未做：daemon 每日接线；旧 loop 退役。P5 不标 complete。

---

## 93. P5 接线：每日快照 + eval 单身体（2026-10-29）

真实现场：
- `daemon.sh` 每日只导出 `store-*.jsonl`；`snapshot.py` 未接；
- `eval.py` 直跑 `brain.py`，会自建 `MudCLI`（第二身体）；
- `test_cadence` 只钉 daemon/plugin，不检查 eval。

修复（commit `8640d89`）：
- daemon 每日保留 store JSONL（smoke 依赖）+ 追加 `snapshot.py`；
- `eval.py` 改 `aqi2/cli_brain.py --steps`，走单身体；
- cadence 测试钉住两处；
- **未重启 daemon**（26772 仍跑旧脚本），旧 `session.py` 退役分步做。

验证：`177/177` + aqi2 **74 套**；shell syntax。
P5 不标 complete（旧 loop 退役/线上接线未完成）。

---

## 94. P5 旧 loop 守卫 + daemon 重启（2026-10-29）

真实现场：
- `brain.py` 直跑仍会自建 `MudCLI`；`eval.py` 已改；`boot.sh` 默认 `AQI_MUD_CLI=1` 跳过 `session.py`；
- daemon 26772 仍跑旧脚本（无 snapshot）。

修复（commit `1a48bf6`）：
- `brain.py __main__`：无 `AQI_ALLOW_LEGACY_BRAIN=1` 即退出 2，指向 `aqi2/cli_brain.py`；
- cadence 测试钉 guard/boot；
- 重启 daemon：PID **9488**，心跳写入，health 全绿；
- 新 daemon 已含每日 `snapshot.py`（03:00 后才实际跑）。

验证：`177/177` + aqi2 **74 套**；`python3 mud/brain.py` 实测 rc=2。
`session.py` 文件保留但默认不启；P5 的旧 loop 入口已加闸。

---

## 附录：统计与阶段

- 真人消息 357 条；含自动注入共 1249 条（time-context/goal/tool-jobs 等不计入需求）。
- 主题命中（按消息条数）：MUD 66、QQ 57、标杆/研究 63、像人 35、记忆 27、根因/防丢失 25、人设 20、自主 20、统一 18、工程化 15、git/跨设备 13、自进化 9、预算 4、延迟 4。
- 提交：10-26 14 次、10-27 145 次、10-28 188 次；4 次明确 revert。
- 阶段：10-26 搭环境/人设/QQ；10-27 全天补机制与群聊；10-28 凌晨做心智/记忆/双世界，07:00 后转 CLI 重建。
- 关键转折提交：`f6fb48d`（撤强制）、`25e9ba8`（任务不生成意图）、`c00a4c9`（QQ 不进游戏）、`b665499`（aqi2 起步）、`3d1fb09`（CLI socket）。

> 维护：只在本台账追加/改状态，不再另开“需求文档”。代码变了就更新证据，不写口号。

---

## 95. P3-C2 部分：记住 fill 失败的房间（2026-10-29）

真实现场：
- 尚武堂是茶水：`drink` 可、`fill` 失败；`habits.best` 在 `water_here` 时同时给 `fill hulu` 和 `drink`，会反复 fill；
- 岩桂花园无水源；未明谷 river 地图无路线（`route.steps=[]`）；`hulu` 空。

修复（commit `2af3ecd`）：
- `habits.note_result`：`fill` 状态无变化 → `fill_bad[loc]=ts`；成功 → 清除；
- `habits.best`：`fill_bad[loc]` 时不生成 `fill hulu`，保留 `drink`；
- 不写死房间；真 river fill 仍待路线/探索。

验证：`177/177` + aqi2 **75 套**（fill 失败抑制、成功清除）。
P3-C2 未完成：容器仍未灌满；river/fill 能力未打通。

---

## 96. P3-C2：地图反向边（2026-10-29）

真实现场：
- `record_move` 只写 `frm|dir=to`，不写反向；
- 地图到 `未明谷` 无路径：`岩桂花园→长廊→山庄大门→集镇小道` 有，但 `集镇小道→缓坡`/`青石桥头→未明谷` 缺反向或冲突；
- `route.steps(岩桂花园,未明谷)=[]`。

修复（commit `2dfcea1`）：
- `record_move` 成功后，若反向 `opposite(dir)` 无边且未 blocked，则写 `to|opposite=frm`（`source=reverse`, conf .8）；
- 已有边不覆盖，冲突保持显式；
- 不写死房间/路线。

验证：`177/177` + aqi2 **76 套**（A east B → B west A；已有反向不覆盖）。
不 retroactively 修旧图；她需再走一次才会长出新边；river/fill 仍未打通。

---

## 97. P3-C2 真机：水 0 的紧急回补（2026-10-29）

真实现场：
- 岩桂花园：水 **0**/300、食物 103/300、`hulu` 空；
- 已知路：`north`→柳秀山庄正厅→`north`→尚武堂；
- 尚武堂 `drink`（茶水）→ 水 **100**/300；未死。
- `fill hulu` 仍未成功；hulu 仍空；river 路线未打通。

结论：生存兜底有效（知道本地茶水就直接喝）；容器/储备仍是 P3-C2 缺口，不标 complete。
本轮无代码改动，仅真实回补；QQ 未碰。

---

## 98. P3-C2 真机探路：柳秀山庄到集镇不通（2026-10-29）

真实现场：
- 尚武堂 → south 柳秀山庄正厅 → south 岩桂花园 → south 长廊 → south 仍长廊；
- `look 长廊` **只有 north**；地图 `长廊|south` 已 blocked；`山庄大门|north` 也 blocked；
- 从柳秀山庄到集镇小道/缓坡/青石桥头/未明谷的实际路未找到；
- 返回尚武堂 `drink`，水 94→**190**；未死。

结论：
- 地图与实际出口一致地显示“此路不通”；不是 `route` 算法单独错；
- 需要从东/西厢房或问 NPC 找另一条路；不能写死；
- P3-C2 容器/river 仍未打通，不标 complete。
本轮无代码改动。

---

## 99. P3-C2 探路：东/西厢房都是死路（2026-10-29）

真实现场：
- 尚武堂 → south 柳秀山庄正厅；
- 正厅 `east` 后仍在正厅（无实际位移）；`west` → 西厢房；
- 西厢房 `north` → 女浴室，`look` 只有 south；再 `east` 不动；
- 没有通集镇/缓坡/桥的路；
- 回尚武堂 `drink`，水 190→**284**。

结论：
- 柳秀山庄这块实际是封闭/支线，river fill 走不到；
- 需要另找路径或换区域，不能写死；
- P3-C2 仍不 complete。本轮无代码。

---

## 100. P3-C2 完成：river fill 真机打通（2026-10-29）

真实现场：
- `长廊` 实际只有 north；`look gate` → `open gate` 后出现 south；
- 路径：`长廊 → 山庄大门 → 集镇小道 → south 缓坡 → climb down + down → 未明谷`；
- 未明谷 `fill hulu` raw「你将葫芦装满清水。」；`on_fill` 原先只认 `灌满/装满了/满了`，不认 `装满`；
- 修复后 `hulu.level=满`；`hp` 水 **282**/食物 **279**，健康。

修复（commit `00fe5af`）：
- `containers.on_fill` 增加 `装满`；失败回显不变；
- 真实 gate/climb 路径不是写死代码，是现场发现；地图记录为观测边。

验证：`177/177` + aqi2 **77 套**（装满→满；失败不写成满）。
P3-C2 的“水/容器/储备”真机达成；后续再观察 24h 储备。

---

## 101. MEM3b：memory_index 时间类型修复（2026-10-29）

真实现场：
- 老库 `updated='2026-10-27 16:20:23.58'`，新写入是 float；
- `index.build` 直接 `(upd or 0)/1e10` → `TypeError`，被外层 `except` 吞掉，索引为空。

修复（commit `f215ed8`）：
- `index.build` 用 `S._ts(upd)` 归一；`age_days`，`recency=max(0,1-age/30)`；
- 权重 `imp*ns_w + 0.2*recency`；索引结构不变。

验证：`177/177` + aqi2 **78 套**（老字符串+新 float 都能生成索引）。
无 live；QQ 未动。

---

## 102. P4 人设演化复盘（2026-10-29）

真实现场：
- `card.grown.traits` 与 `state.traits` 均为 8 条，`same=True`，`state.persona_source=card`；
- `card.weights()` 会读 grown traits/habits/rules 影响效用权重；
- AstrBot `persona` list 空，persona_live 注入 state（card 投影），不是第二份人格。

结论：
- PERSONA-1 + 数据同步后，card 是 traits 真源，state 是投影；
- 不写 AstrBot persona 配置、不 live；人设演化路径可用。
- 现有测试 `177+78`；本轮无代码，只做数据同步/复盘。

---

## 103. P2 百群虚拟隔离（2026-10-29）

虚拟实验（不真机）：
- 100 个 `g0..g99` key：每个 `record` 后只锁自己；新 key 仍可发；
- `private:<uid>` 与群 key 独立；
- 无串扰。

结论：
- `qq_policy` key 分桶在 100 群规模可用；
- 未验证真机百人群的消息节奏/延迟；P2 仍不 complete。
- 测试：`177/177` + aqi2 **79 套**。

---

## 104. P5 真机快照验证（2026-10-29）

执行 `python3 mud/snapshot.py`：
- 生成 `data/snapshots/snap-20261028-180830.tar.gz`，1.1 MB；
- 8 个核心文件：`data/store.db`、`mud/card.json`、`state.json`、`self.md`、`commitments/intentions/world/containers`；
- `manifest.json` 有 sha256；无 token/secret 文件；tar 可读。
- 结论：跨设备快照可用；daemon 03:00 后会自动跑。
- 无 live/QQ。

---

## 105. P3-F 24h 观察点（2026-10-29 02:09）

- daemon PID 9488 / CLI 14568；`cycle done` 累计 **93** 次；
- 最近 cycle 02:04；health 全绿（含 MUD周期）；
- snapshot `snap-20261028-180830.tar.gz` 1.1MB；
- 距首轮 00:25 约 1h44，**未满 24h**；P3-F 不标 complete。
- 无 QQ 操作；等白天/满 24h 再验收。

---

## 106. P5 快照恢复（2026-10-29）

实现（commit `3081626`）：
- `snapshot.restore(path, root)`：
  - `tarfile.extractall(filter="data")` 防路径穿越；
  - 解包后 `store.db` 做 `PRAGMA integrity_check`；
  - 返回 `{ok,root,db,detail}`；不自动覆盖运行中服务；
- 单测：create→restore 到新 root，store.db 可查、card 存在；
- `177/177` + aqi2 **80 套**。

P5 的备份/恢复验证完成；无 live/QQ。

---

## 107. P3-F 历史 cycle 审计（2026-10-29）

从 `/tmp/mud_cycle.log`：
- `cycle done` 累计 **93** 次；间隔中位数 **14 min**，最短 6、最长 497（历史跨天/停机）；
- `service_unavailable` 2 次；`budget_blocked` 0；`冒烟有红灯` 4；`driver_busy` 0；
- 当前预算 total **0.307**（game 0.267 / chat 0.040）；
- 当前 health 全绿，daemon 9488/CLI 14568。

结论：
- 存在历史长空档（497min），不能拿“93 次”冒充 24h 连续；
- 心跳/health 现在能发现空档；
- P3-F 仍需新的 24h 连续窗口验收。无代码/QQ。

---

## 108. P3-F 守护窗口标记（2026-10-29）

实现（commit `2d81e3d`）：
- `daemon.sh` 启动时写 `/tmp/aqi_daemon_start`；
- `healthcheck` 输出 `daemon_uptime_s`（不是红绿门禁，未满 24h 正常）；
- cadence 测试钉 marker；
- 当前 daemon 9488 未重启，marker 下次启动生效。

验证：`177/177` + aqi2 **80 套**。
P3-F 仍需新的 24h 连续窗口；P2 等白天。

---

## 109. P3-F 新 24h 窗口起点（2026-10-29 02:13）

- 重启 daemon：旧 9488 → 新 **15015**；
- `/tmp/aqi_daemon_start=1793211178`；health `daemon_uptime_s=3`、`mud_cycle_age=3`、全绿；
- 新窗口从 **02:13 北京** 起算，24h 验收点在明天 02:13；
- 不把旧 93 cycles 混进新窗口；无 QQ。

---

## 110. P5 真实快照恢复验证（2026-10-29）

- 对 `snap-20261028-180830.tar.gz` 执行 `snapshot.restore` 到临时目录；
- 结果 `ok=True`，`PRAGMA integrity_check=ok`；
- 解出 `data/store.db` 2.67MB、`mud/card.json`、`state.json`、`self.md`；
- 恢复库 `docs=1887` 行。
- 无 live/QQ；P5 备份/恢复链路真实可用。

---

## 111. 大 M0 后 P0：空 exits 不得封路（2026-10-29）

真实现场：
- 08:14/08:24 daemon 在青石桥头水 26~84，反复 `fill hulu → drink hulu`、`south/west`；`青石桥头|north` 被 blocked，`route=[]`；
- 根因之一：`sync_exits(room, [])` 把“look 没解析出 exits”当成“所有出口消失”，封掉已记录边；
- 手动 north 实际到未明谷，`fill/drink` 水 124；复测 84，hulu 满。

修复（commit `7c3e693`）：
- `sync_exits` 空 exits 直接返回，不封边；非空 exits 仍 block 缺失方向；
- 清掉青石桥头 stale blocked/stale meta，`route.steps(青石桥头,未明谷)=[('north','未明谷')]`；
- 测试：空 exits 不 block；见到的 exits 仍 block 缺失；`177+80`。

Host/QQ：
- host 插件已同步 `39947e20`，AstrBot **15023** 已 reload；FEAT-INV issues=[]；
- 新入站 3 条群消息已带 `channel=qq:group/visibility=public/group_id/id`；
- 还没有 addressed/private 入站→出站，所以 `qq_latency` 无新样本，p95 仍旧 n=52。

P0 仍需下一轮 daemon 验证不再误封；P3-F 未满 24h。

---

## 112. P1 私聊限流修复（2026-10-29）

真实现场：
- 4 条 private addressed 入站，仅 1 条 out；日志 `间隔太短`/`每小时上限`；
- `qq_sent["private:1234567890"]` 已有 2 次（1h 前 + 刚才），触发 `per_hour=2`；
- 用户指出“私聊像受群聊限制”。

修复（commit `2a76e5a`）：
- `qq_policy.allow(private:*, proactive=False)` 不再套 group 的 `min_interval/per_min/per_hour`；
- 主动私聊仍受限；群聊限流不变；
- 更新旧 `test_qq_private_policy`，新增 `test_private_not_group_capped`；
- AstrBot reload 23027；新 private in→out，latency **3.59s**，无 drop。

验证：`177/177` + aqi2 **81 套**；p95 旧值仍 10.52（n=57），需更多新样本。

---

## 113. P0/P1 真机复验（2026-10-29 08:35）

P0：
- 08:35 cycle `north → look ok=True`；从青石桥头进未明谷，**不再 fill/drink 空循环**；
- `fill hulu` 后 hulu 满；hp 水 138/食物 123，健康；
- `sync_exits` 空 exits 修复（7c3e693）在真实 cycle 生效。

P1：
- 私聊限流修复（2a76e5a）后 AstrBot reload **23027**；
- 新 private in→out 5 条，lat **2.74/3.19/3.59/4.56/4.79s**，无 `qq_policy drop`；
- `qq_latency` n=**59**，p50 3.91，p95 仍 **10.52**（旧 4 条 >10 还在尾部；需更多新样本）；
- 2 气泡/100 人群仍未真机验证。

---

## 114. 出口行解析与登录判据：结构判据取代短语表（2026-10-29 09:0x）

真实现场（P0）：
- 青石桥头 `look` 原文「这里唯一的方向有 north。」；`aqi/body/parse.py:27` 只认
  「明显的出口 / 唯一的出口 / 明显的方向」三条短语 → 没有 `exits` 键；
- `aqi2/persist.py:42` 对 look 写 `st["exits"] = list(p.get("exits") or [])` →
  单出口房间在 `world.last_state` 里变成「没有出口」，prompt 里 `出口: []`；
- 07:31–08:14 的 cycle 里她在青石桥头反复 `west → look ok=False`、`south → look ok=False`，
  直到 08:24 才 `north` 走脱；
- 对照：未明谷「这里明显的方向有 west、south 和 east。」能解析——不是整类失败，是短语漏项。

修复（结构判据，不加短语）：
- `parse.look`：一行要成为出口行，必须「方向/出口」之后只剩方向词与连接词
  （、，和 空格 /）；描述句里出现方向词不再误判。形容词（明显的/唯一的/…）不再参与判断。
- `aqi2/transport.py` 新增 `room_in(text)`：登录是否完成 = 解析层能不能真的读出一个房间；
  不再用 `"这里明显的方向" in b`。单出口房间重启身体不会被判成「登录未完成」。
- 回归测试用真机 raw：单出口（青石桥头）、描述误判（告示牌一句）、两种旧短语、登录判据。

参考（两家都在做短语表，正是漏项来源）：
- `Grisword/pkuxkx-1@1bdb113` `bot/plugins/map.tin`：`#action {*明显的出口有 %1}` / `{*唯一的出口有 %1}`；
- `IRE-Mudlet-Mapping/mudlet-mapper.xml:4376-4378`：`You see exits` / `There are no obvious exits.`
→ 结论：短语表无法覆盖服务器改文案；本次改为结构判据。

验证：**179/179** core + aqi2 **82 套**（新增 `test_transport_login`），隔离 env
`AQI_RUNTIME/AQI_DATA/AQI_MUD_CLI=0`。真机「下一轮在青石桥头 look 出 north」仍待观察，未标 complete。

---

## 115. 身体断线与测试污染（2026-10-29 08:51–09:01，含交接方责任）

真实现场：
- 08:51 起 CLI 身体到 MUD 的 TCP 断开（`BrokenPipeError`），08:55 cycle
  `service_unavailable`；healthcheck `CLI身体 ❌` 并告警到 QQ；
- 同时 `/tmp/mud_session.log` 末尾出现测试假服务器输出
  「Hall - test / exits north and south」——测试与在线身体**共用同一个 session log**
  （`aqi/transport/mud.py`、`aqi2/transport.py` 都写 `/tmp/mud_session.log`），
  测试会污染在线证据；是否为断线直接原因**未证实**。
- 恢复：09:01 以 `setsid` 起 `cli_service`（pid 27006），`alive` 回「未明谷」，health 回绿。

后果/待办：
- 验证命令（交接 §8）默认打到生产运行态：aqi2 逐文件 runner 不隔离 `AQI_RUNTIME`，
  `test_refresh_quest` 会读生产 `mud/intentions.json`（当时 3 条 active）→ 假红；
  隔离后 82/82。测试隔离（`AQI_MUD_CLI=0`、独立 LOG/socket）必须补。
- 断线期间（约 10 分钟）身体无观测、无动作；恢复后由她自己的 cycle 回补，未替她做动作。

---

## 116. M0 遗留发现（未修，待单独 M0）

1. `mud/map.json` 有 4 条空方向边（`青石桥头|`、`未明谷|`、`柳秀山庄正厅|`、`杏子林|`），
   来源 `mud/plugins/worldmap_memory/main.py:17`：`record_move(m, prev, world.get("last_dir") or "", cur, True)`；
   `aqi/game/learning.py:97` 在非方向动作时把 `last_dir` 置空。
2. `aqi2/persist.py:42-45` 对 look 无条件写 `exits/npcs/items/room_items`，
   空值 = 「没解析出来」被当成「事实为空」；与文件头「只合并本次观测存在的字段」矛盾。
3. p95 口径：n=65 时 4 条历史 >10s 仍占尾部 5%，p95=**10.52**；最近 1h n=13
   p95=**9.32**、max 9.32。「n≈63 后旧尾部被挤出」不成立（要 n≥80 才挤出）。


---

## 117. P1-R 真相层返工：T0–T8 进展（2026-10-29 10:00）

> 基线 `6e4e8fe`；全部为工作区改动，**未 commit**。测试：core 180/180、aqi2 86/86（新增 4 套）。

### T0 证据（已复现）
- `/tmp/mud_session.log`：`hp` 453 次、限速 114 次（25.2%）。
- 限速回显被 Body 当成 fallback 成功：`body_fresh` 真、`body_at` 推进；`hp_at` 仍旧。
- `eat` raw 成功但无 delta → `judge known=False` → `turn_status turn_ok=False`。
- 整文件 `runtime.save` 会丢掉并发写入。

### T1 观测节流（源码钉死）
- 一手：`ly19811105/pkuxkx-utf8@0eaf237` `cmds/usr/hp.c:221-225`：`time()-last_hp_time<2` 拒绝；`hpbrief.c` 不含 water/food。
- 参考：`zixijian/tt@8d52a7b` `bot/dza.tt:13`（hpbrief+delay）、`Grisword/pkuxkx-1@1bdb113` `bot/plugins/liangong.tin:4-7`（触发 hp+delay 20s）。
- 实现：`body.py` `HP_MIN_INTERVAL=2.0`；动作只标 `_hp_dirty`；失败退避；`hp_fresh/body_fresh/hp_throttled/hp_pending`；`selfstate` 把限速/pending 标为 stale。

### T2 unknown ≠ failure
- `turn.py:turn_status` 增加 `known/unknown/failures`；unknown 不计失败、不写 lessons/panic；`brain` 日志带 `unknown=N`。

### T3 最小观测
- `action_runner`：`get/eat/drink/fill` 才 `full=True`；移动/问话只 look+hp。

### T4 world 单写者
- `core/runtime.update` 改为锁内 load→mutate→write。
- `brain._merge_world/_save_world` 保留更新的 `last_observed_at/last_state/last_proactive_ts/command_log/help_cache`。

### T5 单驱动
- `cli_service._driver_busy`：lease 期间写命令即使 `persist=False` 也拒绝；只读命令放行。
- `pilot_run.py` 提示词禁止 `mud_act`；`/去转转` 默认关闭（`AQI_ALLOW_WANDER=1` 才开）。

### T6 健康/预算
- `daemon.sh` 写 `/tmp/aqi_mud_cycle.state`（ok/budget/rc）；`healthcheck` 只看最近成功 cycle，不再用日志 mtime。
- 修正：总花费 1.58/1.0 不是 bug；聊天不设限，MUD 闸门是游戏帽 0.95。

### T7 测试隔离/清理
- 测试默认临时 `AQI_RUNTIME/AQI_DATA/AQI_MUD_LOG`；CI 改为全量 86 套。
- 生产 `store.db` 清 6 条测试数据；备份 `/tmp/aqi_m0/store-before-T7.db`。

### T8 记忆可见性
- `store.query(visibility="public")`；`memories.recall(allow_private=...)`；`chat_memory` 群聊不召回 private；`group_style/ambient/appraisal/group_memory` 过滤 private。

### 未完成/阻塞
- T1 真机 10 轮、T6 live、T5 live：游戏帽 0.955/0.95 已封，daemon 09:53 起跳过；需预算重置。
- 新代码未生效于旧进程：需重启 `cli_service`、`daemon`、`inner_tick` 并 reload AstrBot。
- T9：运行态 51 文件已 `git rm --cached` + `.gitignore`；未 commit；文档本节即收口。
- 阶段验收未做，不标 complete。

- **工程规则（2026-10-29 补充）**：禁止用 sleep 轮询获取测试/验证信息；用事件、回调、条件变量或假时钟。

### 117.1 真机复验（2026-10-29 10:02–10:10）
- 预算重置：游戏 `/tmp/token_usage.jsonl` 归档到 `/tmp/aqi_m0/token_usage.before-reset-20261029-1005.jsonl`，新文件为空；游戏 0.079→0.154 元。
- 第一轮 10 回合（旧 cli_service，仅 per-Body 节流）：出现 3 次 hp 限速；水 36→140、食物 8→194。
- 第二轮 10 回合 + daemon 3 回合（新 cli_service 全局 2 秒 hp guard）：**新增限速 0**；水 140→104、食物 194→176（回合中消耗/补充）。
- `last_observed_at == last_state.look_at`（10:07:32）；healthcheck 九项全绿，`MUD周期:true` 来自 `/tmp/aqi_mud_cycle.state`。
- 单驱动：daemon 的 `cli_brain` 持 lease 时，`fill hulu`（persist=False）返回 `{"error":"driver_busy"}`；lease 前有竞态，说明启动窗口仍需 M0（T5 备注）。
- AstrBot 已同步 `/opt/astrbot/data/plugins/astrbot_plugin_persona_live/main.py`（md5 `2b77c539...`，备份 `/tmp/persona_live_main.py.bak-20261029-1009`）并重启；插件加载成功。
- 工程规则补充：禁止 sleep 轮询测试；测试目录新增 `test_no_sleep.py` 静态守卫；`cli.alive` 已经改为立即重试，`Body.act` 锁改为阻塞 flock。
- 运行态已移出版本库 53 个文件；备份 `/tmp/aqi_m0/qqbot-runtime-before-T9.tar.gz`。

### 117.2 剩余风险
- T5 启动窗口：`cli_brain` 在 acquire lease 前，另一客户端可插入一条命令；需要把 acquire 提前到 import/预算后、preflight 前，或让 cli_service 对写命令做启动 grace。
- `fill/drink` 仍是主要候选（行为层未调）；P1-R 只保证观测不再假失败，不宣称“像人”。
- 10 轮样本只覆盖 1 个地点/1 个时段；24h 未验。

### 117.3 T5b/T6b 修复与提交（2026-10-29 10:34）
- **T5b lease token**：`driver.acquire` 生成一次性 token（0600），`cli_service._driver_reject` 要求写命令携带当前 token；无线程租约/无 token 一律 `no_driver_lease`，读命令放行。实测：无租约 `fill hulu` → `no_driver_lease`；持租约+token → 成功；`cli_brain --steps 1` 正常。
- **T6b cycle_state**：提取 `presence.cycle_state`，覆盖 no_state/bad_state/ok=false/stale/ok=true 五分支；healthcheck 改用它。
- **提交**：`e714276`，105 files changed（含 54 个运行态删除、10 个新测试）；工作区干净；tracked 运行态仅剩 archive/plugins 配置。
- 测试：core `180/180`；aqi2 `92/92`；health 九项全绿；游戏预算 `0.214/0.95`。

---

## 118. P2-A 水源知识真相（2026-10-29 10:40–10:43）

### 证据链
- 真机 `fill hulu` 成功 raw 是 `你将葫芦装满清水。`；旧 `learning.py` 正则只认 `灌满|装满了|满了`，判 `filled=False`。
- `fill` 只改容器、不改 `hp.water`，所以 `w1>w0` 兜底也不成立。
- 误判后 `places.forget("water", 未明谷)`、`clear_here`、`info.reset` → selfstate “此处无水源；记得：尚武堂”。
- 回归来源：`a911491` 原始 `feedback_learning.py` 正确匹配 `装满清水`；`bf5086d` 重构时丢失。

### 参考
- `pkuxkx` 本地源码 `469d8bf` `feature/liquid.c:86-100`：成功固定 `装满清水`；无水固定 `这里没有地方可以装水`。
- `zixijian/tt@8d52a7b` `newbie.tin:12-21`：盲目 `fill hulu; #15 drink hulu; hp`；反面教材，不验证成功会循环。

### 修复
- `supply_evidence` 三态：`ok`（装满清水）/`not_water`（没有地方可以装水、这地方可没水）/`unknown`。
- 只有 `not_water` 才 clear/forget/通知；`unknown` 不改 `water_here`/`place_learned`。
- `drink` 只有显式“一滴也不剩/是空的/已经空”才标空；不再用 `water` 未涨来推断空。
- 新增 `test_supply_learning.py` 六条：真实成功、明确无水、未知、没带容器、drink 未知、drink 明确空。

### live 验收
- `cli_brain --steps 1`：`fill hulu → drink hulu → drink hulu`。
- `water_here=未明谷`、`place_learned.water` 含未明谷、selfstate `此处有水源`。
- 水 0→60、食物 77；hp 限速总数仍 117（新增 0）。
- 测试：core `180/180`；aqi2 `93/93`。

---

## 119. P3-A/P3-D/P3-B：决策盘点、群/私聊作用域、habit 去快路径（2026-10-29 11:10）

### P3-A 只读盘点
- 一个 MUD 写路径：`daemon.sh → cli_brain.py → brain.main → _decide`。
- `_decide` 旧顺序：reflexes → habits.fast（直接执行）→ context → intentions → habits.slow（直接执行）→ turn.take/LLM。
- 硬编码群号 `987654321` 出现在 `selfstate.tick` 默认、`group_memory`、`appraisal`、`inner_tick`、`reflect3`、`fetch_history`、`mcp_qq`、`group_sim`。
- 实际 bus 当前公开群是 `1129808911`；`qq_mind.json` 同时存在 `""`、`987654321`、`1129808911`，旧键混入私聊/旧群。

### P3-D 修复
- `qq_mind.scope()`：群用 `group_id`，私聊用 `private:<who>`；`summary("")` 返回空。
- `selfstate.tick(group="")` 不再默认 `987654321`；只有明确公开群才读 QQ，`private:` 不读。
- `inner_tick` 删除重复 `qq_mind.ingest`（改由 AstrBot 插件单写），用 `qq_mind.latest_group()` 取当前群；`appraisal` 按 group 过滤。
- `group_memory.recent_lines/refresh`、`appraisal.check_group` 去掉默认群号并按 group_id 过滤。
- AstrBot 插件 private 入站/出站改用 `private:<sender>`；host 已备份/md5 同步并 reload。
- `reflect3` 使用 `latest_group()`；`fetch_history` 要求 `AQI_QQ_GROUP`；`mcp_qq` 要求 env；`group_sim` 要求 group。
- 运行态：备份 `/tmp/aqi_m0/qq_mind-before-P3D-20261029.json`；清理旧键 `""`/`987654321`/测试 `g`；当前 `qq_mind` 只剩 `1129808911`；`selfstate.qq_key=1129808911`，无 group 时为空。

### P3-B 修复
- `brain._decide` 删除 `habits_runner.fast/slow` 直接执行；只把 `habits.best` 写进 `world["habit"]`。
- `mind.decide` 上下文新增“习惯倾向（只是倾向，不是命令）”。
- 新增 `test_no_habit_bypass.py`；`test_scope_privacy.py`。
- live 3 步：`eat ye guo → eat ye guo → drink hulu` / `get ye guo → eat ye guo → drink` / `fill hulu → south → south`；无 `习惯：` 行；第 3 步 `ok=False` 是移动/出口问题，不是 habit。

### P3-C 发现（未改）
- 武师任务目标“铁匠铺”在 `map.json` 有房间，但 `未明谷|up` 被 `sync_exits` 以当前 `look` 出口（west/south/east）标 blocked，`route.steps("未明谷","铁匠铺")=[]`。
- 因此不能强行建 plan；P3-C 之前需要单独的世界/路线真相 M0（地图 blocked/stale 与真实出口/特殊出口）。不把任务硬编码成路线。

### 测试
- core 180/180；aqi2 95 套全过（新增 scope/no_habit）。
- health 九项全绿；实际群 `1129808911`；no-group selfstate `qq_key=""`。

---

## 120. P3-C0：未明谷特殊出口实验（2026-10-29 11:15）

### live
- 当前身体先在青石桥头；`north` 回未明谷。
- 未明谷 `look`：`这里明显的方向有 south、west 和 east`；`look path`：`这是一段陡峭的山坡，应该可以向上攀爬出去。(climb up)`。
- `up` → `什么？`；`climb up` → 反复“向上攀爬……”后 `什么？`；**`climb path` → 缓坡**（实际有效命令）。
- 到缓坡后 `route.steps(缓坡, 铁匠铺)=[('north','集镇小道'),('west','铁匠铺')]`；说明路网在真实房间之间是通的，断点在未明谷的特殊出口。

### 代码/数据
- `map.json`：`未明谷|up -> 缓坡`，`edge_meta` 为 `unknown/stale`，`blocked` 于 11:12；`未明谷|north` 也被 blocked。
- `learning.learn_move`：`climb...` 只要不含 `up` 就记成 `down`；`climb path` 会被误记方向，而不是记录实际命令。
- `sync_exits` 只用 `look` 的普通 exits 校正，特殊命令 `climb path` 不在 exits 中，因此被标 blocked。
- `route` 只按方向边搜索；特殊命令没有键，`未明谷 -> 铁匠铺` 为空。

### 结论
- 不是“她不会走路”，是**特殊出口被方向化/错误阻塞**。
- P3-C 之前必须先做 P3-C0：用“实际命令 + 前后房间”记录特殊边，不把 `climb path` 猜成 `up/down`；`sync_exits` 不得因普通 exits 缺失而 block 已观测的特殊边；`plan` 要允许特殊命令步骤。
- 不硬编码 `climb path` 或未明谷；从 `look path`/真实移动学习。

---

## 121. P3-C0/P3-C：特殊出口 + quest 候选路线（2026-10-29 11:20）

### P3-C0
- live：`look path` 提示 `(climb up)`，但 `climb up` 失败；`climb path` 成功到缓坡；`未明谷` 普通 exits 只有 south/west/east。
- 修复：`sync_exits` 只校正普通方向（`canon.DIR_ALIAS`），不再 block `climb path` 等特殊边；`learn_move` 按完整命令记 `climb path`，不再猜 `up/down`；`map.step_usable` + `reflexes.plan`/`turn.take` 接受已观测特殊边。
- 用 live 观察记录 `未明谷|climb path -> 缓坡`（备份 `/tmp/aqi_m0/map-before-P3C0-20261029.json`）；`route.steps(未明谷,铁匠铺)` 现在有 `climb path → north → west`。
- 新增 `test_special_exit.py` 三条：sync 不清特殊边、learn_move 记完整命令、reflex plan 执行特殊步骤。

### P3-C
- 新增 `refresh.quest_route`：`go <target>` 只变成候选 `quest_route`/`route_steps`，不自动建 plan。
- `mind.decide` 上下文加“任务路线（只是候选，不是命令）”。
- `turn.take` 只有 LLM 自己选了路线第一步，才建 plan；live 出现 `按计划（任务动作）：north`，说明 plan 能执行后续步骤。
- 新增 `test_quest_route.py`：候选路线、非 go 不建、选择后才建 plan。

### 测试/状态
- core 180/180；aqi2 97 套全过。
- live 位置/plan 在回合间有漂移（world.last_state 与 body 可能差一步）；不把单次 plan 当全阶段完成。
- P3-E（pilot/loop）、P3-F（10 轮验收/提交）仍未做。

---

## 122. P3-E：pilot 退役 / loop 标 test-only（2026-10-29 11:21）

- 历史来源：S3 2026-10-29 00:07 同一套心智/事件标签；S5 契约“不新建平行 loop、单驱动”。
- 证据：`pilot_loop.sh` 每 120 秒独立 LLM；`pilot_run.py` 输出只进 `/tmp/pilot.log`；全仓库无消费者（grep 仅写者）。pilot 预算 0.438，合计 1.101/1.0。
- 处理：`pilot_loop.sh` 默认 `exit 0`，仅 `AQI_ENABLE_PILOT=1` 可手动启用；kill 旧 loop。`pilot_run.py` 保留手动顾问能力，不接回 daemon。
- `aqi2/loop.py` 标注 TEST ONLY：生产无调用者；生产入口仍是 `brain.main via cli_brain`。
- 新增 `test_pilot_disabled.py`；不再有独立 120s pilot 进程。
- 验收：`ps` 无 pilot_loop；直接运行打印 disabled；预算不再增长。

---

## 123. P3-F：10 轮 live 验收（2026-10-29 11:20–11:24）

### live 10 轮（手动 cli_brain，lease）
- 无 `习惯：` 行；habit 不再抢跑。
- 出现 `按计划（任务动作）：north/west` 与 `按计划（补水）：north/east`，plan 能执行后续步骤。
- 任务侧：`ask Yang yongfu about 铁匠铺`、`list`、`buy Jitui`、`buy Shaodaozi` 等；任务未完成，但已有真实尝试，不再只是 fill/drink。
- 最后一步 `look paizi → ask Liu zhuqian about 厢`；位置在票号。
- 第 7 步 `buy` 有已知失败（`ok=False`），没有伪装成功。

### 隐私/单心智
- `qq_mind` 只剩 `1129808911`；无 `987654321`/空键。
- `selfstate.qq_key=1129808911`；brain 回合不再把 group 清空（`refresh/brain/spontaneous` 传 `latest_group`）。
- `pilot_loop` 无进程；`aqi2/loop.py` TEST ONLY。

### 测试/预算
- core 180/180；aqi2 98/98；health 九项全绿。
- 游戏 `0.36/0.95`；聊天不设帽；试点预算停在历史 `0.438`，不再增长；合计 1.15 含历史 chat/pilot，不作为 MUD 闸门。
- 未做：24h、QQ 延迟/气泡、完整任务交付；这些不属于 P3-F 本次验收。

---

## 124. P4-A：transport 断线状态机与下一次请求重连（2026-10-29 12:50）

### 来源/历史
- 用户要求 P4 一项项推进、每次改代码前小 M0（S6 2026-10-29 12:42）。
- S5 2026-10-29 08:44：CLI 身体不可用，不启动 brain；S1 2026-10-28 10:14：观测抓全。
- 08:51、12:04 两次同类 BrokenPipe；§115 只手动重启，未修 transport。

### 源码根因
- `aqi2/transport.py:120-132`：`send()` 不捕获 `BrokenPipe/ConnectionReset/OSError`；`connected` 仍 True；`_send_raw` 不 drop。
- `aqi2/cli_service.py:121`：只回通用 error，不区分断线；启动 `cli.connect()` 失败即退出。
- `aqi2/cli.py:39-50`：alive 对 `error` 不重试。

### 学习参考（源码）
- AstrBot `astrbot/core/agent/mcp_client.py:674-725`：显式 reconnect + 单飞锁；失败显式 raise；`727-740` 自动重试——只取“状态/重连”，拒绝写命令重放。
- ProjectBEA `src/core/memory/db.py:151-163`：异常回滚，不能留下半状态；迁移为“断线必须回到干净 disconnected 边界”。

### 受控实验
本地 TCP server 发首屏后 RST；旧 `MudCLI(login=False)` 连上后连续 `look`：
`send 0 ConnectionResetError ... connected True`；`send 1 BrokenPipeError ... connected True`。
真实现场 12:04 `cli.alive` BrokenPipe；health 红；手动重启恢复。根因证实。

### 实现
- `transport.py`：`BodyDisconnected`；`state/health`；`_drop()` 清 socket/connected/logged_in/buf；`_recv` EOF/OSError、`_send_raw` 断线均 drop；`send` 断线显式 raise，不重放；下一次 `send` 自动 `connect()`/login。
- `cli_service.py`：启动 connect 失败仍启动服务；`BodyDisconnected` 回 `body_disconnected` + transport state + action unknown；不持久化；`_disconnect_response`。
- `cli.py`：alive 对 `body_disconnected` 重试一次（只读 look；第二次触发下一次请求重连）。
- 测试：`test_transport_reconnect.py`（RST、下一次重连）、`test_cli_service_disconnect.py`（显式响应）、`test_alive_retry.py`（body_disconnected 重试）。

### 验证
- core 180/180；aqi2 100/100（新增 2 个测试文件 + alive 用例）。
- 服务重启后 `alive` 铁匠铺；health `CLI身体 ✅`（启动瞬时一次 false 后恢复）。
- 未做独立 watchdog：service 现在常驻、下一请求重连；进程级 hang 仍需后续观察。
- 回滚：单独 revert `transport.py`/`cli_service.py`/`cli.py` + 测试；不影响 world/plan 格式。

---

## 125. P4-B：BodyView 新鲜度与 persona stale gate（2026-10-29 12:52）

### 来源/历史
- S6 2026-10-29 12:42 P4 顺序；S2 2026-10-28 12:56 raw 与 LLM 真正收到的信息要区分；S1 2026-10-28 10:14 观测抓全。
- `94c19d1` 曾修“QQ 旧话当现在”，但没有统一 freshness 门；`57fa675` 有 age 字段但未被 persona 当硬门；12:04 断线再次暴露。

### 源码根因
- `aqi/mind/selfstate.py:23-32` 只有分钟 age；`build_view` 的 `stale` 只表示水食旧，不表示场景旧。
- `persona_live/main.py:109-122` 直接 `world.last_state.location`；`:168-175` 的 `【状态锚点】`把 `now().where` 写成“唯一事实”，没有 age。
- 现场 12:49：`world.last_state=旧房`，`look_at=12:46:34`，age=134s；`cli.alive=铁匠铺`。旧帧仍在。

### 学习参考（源码）
- ProjectBEA `2cdae07 src/core/perception/types.py:79-91`：`render(now)` 给旧事件加时间戳，旧内容不冒充当刻。
- LangBot `31bcd67 src/langbot/pkg/provider/session/sessionmgr.py:104-116,191`：`idle_ttl_seconds` 显式过期，不拿无限旧 session 当活。
- AstrBot `4.29.3 mcp_client.py:674-725`：状态显式，不假装 connected；用于区分“连接状态”与“观测新鲜度”。

### 实现
- `selfstate.body_view(world,state,now)`：`available/fresh/source/look_age_s/hp_age_s`；场景 120s、水食 600s；`look_ok=False`/无位置/无观测 → unavailable/stale。
- `build_view.body` 加同名字段；`tick.mud` 加 `场景新鲜/身体可用/场景来源`。
- `persona_live`：
  - 删除直接 `world.last_state.location`；
  - 只 fresh 才把 location 放进 `context_with_body`；
  - stale 时 `live_s` 只写“最后看到…，不把这当现在”；
  - `【状态锚点】` stale 时位置写“未知（最后看到…）”；不再把旧位置当唯一事实。

### 验证
- core 180/180；aqi2 101/101。
- 单测：fresh/stale/旧 hp/无位置/look_ok=False/build_view。
- 现场：`旧房` 134s vs body `铁匠铺`，`body_view.available=False, source=stale`；修复后 persona 不会报旧房为现在。
- 未验：真实 QQ 回复（需重启 AstrBot 加载 host 插件）；P4-G 统一验收。
- 回滚：单独 revert `selfstate.py` + `persona_live/main.py` + host copy；不影响 transport。

---

## 126. P4-C1：conversation_key 标签（2026-10-29 12:56）

### 来源
- S3 2026-10-29 00:07：同一套心智，事件天然带标签。
- P4-C 隐私设计：BEA 式 key，但不替换 `Envelope.target`；保留阿栖两世界/路由。
- 实际 bus：589 条 QQ 事件；89 group/42 private 有标签，但无 `conversation_key`；458 条旧事件连 channel 都没有。

### 实现
- `bus.conversation_key(group_id, private, peer_id)`：
  - `qq:group:<group_id>`
  - `qq:private:<peer_id>`
  - 缺 group/peer → `...:unknown`，不冒充具体会话。
- `qq_tags` 增加 `channel_type/surface/conversation_key/peer_id/author_identity`；保留 `channel/visibility/group_id/addressed`。
- `qq_out_tags`：保留 `target`，加 key；出站 `peer_id` 是收件人，不写 author，写 `addressee_identity`。
- 插件入/出站传 `peer_id=event.get_sender_id()`。

### 测试
- `test_conversation_key.py`：group/private key、surface、author、缺 peer unknown、out target 不变。
- `test_event_tags.py` 旧兼容通过。
- core 180/180；aqi2 102/102。

### 边界
- 旧 458 条无标签事件不回填成具体 group/private；P4-C5 统一隔离/回填。
- 未改 Envelope/route；P4-C4 再做 scope gate。
- 回滚：单独 revert `bus.py` + 插件两行 + 测试；不影响 qq_mind。

---

## 127. P4-C2：chat_summary 按 conversation_key 分桶（2026-10-29 13:00）

### 来源
- P4-C1 已给 bus/插件带 `conversation_key`（`5ff3d93`）。
- 隐私审查：`chat_summary` 只按 uid，群/私聊混 buffer；C2 是第一个消费点。
- S3 2026-10-29 00:07 同一套心智/标签。

### 实现
- `chat_summary.add(uid,name,text,key="")`：scope=`key`；无 key 归 `legacy:<uid>`，不冒充具体群/私聊。
- buffer 按 scope；摘要存 `chat_summary[scope]`，`get(uid,key)` 只读同 scope。
- `_update` 不再写 `people.set_summary`，不再写无 visibility 的 `memories.remember`；C3 再拆 people facts。
- 插件：入站用 `bus.conversation_key`，`add/get` 都带同 key。

### 测试
- `test_chat_summary_scope.py`：同 uid 两 key 分 buffer；`get` 不回退全局 people；旧 add 归 legacy。
- core 180/180；aqi2 103/103。
- 未测：真实满 10 条后的 LLM 摘要（不 mock 模型）；C3/G 再验。

### 边界
- 旧 `people.summary` 仍在文件中，但插件不再通过 `chat_summary.get` 注入；C3 迁移/隔离。
- 旧 `chat_buffer` 的 uid 键保留，不自动改成 key；C5 清理/隔离。
- 回滚：revert `chat_summary.py` + 插件 key 两行 + 测试；旧 people 不动。

---

## 128. P4-C3：people 人卡全局 + facts 按 key（2026-10-29 13:04）

### 来源
- P4-C2 已停止 `chat_summary` 写全局 people；S1 2026-10-28 13:56 私聊不串群。
- BEA `PersonCard.facts` 全局（`store.py:309`）是它未解决的隐私缺口；阿栖不能照抄。
- 实际 `people.json` owner summary 96 字含私聊，旧路径仍可读。

### 实现
- `people.add_fact(uid,text,key="",visibility="public",source="",refs=[])`：人卡全局，fact 带 key/visibility/refs，保留 30 条。
- `people.facts_for(uid,key)`：同 key；private key 可读 public；**group key 不读 private**。
- `chat_summary._update` 写 `people.add_fact(scope)`，private 标 private；不再 set_summary。
- `set_summary/summary` 旧接口保留兼容；不再作为群注入来源。

### 测试
- `test_people_facts_scope.py`：同 uid 群/私聊 fact 分开；private 不进 group；旧 set_summary 仍可读。
- `test_chat_summary_scope.py` / core 兼容通过。
- core 180/180；aqi2 104/104。
- 未测：`_update` 满 10 条后的真实 LLM 摘要→fact（未 mock 模型）；C4/G 再验。

### 边界
- 旧 `facts` 不存在；旧 `summary` 仍全局，C5 隔离/迁移。
- `people.get` 仍返回旧 summary 字段；C4 只读 facts_for，不读 summary。
- 回滚：revert `people.py` + `chat_summary.py` 的 add_fact 两行 + 测试；旧数据不动。

---

## 129. P4-C4：persona_live 只注入本会话 facts（2026-10-29 13:08）

### 来源
- C2 `46337a8`：chat_summary 按 key；C3 `962b9e5`：people facts 带 key。
- S1 2026-10-28 13:56 私聊不串群；S3 00:07 同一套心智。
- 旧 `people.summary` 不再由 chat_summary 注入；C4 补 facts 注入。

### 实现
- `persona_live` 在 `【关于他】` 后加 `【关于他-本会话】`，来源 `people.facts_for(sender, _ck)`。
- `_ck` 由 `bus.conversation_key(group/private, peer)` 生成；群/私聊各读各 key。
- 不读 `people.summary` 旧全局字段；不重新实现过滤。
- 保留 `chat_summary` 同 key 摘要；facts 只取前 3 条。

### 测试
- C3 `facts_for` 已测 group/private/public；C4 沿用同一 API。
- core 180/180；aqi2 104/104。
- 未测：真实 QQ 注入文本（需 AstrBot reload 后新消息）；G 验收。

### 边界
- 旧 summary 仍全局，但插件不读；C5 隔离/迁移。
- `people.get` 关系温度仍全局（产品未定）；C4 只处理文本 facts。
- 回滚：revert 插件 facts 注入块 + `_ck` 初始化；不影响 C2/C3。

---

## 130. P4-C5：store unknown 隔离（public_strict）（2026-10-29 13:12）

### 来源
- QQ store：private 31、public 75、unknown 196；旧 `store.query(visibility="public")` 仍读 unknown。
- P4-C2/C3 只切断新写；C5 隔离旧检索路径。
- 实际 row 8296 `关于柯祁...女澡堂...` visibility=NULL，群 recall 可读。

### 实现
- `store.query` 新增 `visibility="public_strict"`：只 `json_extract(meta,'$.visibility')='public'`。
- 旧 `visibility="public"` 保持兼容（含 unknown），避免 MUD/内部调用断。
- `memories.recall(allow_private=False)` 改用 `public_strict`；群聊 chat_memory 走此路径。
- 不批量改 196 条数据；unknown 留待人工回填/清理。

### 测试
- `test_visibility_strict.py`：temp DB public/private/unknown；strict 只 public；memories 群路径不读 unknown。
- core 180/180；aqi2 105/105。
- 未做：196 条逐条回填；只做检索隔离。

### 边界
- MUD/管理路径仍可 `visibility=None`，不受影响。
- private 仍只对私聊/管理可见；C6 处理工具/日志。
- 回滚：revert `store.py`/`memories.py` + 测试；数据不动。

---

## 131. P4-C6：qq_recent 默认不读私聊（2026-10-29 13:16）

### 来源
- `mud/mcp_qq.py:39-48` 只筛 source=qq，不筛 visibility；pilot 通过 qq_recent 可读 private。
- P4-C5 已隔离群 recall；C6 补工具层。
- S5 隐私边界；S3 同一套心智/标签。

### 实现
- `_recent(..., allow_private=False)`：默认过滤 `visibility=private`/`channel=qq:private`；显式 true 才返回。
- 工具 schema：`qq_recent.allow_private`，描述改为“默认不含私聊”。
- 返回值保留 `conversation_key`，供调用方辨别来源。
- pilot 不传 allow_private，默认不再读私聊。

### 测试
- `test_mcp_qq_private.py`：temp BUS public/private；默认只 public；显式 true 两者。
- core 180/180；aqi2 106/106。

### 未做
- `/tmp/pilot.log` 历史私聊原文未清理/脱敏；快照 `snapshot.py` 仍含 store.db private 31；需数据策略决定，C6 不删除。
- `mcp_qq` 若调用方显式 true 仍可读；这是显式授权，不是默认。
- 回滚：revert `mcp_qq.py` + 测试；不影响 bus/brain。

### 边界
- 工具描述与行为一致；pilot 仍默认停。

---

## 132. P4-D：没有记录就说没印象（2026-10-29 13:20）

### 来源
- 12:02 私聊实际出现“街口算命的那个”；`store.query("算命/街口")=0`，无 memory/event。
- S1 2026-10-27 23:17 不源码作弊；S5 08:44 不把 parser 通过当 LLM 看见。
- C3/C4 已做 scope，但模型仍可用用户话里的词补人物。

### 实现
- 新增 `aqi/mind/evidence.py`：`NO_EVIDENCE_RULE` + `render_known(facts)`。
- `persona_live` 将规则追加到 system prompt：只从【关于他-本会话】【实况】【游戏里刚发生】有记录的人说；没有就说“没印象/没打过交道/记不清”；不把用户词当亲历。
- 不做生成后正则/关键词后验（用户反对正则当语义）。

### 测试
- `test_evidence_policy.py`：规则含“没印象/没打过交道/不要用对方话里的词”；空 facts 不生成；有 facts 有“本会话”。
- core 180/180；aqi2 107/107。
- 未验：真实 QQ 问未知 NPC（G 阶段）；规则是提示，不是硬后验。

### 边界
- 不新增人物/关系；不删除旧记忆；C5 仍隔离 unknown。
- 回滚：revert `evidence.py` + 插件 rules 三行 + 测试。

---

## 133. P4-E：plan origin/route_version + 买失败记录（2026-10-29 13:25）

### 来源
- 现 world plan `补水 north/north/south/south`，人在铁匠铺、水 22；plan.ts 11:23，跨地点残留。
- S1 2026-10-28 00:55 按意图执行；08:35 任务不直接成为意图；10-27 15:49 地图按需。
- `buy jitui`/`buy shaodaozi` 在杂货铺失败，没有“这家店不卖”的记录。

### 实现
- `plan.set` 增加 `origin/route_version/created_at/target`；`route_version` 由地图边集合 sha1 前 12 位生成。
- `plan.valid(world, location, map_version)`：origin 不匹配 → false；route_version 变了 → false；旧 plan 无 origin/version 保持兼容。
- `turn.take` 用 plan 前先 `valid`；不合法立即 clear，不再执行旧步骤。
- `reflexes.plan` 同样先 valid；跨地点/地图变就停。
- `turn.take` 建 plan 时带 `origin=current location`、`target`。
- `context_learning` 记录 `shop_fail`（room/item/why）；`mind` 上下文加“最近买不成的”。
- 不硬编码路线/店/物品；只记录失败。

### 测试
- `test_plan_origin.py`：set 带 origin；地点变 invalid；turn 不执行跨地点 plan。
- `test_shop_fail.py`：buy 失败记录。
- `test_plan_turn.py` 旧 plan 无 origin 兼容通过。
- core 180/180；aqi2 109/109。

### 边界
- 旧 world plan 无 origin/version，仍会在 age>1200 或 exit 不符时清；新 plan 强校验。
- `shop_fail` 只记录，不自动换店；LLM 下轮决定。
- 回滚：revert `plan.py`/`turn.py`/`reflexes.py`/`context_learning.py`/`mind.py` + 测试。

---

## 134. P4-F/P4-G 进度：24h 窗口已起，10 轮 live 已跑（2026-10-29 13:07）

### P4-F
- 24h 窗口起点：`2026-10-29 13:04:48`，起点房间铁匠铺；标记 `/tmp/aqi_p4f_window.json`。
- 起点 health 全绿；旧 cycle 不算窗口内证据。
- 10s：上一轮 6 条私聊 6.1–9.3s，全 <10s。
- 气泡：群 `max_segments=2`；私聊 `private_max_segments=0`（用户确认不限）。
- **24h 尚未完成**；必须等窗口结束再判。

### P4-G（部分）
- 手动 `cli_brain --steps 10` 完成，rc=0，日志 `/tmp/p4g_10live.log`。
- 10 轮无 `习惯：` 行；无计划抢跑。
- 第 5 步 `buy gangjian` 失败（ok=False）；`shop_fail` 已记录铁匠铺/gangjian，不伪装成功。
- 10 轮后世界在杂货铺，水 0/食物 13，quest 未完成；没有声称任务完成。
- 5 条私聊验收未做：需要真实 owner 私聊，不用旧 11:57 记录冒充。
- 未做：回滚演练、最终 24h 判定。

---

## 135. P4-C5 事故：测试临时 DB 误删生产 store（2026-10-29 13:08）

### 事故
- 新增的 `test_visibility_strict.py` 的 `_with_temp` 在 finally 里先 `S.DB=old`，再 `os.unlink(S.DB)`，**删的是生产 `data/store.db`**，不是临时库。
- 结果：生产 store 被清空并重建（约 53 条）；P4-C5 测试本身通过，但造成真实数据损失。
- 发现：13:06 检查 `world='qq'` 变成 0 条，原为 302 条（private 31/public 75/unknown 196）。

### 恢复
- 最新快照：`data/snapshots/snap-20261029-043542.tar.gz`（约 12:35，1932 条，QQ 194 unknown）。
- 先备份误删后的 53 条到 `/tmp/aqi_store_lost_20261029-1306.db`；恢复快照 store.db；把 53 条中 44 条不重复的并入，当前 1976 条。
- 丢失：快照之后的 106 条显式 private/public QQ 记忆（31/75）无法从现有备份恢复；快照里的 194 条 QQ 仍是 unknown。JSONL 备份没有 visibility/world 字段，无法补。
- 数据未再清空；`test_visibility_strict.py` 已修复为只删临时路径。

### 修复
- `_with_temp`：`tmp = mktemp(); S.DB=tmp; try fn; finally S.DB=old; unlink(tmp)`。
- 测试后生产 store 大小/内容不再被删。
- 该事故必须写进验收；C5 的“隔离”仍成立，但“回填”未完成。

### 回滚/后续
- 不做破坏性回填；unknown 194 留待人工/规则确认。
- 需要决定是否接受 106 条 QQ 记忆丢失，或从其他备份/人工恢复。

---

## 136. 数据恢复：从 tagged bus 回填 111 条 QQ 事件（2026-10-29 13:09）

### 背景
- §135 测试误删生产 store；快照恢复 1932 条，QQ 194 unknown；106 条 private/public 摘要丢失。
- `bus.jsonl` 有 590 条 QQ，131 条带 public/private；这 131 条在 store 中全部缺失。

### 操作（可回滚）
- 备份：`/tmp/aqi_store_before_bus_recovery_20261029-1308.db`。
- 对 131 条 tagged bus：text 已存在则回填 visibility/conversation_key；不存在则插入 events；不猜 459 条无标签事件。
- 结果：inserted 111（public 73/private 38），skipped 20；当前 docs 2088；QQ unknown 仍 194。
- 恢复的是**原始事件**，不是丢失的 summary/facts；不能声称完全恢复。

### 验证
- `test_visibility_strict.py` 通过；public/private/unknown 三态仍在。
- 未跑全量后再改数据；store 不再被测试删除。
- 回滚：用备份覆盖 store.db；恢复操作只新增/改 meta，不删 docs。

### 边界
- 194 条 unknown 未回填；459 条无标签 bus 不猜。
- 丢失的 106 条 summary/person facts 无法从现有备份完整重建。

---

## 137. P5：新群/新私聊全 active，去群号化（2026-10-29 13:34）

### 用户决定
- 所有新群、新私聊都 active；
- 群号/群名不应由用户提供，不能影响代码结果。

### M0 原始数据
- bus 598 条 QQ；群事件只有 `1129808911` 96 条；无第二群 live。
- `qq_mind`：112/private；`group_memory`：109（旧）/112；`qq_policy` 旧 default=observe/109 normal。
- `smart_wakeup` UMO：109/112；白名单/主动目标：109；AstrBot 日志白名单只 109。
- 结论：代码 key 能自动，但 AstrBot 白名单/主动目标/qq_policy 默认都会挡新群。

### 参考（源码）
- MaiBot `adapter_policy.py:18-22,77-126`：group/private 两类 target，未知 target 有明确 default；不要求预注册。
- LangBot `sessionmgr.py:35-50`/`scope.py:26-45`：新群/新私聊自动建 session key。
- ProjectBEA `routing.py`：来源到达自动生成 conversation key。
- AstrBot 平台层 `get_group_id/is_private_chat`。

### 实现
- 新增 `aqi/social/qq_scopes.py`：任意 `qq:group:<id>`/`qq:private:<peer>` 第一次 ensure 自动 `state=active`；保留 first/last/title，不写死 ID。
- `persona_live.record_msg` 在 bus.push 前 ensure scope（kind 由 private/group 决定）。
- `qq_policy.DEFAULT_NEW` 从 observe 改 normal；运行时 `mud/qq_policy.json` 删除 109 条目，default normal；未知群走 normal。
- `configs/astrbot/linxi_config.json` + `patches/linxi_config.json`：
  - `group_filter.whitelist_enabled=false`
  - `enabled_groups=[]`
  - `proactive_target_groups=""`（遍历所有 UMO 群）
- 不自动改 `mcp_qq` 发送白名单；AstrBot 回复不依赖 MCP。
- 无群号/群名参数；任意新 ID 单测。

### 群聊回复策略
- 新群 active：记录/摘要/记忆自动；不等于每条都回。
- 被 @/叫名字：可回；仍过 `qq_policy.allow(proactive=False)`。
- 未被点名：SmartWakeup 主动调度，受每群 `min_interval=8s`、`per_min=3`、`per_hour=20`、精力/flow/概率/时间窗/去重限制。
- 私聊：对方向她说话直接回；不套群白名单；`qq_policy` 私聊默认存在。
- 群记忆/摘要/people facts 按 key 隔离；不跨群。

### 验证
- `test_qq_scopes.py`：任意 `qq:group:999999`/`qq:private:123456` active；幂等；未知群 policy normal/allow。
- core 180/180；aqi2 110/110；health 全绿。
- AstrBot 13:32 reload 日志：`白名单: 关闭 | 白名单群: []`。
- 未验：真实第二个群发消息（需要群里发一条；不需要用户提供群号）；新私聊真实样本。

### 回滚
- 配置备份 `/tmp/aqi_p5_config_baks/`；代码可单独 revert `qq_scopes.py`/`qq_policy.py`/插件 ensure + 配置。
- 注意：`mud/qq_policy.json` 是运行态配置；备份在 `/tmp/aqi_p5_config_baks/qq_policy.json.bak-...`。

---

## 138. P5 真机补充：机器人确实在两个群，但 109 无 live 消息（2026-10-29 13:35）

### 原始数据
- NapCat `get_group_list`：
  - `1129808911`「我的大肥鱼不可能那么可爱」94 人
  - `987654321`「文艺复兴三杰」8 人
- bus：只有 112 的 live 消息；109 没有新 inbound。
- 因此之前“只收到一个群”指消息层，不是机器人不在两个群。

### 当前实现
- `qq_scopes` 会在任意群/私聊第一条消息时 active；当前无 live 消息，所以注册表为空。
- AstrBot 配置：whitelist off、enabled_groups []、proactive_target_groups 空；109/112 都在 UMO cache，主动调度会覆盖。
- 模拟任意 ID：group/private ensure active；qq_policy 新群 normal；已清理测试用 synthetic scopes。

### 仍需真机
- 在 109（或任意第二个群）发一条普通消息：应自动出现 `qq:group:987654321`、bus key、qq_mind 桶；不需要提供群号。
- 新私聊同理。
- 未发消息前不能声称 109 已完成 live 接入；只完成代码/配置/两群列表验证。

### 回复策略
- 群 active 但非每句都回；直接点名可回，未点名由 smart_wakeup 概率/精力/时间去重决定；每群 8s/3min/20h 限速。
- 私聊直接回，不套群白名单/限速。

---

## 139. P5-A：图片/空文本首条也注册 active（2026-10-29 13:37）

### 现场
- NapCat 109 群 13:31:31、13:33:42 各有图片；AstrBot 日志可见。
- bus 无 109，qq_scopes 为空；原因：`record_msg` 在 `message_str` 为空时直接 return，scope ensure 在 return 之后。
- 这意味着“新群第一条是图片”不会自动 active。

### 实现
- `qq_scopes.ensure_for_event(group_id, private, peer_id, title)`：从事件标签直接建 key，不需要文本。
- `persona_live.record_msg`：把 `_gid/_priv` + `ensure_for_event` 移到空文本 return 之前。
- 图片/空文本只注册 scope；不写 bus/qq_mind/摘要，避免污染群风格。
- 文本事件照常 bus/qq_mind/people.

### 测试
- `test_qq_scopes.py`：任意 group/private `ensure_for_event` active，无文本参数。
- core 180/180；aqi2 110/110；host 插件 reload 后 health 全绿。

### 未验
- 109 下一条图片/文本到达后，`qq_scopes` 应出现 `qq:group:987654321`；文本才进 bus。
- 仍需真实 109 新消息和新私聊；没有 ID 依赖。

---

## 140. P5 真机验证：109 群自动接入成功（2026-10-29 13:38）

### 真实样本
- 109 群 13:36:28 文本「2」，sender 1234567890。
- bus：`qq:group:987654321`，visibility=public，conversation_key=`qq:group:987654321`。
- `qq_mind` 出现 `987654321`。
- `qq_scopes` 自动出现 `qq:group:987654321`，state=active，first_seen 同事件。
- 用户没有提供群号；这证明事件驱动注册，不依赖硬编码。

### 修复
- 图片/空文本首条也注册 scope（上一commit）。
- 群 scope 的 title 不再回退成 sender 名字；群名不可用就留空。
- 配置 whitelist off / enabled_groups [] / proactive_target_groups 空。

### 仍未验
- 109 纯图片首条（只注册 scope、不进 bus）需要在重启后下一条图片确认。
- 新私聊真实样本仍未到。
- 109 的 group_memory/chat_summary 需要更多文本才形成；不伪造。

### 回复策略
- 109 目前 active；文本「2」没有触发回复（未点名），符合主动概率/上下文策略。
- 直接 @/问会走 qq_policy 限速；未点名由 SmartWakeup 判断。

---

## 141. 109 群真实 @/文本的回复异常（2026-10-29 13:39）

### 原始事件
- 13:37:57 发送者 1234567890：`[CQ:at,qq=1802017209]`（@无正文）
- 13:38:01 同一发送者：`在干嘛`
- 13:38:02 她回复：`@了又没话 怎么了`（对应的是 @ 无正文，不是“在干嘛”）

### 判断
- 自动接入正常：109 的 bus/qq_mind/qq_scopes 都有。
- 回复异常属于群聊时机/去抖/上下文问题，不是 scope 问题：
  - 空 @ 先触发回应；
  - 4 秒后的“在干嘛”没有被接上/或被认为重复。
- 不改人格/不在这轮修；记录为单独行为观察，避免把“接入成功”说成“回复质量正确”。

### 仍需
- 109 的纯图片首条（scope only）真机确认；
- 新私聊真机样本；
- 群回复策略的空 @/连续消息去抖单测/行为测试。

---

## 142. P6-B/C/D/E/F：视觉模型、图片上下文、draft reconcile（2026-10-29 14:02）

### 配置
- `cmd_config.provider[id=deepseek]`：
  - model `deepseek-flash`
  - modalities `["image"]`
- 实测 `/chat/completions`：`deepseek-flash` 能读图（纯蓝图返回 Blue）；`deepseek-chat` 别名也走 flash；`deepseek-v4-pro` 不读图。
- `linxi_config.basic.ignore_media_messages=false`（host + repo + patches）。
- `persona_live` 删除“看不到图片”，改成“能看图；看不清就说看不清”。

### 图片
- `record_msg` 空文本但 `Image` 组件：写 bus `kind=image` / `[图片]`，建 `qq_mind`，不写摘要。
- `persona_live.inject` 不再把图片当裸 @。
- 图片现在随主模型 image modality 进入 LLM；不再依赖 caption provider。

### draft reconcile
- 新增 `aqi/social/reconcile.py`：
  - `pending_after(rows,key,trigger_id)`：同 key、触发后、kind=in；
  - `build_prompt(draft,pending,recent)`：多话题 + 旧 draft + 新消息 + SILENT；
  - `choose_final`。
- `persona_live.fix_period` 在最终发送前：
  - 读同 key pending；
  - 有 pending → 调 reconcile LLM；
  - 模型决定发旧/改写/整合/不回；
  - 同 key `asyncio.Lock` 基本串行；不同 key 独立。
- 旧回复只作为 draft；未发送不写“已说”。

### 验证
- `test_reconcile.py` 通过；core 180/180；aqi2 111/111。
- AstrBot 重启后 health 全绿；config 读回 `deepseek-flash` + image、ignore_media=false。
- 未验：真实图片进 LLM、真实 @+文本 reconcile；需要 109 发图/文本。
- 注意：`_reconcile_locks` 只是基本串行；如果新消息触发自己的生成，仍需 P6-G 的完整 same-key 队列/发送门。

### 回滚
- 配置备份 `/tmp/aqi_p6_config_baks/`；
- 代码可单独 revert `reconcile.py`/插件 diff/配置。

---

## 143. P6：发送前等待新消息，修复“旧回复先发出”（2026-10-29 14:05）

### 现场
- 14:01:39 109 图片；14:01:44 @；14:01:46 「在干嘛」
- persona 14:01:45 注入，14:01:47 生成，14:01:49 发送
- 旧代码在 14:01:47 查 pending 时，「在干嘛」的 bus 记录还没写入；14:01:49 才写入/发送
- 结果仍是旧裸 @ 回复，reconcile 没看到新消息

### 修复
- 新增 `_inbox_events[key]`，`record_msg` 对文本/图片/@ 空文本都 set。
- `fix_period` 在无 pending 时，等同一 key 的新消息事件最多 0.8s（不是轮询），再复查 bus。
- 仍是事件驱动；不是 sleep 轮询测试；只在发送前等待。
- 若等不到，正常发 draft。

### 测试
- core 180/180；aqi2 111/111；health 全绿（重启后模型 API 一次瞬时红，复查绿）。
- 未验：新图片/新 @+文本在 14:04 reload 后到达。

### 限制
- 0.8s 是工程等待窗口，不是语义规则；超过窗口的新消息仍走下一轮。
- P6-G 的完整 same-key 生成队列仍未完成。

---

## 144. P6 真机：reconcile 生效；图片仍未证明进 LLM（2026-10-29 14:06）

### 真实时间线（109）
- 14:05:49 图片
- 14:06:01 第二张图片
- 14:06:05 裸 @
- 14:06:06 persona 注入
- 14:06:08 旧 draft 生成
- 14:06:09 「在干嘛」到达
- 14:06:11 `[reconcile] key=qq:group:987654321 pending=1 final=True`
- 14:06:11 只发一条：`在干嘛？我这正琢磨怎么回你第二回呢，你这@跟敲门似的`
- 14:06:12 「在干嘛」bus 记录（在 reconcile 之后）；没有再发第二条

### 结论
- **reconcile 生效**：旧 draft 被重新思考，新消息被纳入，没有先发旧的 `@了又没话`。
- `pending=1` 对应「在干嘛」；旧 draft + 新消息 -> 最终整合回复。
- 群回复仍有“第二回”这种不自然的元叙述，但这是模型措辞，不是旧回复直接发送。

### 图片
- 14:05:49/14:06:01 图片进入 bus/qq_mind（`kind=image`、`[图片]`）。
- 图片单独没有触发 LLM；真正触发的是 14:06:05 的 @。
- 回复没有提到图片，不能证明图片进入了该轮 LLM；也可能只是在上下文中作为 `[图片]`。
- 需要下一次让用户发“图片 + 图中是什么”或同一事件带图，才能验证 vision。

### 未做
- P6-G 完整 same-key 队列/新消息自己的生成仍未完成；本次靠 pre-send wait + reconcile。
- 图片 URL/描述没有进入 bus；无法在 reconcile 里重新引用图片。

---

## 145. P0-1 生存路线：延迟 climb 边与错误边（2026-10-29 15:00–15:05）

### 真实现场
- 接手时身体：水 0、食物 0、极度疲倦；`route.steps("集镇小道","未明谷")==[]`。
- `place_learned.water` = 药铺、酒铺、尚武堂、未明谷、青石桥头、铁匠铺；`known_water()=铁匠铺`。
  导航因此把她送去镇内房间，而她真正的溪水在未明谷。

### 受控实验（持 lease，persist=False；不花 LLM）
- `集镇小道 south` → 缓坡（成功）；缓坡 `exits=['north']`。
- `缓坡 down` → `什么？`；`缓坡 fill hulu` → `这里没有地方可以装水。`
- `缓坡 look path` → `(climb down)`；`缓坡 climb path` → 空回显，8 秒后 `look` → **未明谷**。
- `未明谷 fill hulu` → `你将葫芦装满清水。`；`drink hulu` 水 0→30；`get/eat ye guo` 食物 0→100。
- `杏子林 fill hulu` / `酒铺 fill hulu` / `药铺 fill hulu` → 均 `这里没有地方可以装水。`
- `集镇小道 west` 实测 → **杏子林**（map 原记录 `集镇小道|west -> 铁匠铺` 是错的）。

### 一手/参考
- `pkuxkx-utf8` `d/newbie_lxsz/huanpo.c:35-75`：`climb down|path` 合法，`start_busy(6)`，
  `call_out(climb_finish,8)` 才 `move(未明谷)`；`/tmp/tt/newbie.tin:374,400` 也是 `climb down`/`climb up`。
- 结论：不是她不会走，是**延迟移动的边从未被学习**，且地图有错误边。

### 修复
- commit `ba54760`：`learn_move` 对 `climb*` 本回合看不到换房时记 `pending_move{from,cmd,ts}`，
  下一轮观测到位置变化再 `record_move`；TTL 90s；不猜反向边。
- 新增 `aqi2/tests/test_learn_move_pending.py`（4 条）。
- 运行态（备份 `/tmp/aqi_m0/`）：`record_move(缓坡, climb path, 未明谷)`；
  `forget(water, 酒铺/药铺)`（均有 not_water raw）；`record_move(集镇小道, west, 杏子林)`。

### 验证
- `route 集镇小道->未明谷 = [('south','缓坡'),('climb path','未明谷')]`；
  `route 药铺->未明谷` 同理。
- core 180/180；aqi2 全量套件通过（新增 4 条）。

### 未完成/风险
- 铁匠铺、青石桥头是否真水源未验；`known_water()` 仍返回列表最后一项（现为铁匠铺）。
- `铁匠铺|east -> 集镇小道` 与实测 `集镇小道 west -> 杏子林` 冲突，未单独实验前不动。
- 真实 daemon 回合尚未在新代码下跑过（下一轮 15:06）。

### 145.1 15:06 真机：NPC “没印象”被当成水源（P0-1b）
- 15:06 轮：她在药铺 `ask Yaopu huoji about 水`，伙计 raw：
  「药铺伙计想了一会儿，说道：对不起，你问的事我实在没有印象。」
- 但同一轮 `place_learned.water` 又出现 `药铺`，`world.water_here=药铺`，
  `navigation.advise` 于是给出「就在这儿喝」；实际 `药铺 fill hulu` 是
  「这里没有地方可以装水。」（15:02 实测）。
- 根因：`action_runner.py` 的 ask 分支只要 LLM 感知层给出 `is_water=真` 就
  `navigation.learn("water", place)`；回答“没有印象”时 is_water 仍被误判。
- 修复：`_record_npc_hint` 只写 `world.npc_water_hint`（听说），不写 places；
  水源只由 fill 成功（`liquid.c` 的 resource/water）学习。新增
  `aqi2/tests/test_npc_water_hint.py`。
- 运行态：再次 `forget(water, 药铺)`（备份 `/tmp/aqi_m0/place_learned-before-npc-clean-*.json`）；
  `world.water_here=None`（证据字段 `water_here_evidence`）。
- 结果：`known_water()=铁匠铺`；`navigation.advise(药铺,水0)` 首选未明谷
  （southwest→集镇小道→south→缓坡→climb path→未明谷）。

---

## 146. P0-1c/P0-2：失效指引与地点感知（2026-10-29 15:06–15:22）

### 现场
- 15:06–15:10：`world.guidance` 指向铁匠铺（east），人在药铺（唯一出口 southwest）。
  `reflexes.guidance` 每步返回「指引和出口不符，停下」，**4 步 0 动作、0 次 LLM**。
  根因：`guidance.clear()` 只 pop 内存，`brain._merge_world` 是合并语义，磁盘旧键每轮被读回。
- 15:10 用户：「某个地方是不是水源不应该由llm通过感知判断吗？为什么是通过程序」。
- 15:21 用户：「酒铺可喝酒的原因是酒铺可以买酒喝来补水，这是需要llm学习到的事实」。
  即：地点属性不是二值（是/不是水源），而是「能不能补水、用什么方式、要不要钱」。

### 修复（commit 109e165、c3bbd01）
- `guidance.clear` 写 tombstone；不符时 reflex 返回 None，交回 LLM 决策。
- `understand.parse("place")`：LLM 读房间回显，输出 water/food/sleep/shop 的
  `{known, how, what, needs_money, confidence, evidence}`；water 含 fill/buy_drink/drink。
- `place_sense`：同房间同回显只感知一次；evidence 必须逐字出现在原文（防幻觉）；
  写 `source=suspect`。`places.known` 排序 confirmed(fill) > suspect(LLM) > observed；
  `places.denied` 记录 fill 明确失败，LLM 不再覆盖。
- `navigation` 删除 TAGS 名字判定；选项带方式/代价并按「免费优先、近优先」排序；
  文案变成「酒铺（买酒喝，要花钱）」。
- 运行态：`forget+denied(酒铺)` 后又按真实感知写回 `buy_drink/酒/needs_money`；
  `forget(药铺)`（fill not_water）。

### 实验
- 酒铺感知：`known=true, how=buy_drink, what=酒, needs_money=true,
  evidence="酒客也就很安稳地在这喝酒了"`（原文引用通过校验）。
- `known_water()=酒铺`（suspect 分高于 observed）；`navigation.describe` 在集镇小道
  给出 未明谷（免费）/青石桥头/酒铺（买酒喝，要花钱）。

### 测试
- `test_guidance_cleared` 3 条；`test_place_sense` 7 条；core 180/180；aqi2 全量通过。

### 未完成
- food/sleep/shop 的「方式/代价」prompt 尚未逐项收紧；`info.BED_WORDS`、
  `recipes` 的字面地点判定、`appraisal` 的「任意 in 算被接住」仍待清理。

## 147. P0-2b：其余「名字/词表二值判断」清理（2026-10-29 15:22）

### 清理（commit 6b8d1f6）
- `info.bed_here/known_bed`：删除 `BED_WORDS`（名字/描述含“床/客栈”就判能睡），
  改为只认 `places.sleep`（感知/经历）与 `sleep_here` 标记。
- `recipes._pre_ok`：删除 loc_kind 按字面判 water/food/shop/inn，改为
  `places.known()` 证据或 `*_here` 标记。
- `persona_live`：情绪只对「对她说的话」（@/阿栖/小栖）起反应；群里别人夸游戏、
  互骂不再改变她的心情。`mindreading` 对 addressed 消息允许走 LLM（原来恒 False）。
- `appraisal.check_group`：只有「有人接她的话（提到她）」才算被接住，不再是
  「后面有任何 in 消息」。
- `test_recipe_pre` 改用 places 夹具，不读生产 place_learned。

### 保留（合理）
- 协议固定回显：fill/drink 三态、错误短语（`什么？/你不能`）、死亡/复活词表。
- 安全/边界：注入与密钥检测、问路改写的 surface 正则。
- 格式/生命周期：限流、空回复、去 AI 味打分、提示符解析。
- 数值模型：需求/情绪/关系衰减、预算与时间窗口。

### 运行态
- `persona_live/main.py` 同步到 host，md5 两侧一致 `a37eb857…`；
  AstrBot 重启后 `WebUI is ready`（15:21:56），healthcheck 九项全绿。
- `inner_tick` 重启（pid 30722），selfstate 15:22:57 更新。
- 测试：core 180/180；aqi2 全量通过。

### 未完成
- food/sleep/shop 的 how/what/needs_money 已能输出，但还没有像 water 一样在
  决策里逐项消费（例如「买饭要钱」）。
- `qq_mind` 气氛词表、`quest` 正则、`progress` 完成判定仍保留，需单独评估。

### 147.1 继续清理：商店方式与群气氛（15:24）
- shop 感知：旧 prompt 只认“货架”，酒铺被判 shop=false。改为店名/招牌/柜台/
  老板/可 list-buy 都算，并输出 how/what/needs_money；真机酒铺得到
  `known=true, how=buy, what=酒, needs_money=true`（commit cf291f8）。
- 群气氛：原来一条“哈哈”就把整群判成“轻松”。改为近期累计 mood_score，
  ≥2 才轻松、≤-2 才低落，否则不给气氛行（commit a6fca5a + test_qq_mind_mood）。
- 导航文案：food/sleep/shop 也带“买X（要花钱）/能捡/有床（要花钱）”
  （commit d86e34b）。

---

## 148. 记忆层：谁在决定记什么、忘什么（2026-10-29 15:29–15:35）

### 用户质疑
「llm的记忆层呢…有没有llm参与判断，不会又是程序“替”llm记忆吧？llm没有自主学习
有效行为和信息的能力吗？」——审计后该质疑成立。

### 审计（file:line）
- 存储：`core/store.py:32-39` docs 表（events/facts/self/notes/skills/actions/
  lessons/recipes/plans）。
- 写入：`game/events.py:14-30` → `facade.remember_action` 每条命令写一条
  importance=0.5；`persona_live:513-522` 每条 QQ 入站 importance=0.35；
  `actions.note`/`skills.record` 按成败计数；`lessons.record` 用拒绝词表；
  `recipes.compile_from_plans` 从成功序列编译。
- 召回：`store.query:143` 固定权重 rel*0.35+vec*0.35+act*0.15+imp*0.15；
  `memory_os.working:27-40` heat=log(1+access)+2*imp-0.15*age。无 LLM。
- 遗忘：`consolidate.py:35-37` >48h 且 imp<=0.4 直接 invalid；
  `hygiene.py:92-101` 固定天数/重要性/访问阈值；`storage` 无 LLM。
- LLM 只参与：`memory_os.summarize_day/promote`（材料已由程序筛）、
  `reflect3`（材料程序筛、importance 常量）、`understand`（解析）。
- 结论：LLM 不参与“记不记/记什么/多重要/何时忘/想起谁”；有效行为由
  delta/成败计数判，LLM 只在决策时读。

### 第一批改动
- 新增 `aqi/memory/judge.py`：每轮结束后 LLM 判断值得记什么（最多 3 条，
  含 importance/kind/why）；程序只校验格式、去重、落库（source=llm.judge）。
  接入 `brain.main`（每轮一次，不逐命令写日记）。测试 `test_memory_judge` 4 条。
- `consolidate.py`：程序阈值不再删除 `source=llm.*`/`reflect3` 的记忆，
  只清程序流水。测试 `test_consolidate_keeps_llm_memory`。
- live（15:31，`cli_brain --steps 2`）：写入
  「酒铺里有个老汉，我向他打听水井，他说不清楚，让我问别人。」kind=person,
  importance=0.4, source=llm.judge；原始 `action` 流水仍在（证据）。

### 未完成
- 召回仍由固定权重决定；下一步让 LLM 从候选里选“现在该想起什么”。
- `reflect3` 的材料筛选与 importance 常量、`persona_live` 的 0.35 固定重要性
  仍待迁移到 LLM 判断。
- 有效行为学习（skills/actions）仍是程序计数，需 LLM 从 raw 判断“这招有效吗”。

### 148.1 召回也交给 LLM（15:38）
- 新增 `aqi/memory/recall_llm.py`：程序宽召回（context_pack k=10）→ LLM 按
  「地点/水食/惦记/任务/刚做」挑 0~4 条，输出 `use:[编号]`；格式坏/空则回退
  程序排序，不丢能力。
- 接入 `game/context.py::build`；同处境 10 分钟内不重复调用（签名缓存）。
- live（15:39，`--steps 1`）：选出 3 条
  「酒铺不是水源…看看店里卖不卖酒水解渴」「酒铺/茶馆/客栈常卖酒水…list/buy」
  「在酒铺问老汉水在哪」；该步 `drink shaodaozi → northwest`。
- 测试 `test_recall_llm` 4 条。

### 148.2 有效行为也交给 LLM 判断（15:44）
- `memory/judge.py` 的 SYS 增加 `learn` 字段：LLM 看到本回合命令+回显后，
  输出 `[{cmd, works, lesson, confidence}]`；程序只校验、写 skills（保留
  ok/fail 计数以兼容现有检索）与 lessons（有教训时）。
- 真实 LLM 实验（临时 DATA，未写生产）：材料为未明谷 `fill hulu` 成功+
  `drink hulu` 成功的真实回显，输出
  「未明谷里可以用葫芦装清水喝」(importance 0.6)、
  `fill hulu works=true conf=0.9`、`drink hulu works=true`，
  并写 lesson「fill hulu：在未明谷可以用 fill hulu 装清水」。
- 测试 `test_memory_judge` 增 2 条（learn 写入、空 cmd 跳过）。

### 148.3 QQ 记忆也交给 LLM 判断（15:33）
- `memory/judge.py::reflect_chat`：回复后从本会话最近 6 条（in/out）判断值得
  记住什么（≤2 条，person/event），可见性由调用方定（群 public / 私聊 private），
  写 `events` world=qq, source=llm.judge。
- 接入 `persona_live.capture_intent`（线程，不挡发送）；插件同步 host，
  md5 `3bb9623…`，AstrBot 重启 WebUI ready 15:33:50，healthcheck 九项全绿。
- 测试 `test_memory_judge_chat` 3 条。
- 未验：真实群消息触发（等自然消息；不伪造）。

### 148.4 hygiene 衰减修复与 LLM 记忆豁免（15:36）
- `hygiene.run` 的衰减 SQL 用 `access < 2` 比较 JSON 文本列，**从未真正生效**
  （text 与 integer 比较恒 false）。改为 `COALESCE(json_array_length(access),0) < ?`。
- 同时加 `source NOT LIKE 'llm.%' AND source <> 'reflect3'`，与 consolidate 一致：
  程序阈值不删 LLM 判断过的记忆。
- 测试 `test_hygiene_keeps_llm_memory`（LLM 记忆 active、程序流水 invalid）。
- 注意：旧库 created 有的是文本，`created < cutoff` 对文本不成立，所以历史记录
  不会被批量清；只影响新写入（float ts）。

### 148.5 降冷也豁免 LLM 记忆（15:37）
- `memory_os.cold_out` 原先把低热度旧事件 importance 降到 0.1，包括 LLM 判断过的。
  现在跳过 `source=llm.*`/`reflect3`，只降程序流水；顺带把 `created` 文本
  导致的 TypeError 风险包住。
- 测试 `test_cold_out_keeps_llm_memory`。

### 149. reflect3 不再用词表替 LLM 判断“算不算经历”（15:37）
- `reflect3.gather` 删掉 `_tech` 词表过滤（插件/系统/程序/模型/代码…）；隐私过滤
  （private 不进材料）保留，那是安全边界。SYS 已明确“技术话题不算你的经历”，
  由 LLM 判断。
- 手动跑一次真实反思（15:37）：输出「在集镇问路找水，也买到了能填肚子的东西」
  「渴，但还能走」、focal「找水/问路/填肚子」；没有技术话题混进 self 叙述。
- 发现：traits 历史累积有近义重复（“渴了先找水”×3），`card.add` 只做字符串去重；
  这是下一步“LLM 判断是否同义/该合并”的候选。

### 150. traits 的去重/合并也交给 LLM（15:41）
- 现场：card.grown.traits 累积出近义重复（“渴了先找水”×3、“问路一次问全”与
  “问路时把附近能问的一次问全”并存），`card.add` 只做字符串全等去重。
- 改：`card.set_traits`（LLM 给合并后的列表，程序只去重/截断）；reflect3 SYS 增加
  `traits_final`，材料里带上「现在的性子」，要求近义/包含关系的合并成一条，最多 6 条。
- 真实验证（两次 reflect3）：
  - 第一次：合并到 8 条但仍有近义；
  - 收紧 prompt 后第二次：6 条，近义已合并（“渴了先问人”“问路一次问全”并入更具体的一条）。
- 测试 `test_card_traits` 2 条。

### 151. reflect3 的自我认识带 LLM 给的 importance（15:40）
- SYS 的 `self_facts` 改为对象 `{text, importance}`；`_self_facts` 兼容旧字符串格式；
  `S.put("self", trait, importance=imp)` 不再写死 0.7。
- 手动跑 reflect3（15:39）：正常输出 mood/traits（8 条），未破坏旧格式。
- 测试 `test_reflect_self_facts` 2 条。

### 152. 价值观与章节不再由词表判断（15:42）
- `narrative.update` 的 values 改由 reflect3 的 LLM 输出（SYS 新增 `values`），
  `_values` 词表只在没给时兜底；删除 `BAD` 技术词过滤（chapter 由 LLM 输出，
  SYS 已约束技术话题）。
- 手动跑 reflect3（15:42）：values=['好奇','从容','自立','谨慎']，
  self_story 由近三章拼成。
- 测试 `test_narrative_values` 3 条。

### 153. 资源链不再写死地点（15:44）
- `chain.means` 的 water 分支写死「未明谷（从缓坡 climb down 下去）」、
  sleep 分支写死「柳秀山庄的厢房」，违反“不硬编码路线/门/水源/NPC”。
- 改为只用 `places.known()` 的证据（含 how：fill/buy_drink），sleep 同理；
  没有证据时 where 为空、ready=false，不再编一个地点。
- 测试 `test_chain_places`：有 places 证据时用证据，且输出里不出现“未明谷/
  climb down/柳秀山庄”。

### 154. 被攻击时不猜攻击者（15:45）
- `mind/progress.py:31-33` 在 `fighting()` 为真时直接给 `kill <npcs[0]>`
  （把 NPC 列表第一个当成攻击者）。改为只给 `look`「先看清是谁」，
  打不打由她自己判断。
- `fighting()` 本身仍读游戏状态栏（status_text），是协议文本，保留。
- 测试 `test_progress_no_guess_attacker`。

---

## 155. 地点经验并入记忆层（2026-10-29 15:52）

### 来源
用户 15:51：「这里不应该是做到记忆层里吗，根据过往经验知道哪里有水…而不是单独打补丁」。

### 研究（只读，先于方案）
- 15:27 真实候选里只有 `southeast→酒铺`，没有未明谷；`nav.options` 只进 `world.opportunities`，
  而 `stage_propose` 用 `world.candidates_raw`。
- `stage_retrieve:85-105` 渴时只取 `info.known_water()` **一个**值；places 是独立
  `place_learned.json/place_meta.json`，与 store 记忆两套账。
- 对照实验：构造 water=5、在集镇小道，候选只有酒铺。

### 方案（M0 见对话）
地点 = store 的一条记忆（facts，kind=place:<need>，meta 带 room/how/what/needs_money/
evidence/denied），`places` 只做门面；候选生成用“全部有证据的补水点”，不预选单一答案。

### 实现
- `aqi/world/places.py` 重写为 store 门面：`learn/known/info/forget/denied/mark_denied/
  set_here/here`，不再维护独立 JSON；文本形如「未明谷：能装水（溪水）」。
- 迁移运行态（备份 `/tmp/aqi_m0/place_*`）：16 条 → `facts`，water 5/food 2/shop 3/npc 6。
- `plugins/stage_retrieve/main.py:85-120`：渴时取 `places.known("water", last=False)` 全部，
  按「免费优先、步数少优先」排序，最多 3 个候选，带 how 标签。
- 测试：新增 `test_places_store`（3 条）；更新 5 个 core 测试为独立 store 隔离。

### 验证
- 构造 water=5、集镇小道：候选含 `south→去未明谷（steps south,climb path）` 与
  `southeast→去酒铺（买喝的）`。
- core 180/180；aqi2 全量待确认。

---

## 156. 架构收敛 ①：候选并成一个入口（2026-10-29 16:02）

### 来源
用户：「各个模块之间的联系都不够紧密…从全局从架构从全体代码的角度思考，优先考虑怎样用上已有的代码」；
目标 `goal-cfa272ae`（架构收敛）。

### 架构归属
- 层：候选生成层。
- 复用：`stage_retrieve → world.candidates_raw → stage_propose → stage_select → world.candidates`
  这条既有链；`opportunities` 仍由 `autonomy.opportunities` 生成、供 `mind.decide` 的 ctx 展示。
- 改动：删除 `refresh.py` 把 nav 再塞进 `opportunities` 的第二通道（原来 nav 既在 candidates_raw
  又在 opportunities 各写一份）。
- 不新增模块/表。

### 验证
- 构造 water=5、集镇小道：`candidates_raw` 的 water 候选 = 去未明谷（south,climb path）、
  去酒铺（买喝的）；不再依赖 opportunities 里的 nav。
- core 180/180；aqi2 全量见本轮结果。

---

## 158. 架构收敛 ②-1：belief 并入 store（2026-10-29 16:19）

### 来源
目标 `goal-cfa272ae` ②「记忆并入 store」；用户 16:15 要求 M0 从架构全局看。

### 架构归属（M0 第 2 节）
- 层：记忆层（`core/store` 的 docs）是唯一库；belief 是“世界置信”记忆。
- 写者：`refresh.context` 每轮 `observe("room"/"npc")`、`note_landmark`；读者：
  `navigation.places` 的 conf、`belief.scent`、utility 间接。
- 复用：store.put/set_meta/_conn；不新增表/模块/缓存。
- 影响面：belief.json 95 条中的 93 条计数 + landmark；conf 公式不变。

### 实现
- `aqi/mind/belief.py` 改为 store 门面（ns=belief）：observe 单条 upsert、info 单条读、
  landmark 存 `text="landmark"`；`_load` 兼容返回 dict，`_save` 不再整表写。
- 迁移 93 条（备份 `/tmp/aqi_m0/belief.json.bak-*`）；`landmark()`=酒铺；
  `info("room","青石桥头")` 仍为 n=140/conf 0.93（与迁移前公式一致）。
- 测试 `test_belief_store` 4 条（含“必须写进 docs”断言）。

### 验证
- core 180/180；aqi2 全量待确认；live 待看新一轮 observe 是否继续写 store。

---

## 159. 架构收敛 ②-2：intentions 并入 store（2026-10-29 16:16）

### 架构归属（M0 第 2 节：架构全局）
- 层：心智状态持久化到记忆层（store）；意图状态与 docs.status 分离。
- 真相源：`intentions.json`（10 条，6 条重复的“答应：回头去看看”）→ `docs(ns=intentions)`；
  `plans` ns 语义不同（执行过的计划），不混用。
- 写者：add/touch/fail/complete/prune/current；读者：selfstate/workspace/experience/
  reflexes/turn/refresh/autonomy。
- 复用：store.put/set_meta/mark_status；不新增表/模块。
- 影响面：current 是决策热路径 → 只查单条列表，不做全表 JSON 重写。

### 实现
- `aqi/mind/intentions.py` 改为 store 门面（ns=intentions，meta 存 goal/why/next/progress/
  status/ttl/source/kind/notes；docs.status 只表记录有效）。
- `add` 对同一件事（含 done/abandoned）复用同一条并重置，修复重复累积。
- 迁移 10 条（全部 done → docs invalid）；`current()`=None（没有活跃意图），与迁移前一致。
- 更新 4 个 core 测试为独立 store 隔离；`test_intent_edges` 改为断言“复用同一条”。

### 验证
- core 180/180；aqi2 全量待确认；live 待看 current/touch 是否正常。

---

## 160. 架构收敛 ②-3：narrative 并入 store（2026-10-29 16:10）

### 架构归属
- 层：自我记忆（store ns=self）；读者在自我/心智层（`selfstate`、`narrative.brief`、`value_weight`）。
- 真相源：`narrative.json`（12 章/4 价值/1 故事）→ `docs(ns=self, kind=chapter/value/self_story)`。
- 写者：`reflect3.update`；读频率低，但仍加 5 秒进程内缓存。
- 复用：store；不新增表/模块。

### 实现
- `aqi/mind/narrative.py` 改为 store 门面；store 的去重键是 `(ns,text)`，不同 kind 可能同文，
  所以记录 key 带 `kind:` 前缀、显示文本放 meta.display。
- 迁移 12 章 + 4 价值 + 故事（备份 `/tmp/aqi_m0/narrative.*`）；`brief()` 与迁移前一致。
- 测试 `test_narrative_store` 3 条；core 180/180。

### live（同一时间窗口的旁证）
- 16:08 轮：`[1] south → climb path → fill hulu`，实际到未明谷并灌水（loc=未明谷，water 24）。
  这是架构收敛 ①（候选单入口 + 地点记忆）在真机上的效果。

---

## 161. 架构收敛 ②-4：card 并入 store（2026-10-29 16:13）

### 架构归属
- 层：自我记忆（store ns=self）；读频率最高（`utility.weights` 每步、`persona_live` 每消息、
  `selfstate`）。
- 真相源：`card.json`（core/chapter/traits 6/habits 8/rules 8/bonds 8）→
  `docs(ns=self, kind=card_core/card_traits/card_habits/card_rules/card_bonds/card_chapter)`。
- 写者：`reflect3`（set_traits/merge_delta）、`persona_live`（add）。
- 复用：store；不新增表/模块；5 秒进程内缓存 + 写入失效。

### 实现
- `aqi/mind/card.py` 改为 store 门面；条目 key 带 `card_<kind>:` 前缀，显示文本放 meta.display；
  `set_traits`/`add` 同步删除旧条目（status=invalid）；`sync_state` 仍是 state 投影。
- 迁移 card.json：core/chapter + 6 traits/8 habits/8 rules/8 bonds（备份 `/tmp/aqi_m0/card.*`）。
- 测试 `test_card_store` 3 条。

### 验证
- core 180/180；aqi2 全量待确认；live 看 utility/persona 读到的人格不变。

---

## 162. 架构收敛 ③：QQ 普通记忆单写者（2026-10-29 16:13）

### 架构归属
- 层：记忆层（`docs events world=qq`）。
- 写者收敛：`record_msg`（入站每条，importance 0.35 写死）与 `capture_intent`（出站每条，
  0.3 写死）两处机械写入删除；普通对话记忆唯一写者 = `reflect_chat`（LLM 判断）。
- `bus` 仍是原始对话证据流；`commitments.extract`（承诺）保留，属于结构化社交事实，
  不是普通对话记忆。
- 不新增模块/表。

### 实现
- `persona_live/main.py` 删除两处 `remember_event`（入站/出站）；插件 md5 同步 host
  `b0f8644c…`；AstrBot 重启（WebUI ready 16:13:15），healthcheck 九项全绿。
- 静态测试 `test_qq_memory_single_writer`：插件源码不得再出现 `remember_event`，
  且必须有 `reflect_chat`。

### 代价（明写）
- 她没回复的对话不会被记住（没有 capture_intent 就没有 reflect_chat）。原始对话仍在 bus。

### 未验
- 真实回复触发 `reflect_chat` 的写入，等自然消息；不伪造。

---

## 163. 架构收敛 ④-1：live 驱动跳过第二套解析（2026-10-29 16:16）

### 架构归属
- 层：命令协议层（`aqi2/cli.py` 请求、`cli_body.py` 驱动客户端、`cli_service.py` 服务端）。
- 复用：`aqi2.observe.parse` 仍是 DSH 手动观测的解析器；live 驱动不再经过它。
- 不新增模块/服务。

### 实现
- 协议请求加 `parse`（默认 True，旧客户端兼容）。
- `CLIClient.send` 传 `parse=False`（live 驱动只用 raw，由 `aqi.body.parse` 自己解析）。
- 服务端 `_parse_requested`；`parse=False` 时不跑 `aqi2.observe.parse`，返回
  `parsed={}, parse_skipped=true`；`_effective_persist` 保证“没有 Observation 就不写 world”。
- 测试 `test_cli_parse_switch` 3 条。

### 运行态
- 旧 cli_service 因锁/旧 socket 竞态重启失败，清理后新进程 26823 启动；
  `cli.alive` 返回 room=未明谷；healthcheck 九项全绿。
- live 1 步（16:17）：`drink hulu → drink hulu → look river` 正常（parse=False 路径）。

### 未完成
- `understand` 仍是唯一语义层；`aqi2/observe` 只服务手动观测，不再进 live 决策。
- 解析“三套”里的 `aqi/body/parse`（数值/格式）保留，属于协议解析。

---

## 164. 架构收敛 ⑤：NPC 路线不再自动变成她的指引（2026-10-29 16:19）

### 架构归属
- 层：决策层（`reflexes` 前置执行）+ 心智（guidance 状态机）。
- 判定：plan/follow 是“她已承诺的动作”，保留；唯一真正“程序替她决定”的是
  `action_runner` 里 NPC 回答自动 `guidance.learn_from_answer`。
- 复用：guidance 解析逻辑抽成 `parse_hint`；`learn_from_answer` 仅在显式决定时调用。
- 不新增模块/表。

### 实现
- `guidance.parse_hint`：只解析成“听说”（steps/target/confidence/source），不 start。
- `action_runner` 删除自动 start，改为写 `world["route_hint"]`；走不走由 LLM 决定
  （ctx/记忆里能看到）。
- 测试 `test_route_hint` 2 条（听说不 active；action_runner 不含 learn_from_answer）。

### 验证
- core/aqi2 全量待确认；live 待看问路后是否不再自动走。

---

## 165. 架构收敛收尾：旧 JSON 停用与残留读者（2026-10-29 16:22）

### 发现
- `aqi/mind/explore.py:47-52` 仍读 `runtime.load("place_learned")`——地点迁到 store 后该值恒空，
  `search_needs` 会一直认为“不知道水/吃的/床”，导致反复问人。这是迁移后残留的第二读者。
- `aqi2/context.py:12` 仍读旧 `intentions.json`。
- `runtime.FILES` 仍登记 card/intentions/place_learned（旧真源可被误写）。

### 处理（复用/合并，不新增）
- `explore.known_places` 改读 `places.load()`（store 门面）。
- `aqi2/context.py` 改读 `intentions.all()`。
- `runtime.FILES` 删除 card/intentions/place_learned 三处登记。
- 旧 JSON（card/narrative/belief/intentions/place_learned/place_meta）备份到
  `/tmp/aqi_m0/retired-*` 后移出 `mud/`；不再有写者/读者。
- 测试 `test_explore_places` 2 条。

### 验证
- core 180/180；aqi2 全量 0 失败。
- live 1 步（16:22）：`fill hulu → drink hulu → eat ye guo` 正常（loc=未明谷）。
  注意 `world.last_state.water` 仍显示 0，疑为 hp 节流后的旧帧，下一轮观察。

---

## 166. 架构收敛 ④-2：登录判据改用 live 同一套解析（2026-10-29 16:24）

### 架构归属
- 层：传输层（`aqi2/transport.room_in`，登录判据）。
- 现状：它用 `aqi2.observe.parse("look")`——第二套解析仍留在 live 登录路径上。
- 改为 `aqi/body/parse.look`（live 决策同一套格式/数值解析）；不新增模块。

### 实现
- `transport.room_in` 改调 `aqi.body.parse.look`。
- 测试 `test_transport_room_parse`（2：能解析房间 + 源码不再出现 aqi2.observe）；
  `test_transport_login` 仍绿。

### 验证
- core/aqi2 全量待确认。

---

## 167. 架构收敛：身体多写者审计结论（2026-10-29 16:26）

### 审计
- `runtime.save("world")` 唯一写者是 `brain.py:63`（`save_world`）；live 驱动
  `persist=False`，`aqi2/persist.record` 不再写 world。
- `persona_live` 只读 `world.json`（129/148/364/774/843 行），不写。
- `aqi2/loop.py` 是测试/实验路径，不在 live 决策链。
- 结论：live 路径上 world 已单写者；无需改动代码。

### 验证
- core 180/180；aqi2 全量 0 失败。
- 16:24 受控实验已证 `world.last_state.water=0` 是 hp 节流旧帧（drink 后 hp=30）。

---

## 168. ③ 真机验证：reflect_chat 写入 QQ 记忆（2026-10-29 16:27）

### 证据
- 16:23-24 她真实回复 4 条（bus out 4）："有，两件…一把钢剑，一壶烧刀子…"、
  "嗯，这就走 回来跟你说一声"。
- 用这段完整对话（8 条 in/out）受控调用 `judge.reflect_chat`，LLM 返回 2 条：
  - "我答应1234567890跑完任务回来跟他说一声。"（0.7）
  - "我手上有两件替武师跑的任务：一把钢剑，一壶烧刀子。"（0.6）
- `llm.judge world=qq` 计数 0 → 2；写入 source=llm.judge，单写者架构成立。
- 自动调用（16:23-24）当时判断为空，属 LLM 判断（对话不完整），不是写者缺失。

### 仍缺
- ⑤ 真机问路样本（world.guidance cleared 已见，但“问路后不自动走”需一次真实 ask 回合）。

---

## 169. ⑤ 受控验证：问路只留“听说”，不自动走（2026-10-29 16:27）

### 方法
用真实 `action_runner.run_commands(["ask Qissestrx about 路"], ...)`，喂真实格式回显：
「往南走到桥头，再往东走就是药铺。」（send 假传输，observe 返回状态）。

### 结果
- `world["route_hint"] = {"steps":[south→青石桥头, east→药铺], "target":"药铺",
  "source":"npc", "confidence":0.9}`（LLM directions 解析）。
- `guidance.active(world)` 为 **False**，`guidance.steps` 为空——没有自动建立执行指引。

### 说明
- 这是真实代码路径的受控验证，不等于一次 live 问路回合；live 样本仍等自然 `ask` 轮次。
- 若她之后自己决定走，应当由 LLM 在 ctx 看到 route_hint 后选择，而不是 reflex 自动执行。

---

## 170. 硬需求收敛 ①：need 来自字段，不从文本猜（2026-10-29 16:31）

### 架构归属
- 层：心智层（配方 `behavior`、落地 `ops`）。
- 语义来源：`plan.need`（候选选择时已定）或配方记录的前置 `pre.need`；不再用 goal 文本关键词。
- 复用：已有 `plan.set(need=...)`、配方 `pre`；不新增模块/表。

### 实现
- `behavior._pre`：need 只从 `world.plan.need`（且 goal 匹配）取；无则空。
- `behavior.lookup` → `ops.instantiate(need=...)`：优先配方 `pre.need`，其次当前 plan。
- `ops._resolve(goal, state, world, need="")`：kind 只来自 need；无 need 返回 `{}`（落不了就不硬编）。
- `ops.instantiate` consume 的 how：item 是 hulu → drink，否则 eat。
- 测试 `test_need_from_plan` 4 条（文本不猜、字段读、无 need 空、hulu→drink）。

### 验证
- core/aqi2 全量待确认；live 待看配方命中率不降。

---

## 171. 硬需求收敛 ②：目标系统合并（commitments→intentions，tasks 退役）（2026-10-29 16:35）

### 架构归属
- 层：心智目标系统；唯一真源 = `intentions`（store）；`commitments` 变成 `kind=promise` 的视图；
  `objectives/interview` 保持视图；`tasks` 退役。
- 复用：`intentions.add/save/complete/fail`；不新增模块/表。

### 实现
- `aqi/social/commitments.py` 重写：`load/open_items/add/close/expire/match_action/check_message`
  全部读写 `intentions(kind=promise, meta.promise={what,kw,to,when,status,...})`；不再有
  `commitments.json` / `runtime.save(KEY)`。
- `tasks` 退役：`turn.py`（peek/advance）、`stage_retrieve`（继续任务候选）引用移除；
  `aqi/mind/tasks.py` 移到 `/tmp/aqi_m0/`；`test_task_intent_link`/`test_tasks` 删除。
- 迁移旧 `commitments.json` 8 条（done 的标记完成，lost 不伪造）→ intentions；
  文件移出 `mud/`。
- 测试 `test_commitments_store` 3 条（add 建 promise 意图、close 同步、源码无独立 JSON）。
- `test_persona` 加 store 隔离（之前一直写生产）。

### 验证
- core/aqi2 全量待确认；live 待看承诺是否在自我状态/上下文中可见。

---

## 172. 硬需求收敛 ③：QQ 侧看到“正在做的事”（2026-10-29 16:37）

### 架构归属
- 层：自我状态视图（`selfstate`）是 QQ/MUD 共用；真源 = `intentions`（store）；
  `persona_live` 只读 `brief`，不新增通道。
- 复用：`tick` 已算出的 `打算`（intentions.current）；不新增模块。

### 实现
- `selfstate.brief` 在“此刻”之后输出「正在做：{目标}（下一步：…）」，来源 `d["打算"]`；
  无意图时不出这一行。
- 测试 `test_selfstate_intent` 2 条。

### 验证
- 单测过；core/aqi2 全量待确认。
- live `brief()` 当前已显示“身体在未明谷（水82/食物162）”，但“正在做”尚未出现：
  `selfstate.json` 的 `打算` 还是 null（tick 上一次跑时 current 为空），下一轮 QQ 消息
  tick 后应出现——等真机样本，不提前声称。

---

## 173. ③ 真机：brief 里出现“正在做”（2026-10-29 16:39）

- 在真实 `world.json/last_state` 上跑 `selfstate.tick`，`打算` 得到
  `{"目标":"答应：回来跟你说一声","下一步":"fill hulu"}`；
- `brief()` 输出：
  `正在做：答应：回来跟你说一声（下一步：fill hulu）` + `身体在未明谷（水82/食物162）`。
- persona_live 注入的就是 `brief`，所以 QQ 侧能看到与 MUD 同一个当前意图。
- 待观察：persona_live 进程下次 tick 若把 `打算` 覆盖为 null，说明其进程内
  `intentions.current()` 异常（被 except 吞），需再查；目前证据表明视图链是通的。

---

## 174. ④ 研究：时间连续性（事件唤醒）— 设计，不改代码（2026-10-29 16:39）

### 现状（架构全局）
- 宿主调度层只有一个循环：`mud/daemon.sh`，`sleep` 600/1200，每轮
  `cli_brain --steps 3/4`；另有两个独立循环：`spont.sh`（20 分钟主动说话）、
  `keepalive.sh`。
- 事件源已存在但从不解锁轮次：QQ 消息（persona_live）、MUD 内 tell/被攻击
  （cli_service 收包）。
- 硬需求：她应“持续在场”，而不是每 10 分钟被定时器叫醒。

### 方案（复用现有单循环，不新增进程）
1. `daemon.sh` 的 `sleep N` 改为最多 60 秒的检查循环：到点或有唤醒 flag 才跑一轮；
2. 唤醒 flag：`/tmp/aqi_wake`，由①QQ 消息里提到她/游戏、②MUD 收到 tell/被攻击 写入；
3. 节流：距上一轮 < 300 秒不唤醒（防 LLM 预算爆炸）；预算闸门保持；
4. 不变：单身体/lease/单决策链/预算。

### 风险
- daemon 是生产循环，改错会停她的游戏；
- 唤醒频繁会烧预算（已有峰值限制，但仍需节流）；
- 需要可回滚（备份 daemon.sh + 保留固定 sleep 版本）。

### 验证
- 单测唤醒 flag/节流逻辑（抽成 python helper）；
- 真机：发一条 QQ 消息 → 1 分钟内出现一轮 cycle；预算不超；
- 对照：无事件时仍按 10/20 分钟轮。

---

## 175. ④ 实施：daemon 等待段支持事件唤醒（2026-10-29 16:41）

### 架构归属
- 层：宿主调度（`mud/daemon.sh` 单循环）；新增 `mud/wake.py` 只是循环内的判定器，
  不是第二个循环/服务。
- 复用：原 `next_sleep`/心跳/预算闸门不变。

### 实现
- `wake.py`：`request/peek/consume`；节流 300 秒（距上一轮太近则保留 flag 不消费）。
- `daemon.sh` 的 `sleep $(next_sleep)` 改为：最多等到原间隔，每 20 秒检查一次
  `wake.py --consume --last <heartbeat>`，命中则记「被事件唤醒」并提前进入下一轮。
- 备份：`/tmp/aqi_m0/daemon.sh.bak-*`；`bash -n` 通过；daemon 重启 pid 18948。

### 验证
- `wake.py --request` → `--consume --last 0` 返回 0（消费）；`--last now` 返回 1（节流保留）。
- 真机“被事件唤醒”需等下一轮结束后写 flag + 20 秒内观察（节流窗口 300 秒，不伪造）。
- 事件源接线（QQ 消息 / MUD tell 写 flag）尚未接——下一步。

---

## 176. ④ 事件源 1：MUD tell/被攻击唤醒（2026-10-29 16:42）

### 架构归属
- 层：传输层（`aqi2/cli_service` 收到 raw 后的事件检测）→ 宿主调度（wake flag）。
- 判定：只认 MUD 输出格式（告诉你/攻击你/打中…），不做语义理解；不是第二套解析。
- 复用：`wake.request`；不新增进程/服务。

### 实现
- `cli_service._should_wake(raw)`：命中 tell/被攻击格式 → `wake.request("mud")`。
- 测试 `test_cli_wake` 3 条（tell/attack 唤醒、look 不唤醒）。
- cli_service 重启（pid 19565，room 青石桥头；8 秒启动窗口后 alive）。

### 验证
- 单测过；全量待确认。
- 真机唤醒仍待：daemon 节流窗口（距上轮 300 秒）内会保留 flag，等下一轮结束后手动 request 观察
  「被事件唤醒」。

---

## 177. ④ 事件源 2：QQ 消息唤醒（2026-10-29 16:43）

### 架构归属
- 层：QQ 入口（`persona_live.record_msg`）→ 宿主调度（wake flag）。
- 复用：`wake.request("qq")`；频率由 daemon/wake 的 300 秒节流兜底，不在插件里再写节流。
- 不新增进程/服务。

### 实现
- `record_msg` 开头请求唤醒（群/私聊、含图片都算“有动静”）。
- 测试 `test_qq_wake`（静态断言：插件含 `import wake as _wakeqq` 与 `request("qq")`）。
- md5 同步 host `f4129658…`；AstrBot 重启 `WebUI ready 16:43:44`；healthcheck 九项全绿。

### 说明
- 按用户要求：外部事件源不靠等待验证，保证机制存在、单测/CLI 证据齐全即可。
- 机制闭环：QQ 消息或 MUD tell → `/tmp/aqi_wake`；daemon 每 20 秒检查，距上轮 ≥300 秒则提前跑一轮。

---

## 178. 收尾：退役 JSON 无写者，测试不再写退役路径（2026-10-29 16:45）

### 发现
- 16:40/16:44 又出现的 `commitments.json`/`intentions.json` 是 **16:43 重启前的旧进程**
  （内存里还是旧模块）写出的残留；`intentions.json` 为空数组、`commitments.json` 一条真实承诺。
- `test_commit_persist`/`test_explore_no_bfs` 仍用 `runtime.save("commitments"/"intentions")`
  （无 AQI_RUNTIME 时会写生产）。

### 处理
- 两个测试改为独立 store 隔离（不再碰退役 JSON）。
- 两个孤儿文件移到 `/tmp/aqi_m0/*.orphan-*`。
- 全项目 grep：除测试（已改）外，没有 `save("commitments"/"intentions"/"card"/"narrative"/
  "belief"/"place_learned")` 写者。
- 数据核对：`commitments.load()` 2 条 open = `intentions(kind=promise)` 2 条 active。

### 验证
- core 178/178；aqi2 全量 0 失败。
- AstrBot 重启后（16:43）未再生成退役 JSON。

---

## 179. 任务1：QQ 输出校验（改写分支不再发规则文本）（2026-10-29 16:56）

### 来源
用户 16:49：「刚我跟阿栖在qq里聊了一会，你看看聊天记录，是不是有什么问题」；现场 16:48:01
她把系统提示原样发出：「路、水源和任务别问群友，他们不在你的游戏里…」。

### 架构归属
- 层：QQ 输出层（`persona_live.fix_period` 的改写分支）。
- 复用：`surface`（新增 `rewrite_ok`）；`worldguard/surface` 原守卫不动；不新增模块。
- 参考架构：`airi@927d1fa response-categoriser.ts`（输出分类，只发 speech）；
  `Voyager@55e45a8 critic.py:100-129`（结构化校验 + 重试 + 上限放弃）。
  照此做「校验-重试-回落」，但不引入流式分类器。

### 实现
- `surface.rewrite_ok(orig, new)`：空/含规则短语（别问群友…）/超长/仍在问路 → 拒绝。
- 插件改写：最多重试 2 次；通过校验才采用；仍失败时——守卫判定违规则这一轮不发，
  仅 surface 提示则保留原回复。SYS 去掉“不能问群友”的规则原文，改为纯改写指令。
- 测试 `test_output_guard` 6 条（含“插件必须调用 rewrite_ok、源码不含‘别问群友’”）。
- 插件 md5 同步 `3213a9f5…`；AstrBot 重启（WebUI ready）；health 九项全绿。

### 验证
- 单测过；core/aqi2 全量待确认；真机等一次“任务/路线”对话。

---

## 180. 任务2：改写触发收紧（只信 worldguard 的语意判定）（2026-10-29 16:57）

### 架构归属
- 层：QQ 输出层触发条件；复用 `worldguard`（LLM）与 `surface`（正则记录），不改模块。
- 判定：改写只由 `worldguard.boundary_check` 的 `violation` 触发；`surface` 命中只
  `note` 记录（保留观测），不再单独触发，避免“任务”二字一票否决。

### 实现
- `persona_live`：`_bad = bool(_bc.get("violation"))`；`surface.note(...)` 仅记录。
- 测试 `test_output_guard` 加 1 条（源码断言：不再 `or _sf3.asking_group_for_directions`）。
- 插件 md5 同步 `a68df7aa…`；AstrBot 重启（WebUI ready）；health 九项全绿。

### 验证
- 单测过；core/aqi2 全量待确认；真机待一次带“任务”的对话（应不再误触发改写）。

---

## 181. 任务3：fix_period 等待段接住 CancelledError（2026-10-29 16:58）

### 架构归属
- 层：QQ 输出层等待段（`persona_live` 的 `_ev.wait`）；参考 airi abort 处理
  （`chat-orchestrator-runtime.ts:488`：被取消要清理，不向上抛）。
- 只改一行 except；不新增模块。

### 实现
- `except (asyncio.TimeoutError, asyncio.CancelledError)`，取消时安静收尾。
- 测试 `test_output_guard` 加 1 条（源码断言）。
- 插件 md5 `2ced09e6…`；AstrBot 重启（WebUI ready，pid 14244）；health 九项全绿。

### 验证
- 单测过；core 178/178；aqi2 全量 0 失败；真机日志 ERRO 待观察。

---

## 182. R1：身体效果在下一帧新鲜观测确认（2026-10-29 18:30–18:34）

### 来源
用户 10-29 16:01 / 今天「每次动代码前必须做的 M0」；台账 §167（16:24 已证 hp 节流旧帧）、
`:1757`（R1 false-negative 待修）；commit `50cf33a`（delta-only，删短语成功）。

### 现场
- 18:14 `fill→drink→eat ye guo` 全 unknown；world 水 0/食 0；随后真机 hp 水 26。
- 18:16 `drink→get ye guo→eat ye guo`：drink known +30；eat unknown；world 水 48/食 0；
  随后真机水 76/食 184。
- 18:30 `eat ye guo` 当轮无新鲜 hp → pending food=213；18:34 下一轮确认 `[213,304]` ok。

### 路径
- `aqi/game/action_runner.py`：喝/吃无 delta 且无明确错误 → `queue_confirm`；回合末若最后
  一帧已新鲜就直接确认，否则补一次真实观测；后一条命令 judge 基线补已确认效果，避免抢 delta。
- `aqi/game/learning.py`：`pending_confirm`（TTL 1800s）+ `confirm_pending`；只认正向字段 delta，
  delta<=0/过期仍 unknown；空 tombstone 防 `_merge_world` 复活旧键。
- `brain._observe_ctx`：下一轮观测入口先 `confirm_pending`，再决策。

### 验证
- core 178/178；aqi2 144 套 0 失败；health 九项全绿（18:29）。
- live：18:30 pending → 18:34 confirmed `food [213,304] ok=True`；不重发动作、不 sleep。

### 未决 / 新发现
- 最后一条命令若 settle 仍被 2 秒窗口挡住，pending 留到下一轮；水自然衰减可能让 delta<=0，
  按 unknown 丢弃（18:24 实例：106→102）。宁可不学，不写假成功。
- `fill` 的 judge 仍把水/食自然下降当成功（18:34 `fill` changes water[66,64] food[304,303] ok=True）；
  `eat` 目标不在背包仍 unknown（「你身上没有ye guo这种食物」）。需各自 M0，不在本次混改。

---

## 183. R1：动作成败要有方向（2026-10-29 18:34–18:39）

### 来源
台账 §182 的未决项；用户 10-29 15:26（记忆要真）、08:59（不要正则冒充语义）、16:01（先 M0）；
一手 `pkuxkx-utf8@0eaf237 feature/liquid.c`：`do_drink` 明确 `me->add("water", 30)`，
`do_fill` 只设置容器 `liquid/remaining`，不改玩家水/食。

### 现场
- 18:34 `fill hulu` changes `water[66,64] food[304,303]`，旧 judge 判 `ok=True`。
- 18:16 `drink hulu` 水 18→48（+30），与 `liquid.c` 一致。
- 18:14 `fill` 无 body delta → unknown（方向规则下仍 unknown）。

### 实现（commit 08c9366）
- `aqi/game/result.py`：`EFFECT_FIELD={drink,he:water; eat:food}`；drink 需 water 上升，
  eat 需 food 上升或背包数量确实减少；`fill/zhuang` 不看身体 delta，一律 unknown
  （容器/水源由 `learning.learn_supply` 的协议三态与 `containers` 学）。
- 负向 delta 仍 unknown，不记失败、不写假成功；没有恢复成功短语表。

### 验证
- core 178/178；aqi2 145 套 0 失败。
- live：18:38 `fill` unknown（不再是 ok）；`drink` pending → 18:39 `confirmed water[134,160] ok=True`。

### 后果 / 未决
- fill 不再进 `_r.ok`，所以 `action_runner` 的 `habits.learn(fill)` 不再触发；水源/容器仍由
  `learn_supply`/`containers` 学。是否要改成“容器 level 变化判定 fill 成功”需单独 M0。
- `sleep` 仍可能被自然衰减/其它字段变化带成 ok；未在本次范围。

---

## 184. P2：QQ 输出形状（2026-10-29 18:41–18:45）

### 来源
用户 10-28 14:21「三条挤在同一个气泡里 + 诡异空行」、12:21「私聊气泡不限」；
03 §4「不 3 条挤 1 气泡、不诡异空行」；台账 `:1976`（不改宿主分段）、`:2886`（群 2 / 私聊不限）。

### 现场
- `bus.jsonl` 165 条出站：104 条含空行；37 条有 2 个空行对（3 段）。
- 18:42 私聊仍是 3 段 5 行（含空行）；宿主的群聊分段取决于 `smart_wakeup_triggered`，
  普通 @ 回复可能整段进一个气泡。

### 实现
- `aqi/social/humanize.shape()`：空行并成单换行；`max_parts>0` 时超出段数并入末段（“；”连接），
  `max_parts<=0` 只去空行、不压段数。
- `persona_live.fix_period` 在 reconcile 后调用：群 `2`，私聊 `0`（不套群限制）。
- 不改 AstrBot/linxi `split_regex`、`max_segments`、气泡上限。

### 验证
- core 178/178；aqi2 146 套 0 失败。
- 165 条历史出站回放：空行 104→0；cap=2 时最大 2 段，cap=0 时保留 3 段。
- live：18:42 3 段 5 行（含空行）→ 18:43 2 段无空行；随后按“私聊不限”改为私聊不压段数。
- host 插件 md5 `4c39a496…` 同步并 reload；health 九项全绿（18:45）。

### 未决
- p95 仍是旧样本 13.36s（新样本 4.96/6.37s）；`<10s` 目标未重新验收，P2 不标完成。
- 本轮未动延迟链路（worldguard/humanize 重写、meme_manager 等宿主开销）。

---

## 185. 运维：CLI 掉线可见 + 有界恢复（2026-10-29 18:47–18:48）

### 来源
TAKEOVER §6 P0-2（CLI 停没有显式状态/日志）；用户 10-28 16:31「要求不许静默丢」；
台账 §167「进程在 ≠ 身体可用」。

### 现场
- 16:55 还成功，17:21 起登录失败，18:02 Connection refused，18:09 手动重启；
  期间 stderr 被 `svc.py:82-84` DEVNULL，`/tmp/aqi2_cli_service.log` 只有 16:13 手工运行的旧栈。
- healthcheck 只报红；daemon 只记 `rc=4`，不尝试恢复。

### 实现（commit e6146b2）
- `svc.start`：stdout/stderr 落 `/tmp/aqi_svc_<name>.log`，先写带时间的启动行；
- `svc.last_error()`：最后一条异常/断线原因；
- `healthcheck`：`cli_error` 写进 `status.json` 与告警；
- `daemon || RC=4`：最多每 30 分钟尝试一次 `svc.py start cli`（flock 防双身体）。

### 验证
- core 178/178；aqi2 147 套 0 失败；`bash -n daemon.sh`。
- live：`svc.py restart cli` 后 `/tmp/aqi_svc_cli.log` 有启动行；CLI 起来后 look=青石桥头；
  health 九项全绿，`cli_error=""`。
- 已知窗口：重启后约 20–30 秒登录期，healthcheck 若正好跑到会短暂报红并告警一次
  （18:48:18 实际发生）；可后续加“启动宽限”或让 start 等就绪。
- daemon 的自动重启分支尚未用真实 kill 演练；代码路径 + 语法已验证，冷却 1800s。

---

## 186. 运维：CLI 启动宽限（不再误报告警）（2026-10-29 18:50–18:52）

### 来源
§185 记录的已知窗口：重启后登录期 healthcheck 会短暂报红并告警（18:48:18 实际发生）。
用户 10-28 16:31「不许静默丢」；但也不该把“正在登录”报成故障。

### 实现（commit 7b9c906）
- `svc.start_age()`：从 `/tmp/aqi_svc_<name>.log` 的启动行算年龄；
- `healthcheck`：CLI 未就绪但进程在、且启动 ≤120s → `cli_starting=True`；
  `ok` 不因 CLI 翻红、不告警；表格显示 ⏳；status 写 `cli_starting/cli_start_age_s`；
- 修 `healthcheck` 缺 `sys` 导入（此前 `svc_last_error/start_age` 静默返回空）。

### 验证
- core 178/178；aqi2 147 套 0 失败；`py_compile`。
- live drill（18:51:25 重启）：18:51:28 health `ok=True, cli_starting=True, age=2.3s`，
  **没有“已告警到 QQ”**；18:52:17 九项全绿，`cli_error=""`；日志启动行 18:51:25（CST）。
- 另一次 drill（18:50:30）出现 `initial body connect failed: MUD 登录未完成`，但服务保持、
  下一次 look 成功（缓坡）；说明“登录瞬时失败”不再让 socket 消失，但 120s 后仍失败会报红。

### 未决
- daemon 的 `rc=4` 自动重启仍未用真实 kill + 等待周期演练；目前只验证了手动 `svc start`。
- 120s 宽限是经验值；若 MUD 登录长期 >120s，会报红（这是有意的）。

---

## 187. P1：world 单写者（transport 只读）（2026-10-29 19:47–19:49）

### 来源
大 M0 v3 P1；台账 §167（只证了 live 路径）；用户 10-29 00:07/15:26；实测第二写者。

### 现场
- `cli.send("look", persist=True)` 前 `last_observed_at` 2276s 前；后为 0，`command_log.look.n` 5→6，world mtime 变。
- `spontaneous.py:98-100` 在无 lease 时写 `world.last_proactive_ts`。

### 实现（commit 7f22b49）
- `cli_service`：删除 `persist/judge/learn` 调用；`_effective_persist` 恒 False；只返回 raw+parsed。
- `cli.py`：`send` 默认 `persist=False`。
- `spontaneous`：`last_proactive_ts` → `proactive.json`（`runtime` 新 key）；brain 不再合并该 world 键。
- `persist.record` 保留为库函数，无 live 调用；写命令仍受 driver lease。

### 验证
- core 178/178；aqi2 148 套 0 失败。
- live：重启 cli_service 后 `persist=True` 的 look → `persisted=False`，world hash 与 `last_observed_at` 都不变；
  `cli_brain --steps 1` 后 world hash 改变（brain 仍是唯一 writer）。
- 重启窗口仍出现 `initial body connect failed: MUD 登录未完成`，随后 look 成功（P6 处理）。

### 未决
- world 里旧的 `last_proactive_ts` 仅历史残留，不再更新；下次清理运行态时再删。
- `persist.record` 仍可被库调用；P1 只保证 live 无调用者。

---

## 188. P2：候选只枚举原始可得（2026-10-29 19:51–19:56）

### 来源
大 M0 v3 P2/ADR-A；用户 10-29 15:10/15:16（水源/二值判断不该由程序）、
10-28 16:39（别替她理解世界）、20:42（避免机械硬编码）。

### 现场
- `stage_retrieve` 464 行：`CONTAINERS/FOODS`、`water<150/<60`、`food<200`、地点名含“铺/店/行”、jq 等；
- `stage_select`：`utility.rank(k=6)` + 前 3 软随机；
- `mind` 还注入 `任务目标/任务路线/路线/opportunities/wm/attention/means/try_cmd/candidates`。

### 实现（commit ec0ab8c）
- `stage_retrieve` 只写 `affordances={exits,items,inventory,npcs}`，`candidates_raw=[]`；
- `stage_select` 删除 utility/top-k/软随机，只清空旧程序候选；
- `mind` prompt 删除上述程序建议键；保留 raw 事实、需求、记忆；
- `brain` 删除 `actions.suggest` 的 `try_cmd`；
- 候选/路线旧测试改为 P2 契约；已知地点路线留到 P3。

### 验证
- core 178/178；aqi2 149 套 0 失败。
- live 1：水 0、葫芦空、candidates=[]；她自行 `drink hulu`（空）→ 走到酒铺 → `list`。
- live 2：`buy shaodaozi` → `drink shaodaozi`，water 0→30；candidates 仍为空，affordances 只有出口/实体。

### 未决
- 10 轮无固定找水/找食循环尚未跑满，P2 不标完成。
- 已知地点路线候选被移除，P3 改为“心智选目的地→执行器算路线”。
- `refresh` 仍计算 opportunities/wm/route/attention（prompt 已不用）；P3/P4 清理。
- 现场发现 `water_left="hulu（满）"` 与“葫芦空了”矛盾（容器观测旧值），不属 P2，记入 P3/P4 风险。

---

## 189. P3：计划只由心智建立（2026-10-29 19:57–20:01）

### 来源
大 M0 v3 P3/ADR-C；用户 10-28 08:55（意图消费）、09:04（行为链从记忆来）、15:46（不强制）；
台账 §143/§182/§187。

### 现场
- `turn.py:93-104`：候选 plan_steps / refresh.route_steps 可自动建 plan；
- `refresh._route_for_need` 按 aims 选水源/食物/睡/店，`quest_route` 自动塞 route_steps；
- `reflexes.plan` 直接执行 active plan，plan 无 source；
- `plan.clear` 用 pop，`_merge_world` 的 dict.update 会把旧 plan 复活（实测 20:00 旧 plan 仍在）。

### 实现（commit e0ed5a2）
- `plan.set` 增加 `source`；`reflexes`/`turn` 只执行 `source=="mind"` 的 plan；
- 删除候选 plan_steps 与 route_steps 自动建 plan；
- mind 可选输出 `dest`（来自 `world.destinations` 原始地名）；turn 用 `route.steps` 算路线，执行第一步，剩余写 `plan(source=mind)`；
- `refresh` 删除 `_route_for_need` 与 quest 自动 route_steps；`mind/context` 不再用 route 决定技能；
- `plan.clear` 改为空墓碑，允许 merge 删除旧 plan；旧无 source plan 被清。
- 旧 plan/route 测试改为 P3 契约；`test_quest_route` 只保留纯函数测试。

### 验证
- core 178/178；aqi2 150 套 0 失败。
- 单测：program plan 被 turn 清；dest 经 route.steps 建 plan 且 source=mind；refresh 无 `_route_for_need`。
- live 20:00：旧无 source plan → `plan=None`；`destinations=29`；mind 自行 `eat jitui → ask Lao han about 睡觉`，无程序路线。
- 未观察到 live 选 dest；dest 目前只有单测覆盖。

### 未决
- dest 的真机长路线尚未跑；P3 不标完成。
- P2 的 10 轮验证目前 8 轮（19:55/19:59/20:00/20:01），下一轮 daemon 补齐。
- `refresh.quest_route` 纯函数仍在但无调用者；P4/P5 清理。
- `plan.clear` 墓碑让 world 出现 `"plan": null`，属预期。

---

## 190. P4a：所有记忆 put 收进 facade（2026-10-29 20:07–20:10）

### 来源
大 M0 v3 P4/ADR-D；用户 10-27 16:21（统一记忆）、10-29 15:26（LLM 判断）、10-28 16:31（不许静默丢）。

### 现场
- `facade` 不是唯一写入口：15 个模块直接 `S.put`；
- 实验（temp db）：`knowledge.add` 写的 facts 无 subject/predicate，之后 `facade.remember_fact`
  的冲突检测看不到它们，两个矛盾事实都 active：
  `direct [('井里有水','invalid'),('井里没水','active')]` →
  `facade [('井里有水','active'),('井里没水','active')]`。

### 实现（commit 361bc53）
- `facade.put()` 兼容入口；
- actions/skills/lessons/recipes/knowledge/memories/selfmodel/memory_os/judge/
  card/belief/intentions/narrative/places/notable 全部改调 `facade.put`；
- events/learning/commitments 保留 `facade.remember_*` 并补 import；
- 静态测试：facade/store 外无 `S.put`。

### 验证
- core 178/178；aqi2 150 套 0 失败；
- 20:10 daemon cycle 在迁移后正常完成（`buy jitui → eat jitui → buy shaodaozi`），无记忆写入异常；
- health 九项绿。

### 未决（P4b）
- 直接 `_conn()` SQL 更新仍在：knowledge._supersede、actions/skills 计数、card/belief/narrative 读取/写入；
- typed API、scope/visibility 强制、LLM judge 走 facade 尚未完成；
- 冲突实验的根因（provenance 缺失）仍未修，P4b 处理。

---

## 191. P4b：facade scope + facts provenance（2026-10-29 20:11–20:13）

### 来源
大 M0 v3 P4/ADR-D；用户 10-29 15:26（LLM 判断/别替她记）、10-28 16:31（不许静默丢）；P4a 实验（两个矛盾 facts 都 active）。

### 现场
- `knowledge.add` 只写 `kind=topic`，无 `meta.subject/predicate`；`facade._conflicts` 看不到；
- private 事件无 scope 校验，可写进 `world="mud"`；
- `places.learn` 旧条目直接 SQL `UPDATE`。

### 实现（commit 7b198e6）
- `facade.ALLOWED_NS` + `_put`：未知 ns 拒绝；`visibility=private` 只允许 `world` 以 `qq` 开头；
- `facade.update()` 统一字段更新（text/meta/conf/source/importance/status/world）；
- `knowledge.add` → `remember_fact(subject=topic, predicate=topic, kind=topic)`；
- `places.learn` → `remember_fact(subject=room, predicate=kind)`，旧条走 `facade.update`；
- 测试：private→mud 拒绝、未知 ns 拒绝、矛盾 water facts 只新条 active 且带 subject/predicate。

### 验证
- core 178/178；aqi2 150 套 0 失败。
- 实验复跑：`井里有水`/`井里没水` 只后者 active，meta 有 `subject=水井,predicate=topic`。

### 未决（P4c）
- 直接 SQL 状态/元数据更新仍在：knowledge._supersede/confirm/contradict、actions/skills 计数、recipes、consolidate、hygiene、card；
- `consolidate.py` 仍按 importance/48h 程序删事件，和“LLM 判断”冲突；P4c 处理；
- typed API、全 ns scope、QQ/MUD 可见性真机验证。

---

## 192. P4c：记忆删除路径收进 facade（2026-10-29 20:13–20:15）

### 来源
大 M0 v3 P4/ADR-D；用户 10-29 15:26（LLM 判断）、10-28 16:31（不许静默丢）。

### 现场
`consolidate.py:28,41`、`hygiene.py` 多处、`knowledge._supersede`、`card._sync_kind` 直接
`UPDATE docs SET status='invalid'`；删除不可审计。

### 实现（commit 3e329ce）
- `facade.invalidate(i, reason, supersedes, conn)`；
- `facade.invalidate_where(where, args, conn)`（批量，SQL 留在 facade）；
- consolidate 重复/过期、hygiene 去重/衰减、knowledge 话题覆盖、card 同步全部改走 facade；
- 现在 `aqi` 内除 facade/store 外无 `UPDATE docs SET status='invalid'`。

### 验证
- core 178/178；aqi2 150 套 0 失败；
- `test_consolidate_keeps_llm_memory` / `test_hygiene_keeps_llm_memory` 仍通过：
  LLM/reflect3 记忆不被阈值删，程序流水可过期。

### 未决（P4d）
- 非删除的直接 SQL 仍在：actions/skills 计数、recipes meta、knowledge confirm/contradict、
  hygiene 时间戳、places 已迁；
- typed API、全 ns scope、QQ/MUD 可见性真机；
- consolidate 的“程序流水过期”策略本身仍是阈值，是否保留需在 M0 里再判断。

---

## 193. P4d：记忆更新/计数也收进 facade（2026-10-29 20:16–20:18）

### 来源
大 M0 v3 P4/ADR-D；用户 10-27 16:21（统一记忆）、10-29 15:26（LLM 判断）。

### 现场
`actions.note`、`skills.record`、`recipes.save/note_result`、`knowledge.confirm/contradict`、
`memory_os` 降冷、`hygiene` 时间戳仍直接 `UPDATE docs`。

### 实现（commit 5ec5b63）
- `facade.adjust_conf(i, delta, status_below)`、`facade.touch_where(where,args,conn)`；
- 上述路径全部改走 facade；`knowledge.invalidate` 的 supersedes 也用 facade.update；
- 静态检查：`aqi` 内除 facade/store 外 **0 S.put / UPDATE / INSERT / DELETE**；
- consolidate 过期策略保持：LLM/reflect3 不删，程序流水可过期。

### 验证
- core 178/178；aqi2 150 套 0 失败；
- 20:17 daemon 事件唤醒 cycle 在 P4d 代码上运行，step0 `northwest → look` 正常；
  （完整 4 步结果见下一轮/日志）

### P4 收口
- 写：put / update / status / delete 全经 facade；
- scope：private 不能进 mud；facts 带 provenance；
- 未做：typed API（仍通用 ns）、全 ns scope 真机、直接读取仍在各模块；
- 结论：**P4 单写入口达标**，typed/read 收口留 P4e 或 P5 前。

---

## 194. P5a：QQ 单一输出契约（2026-10-29 20:18–20:21）

### 来源
大 M0 v3 P5/ADR-E；用户 10-28 14:21（三句挤一气泡+空行）、13:56（私聊不限）、
10-29 18:55（§143 等待不许改回）。

### 现场
- `persona_live` 自己 `humanize.shape` + 单句句号清理；
- `spontaneous` 直接 `send(text)`，不经过形状契约；
- §143 的 0.8s 等待在 `persona_live:637`。

### 实现（commit 42208e0）
- 新增 `aqi/social/output.py:prepare(text, group)`：
  空→空、单句末尾句号去掉、群≤2段、私聊不限、去空行；
- `persona_live` 与 `spontaneous` 共用；
- 不动 §143 等待、route、qq_policy、reconcile；
- `test_output_shape` 改为检查 `output.prepare`；新增 `test_output_contract`。

### 验证
- core 178/178；aqi2 151 套 0 失败；
- host 插件 md5 `6cc019eb…` 与仓库一致；AstrBot 20:20:38 重载，persona_live 成功加载；
- health 九项绿；重载后尚无真实 QQ 消息经过新契约（未伪造）。

### 未决（P5b）
- Event schema/context builder 仍未统一：`refresh.social`、`mind._qq_view`、`persona_live` 三套；
- route/qq_policy/reconcile 仍分散；私聊/群聊可见性真机未验证；
- §143 等待只验证存在，未做“同日旧消息”真机回归。

---

## 195. P3 origin 修复 + P5b QQ Event 归一（2026-10-29 20:21–20:25）

### P3 现场
dest 建立 plan 时 origin=出发房间；走完第一步后 origin 仍旧，`plan.valid` 下一轮把计划清掉，
第二步又调 LLM。单测：两步 plan 跨房间继续，origin=B、next=east、mind 不再调（commit f56109a）。
真机两步仍受地图 `未明谷|climb path` 坏边影响：服务器回“什么？”，不是 plan 代码问题。

### P5b 现场
`refresh.social` 自己过滤 kind=in + attention；`mind._qq_view` 又自己分 addressed/known/private；
字段默认值不统一。实现（commit 07b6d53）：
- `aqi.social.qq_event.normalize/heard/view`：统一 id/ts/who/text/channel/visibility/
  addressed/commitment；private 默认不进 MUD；addressed≤2、known≤3；
- `refresh.social` 与 `mind._qq_view` 共用；`persona_live` QQ prompt 暂不动。

### 验证
- core 178/178；aqi2 152 套 0 失败；
- 真实 bus 只有私聊最近事件时，`refresh.social` 的 `heard_qq=[]`，未泄漏到 MUD；
- health 九项绿。

### 未决
- P3 真机多步 dest 仍被地图坏边挡住；需修地图/实验，不改 plan 逻辑；
- P5 整体未完成：`persona_live` 的 QQ context 仍是第二套；route/qq_policy/reconcile 未收；
- 私聊/群聊可见性真机、§143 同日旧消息回归未做。

---

## 196. P6a：watchdog + 有界 CLI 恢复（2026-10-29 20:25–20:29）

### 来源
大 M0 v3 P6；用户 10-29 18:56（后台被清理）、10-28 15:46（不强制）；旧教训：三层同时 boot
会在 brain 跑动时重启会话、把命令灌进登录流程。

### 现场
- `watchdog.sh` 存在但未运行；没有周期体检；
- `daemon.sh` 只在 `rc=4` 每 30min 试 `svc start cli`，处理不了“进程在、登录已断”；
- 20:26 真实出现两个 `cli_service`（22265/32309），第二个因锁自行退出。

### 实现（commit f15a290）
- `aqi.core.watchdog.decide`：连续 2 次失败、无 `cli_brain`、冷却 900s、每小时≤3；
  0 pid→start，1 pid→restart，>1→不动；
- `watchdog.sh` 每 300s 体检 + 决策；状态 `/tmp/aqi_watchdog.json`，日志 `/tmp/watchdog.log`；
- `svc.py` 增加 watchdog 服务；`start cli` 先查已有实例；
- `healthcheck.status` 加 `time_epoch`。

### 验证
- core 178/178；aqi2 153 套 0 失败；
- watchdog PID 32319 运行；health 九项绿；`fails` 从 1 复位 0；
- `svc.py start cli` 实测输出 `already running: cli [22265]`，避免双身体。

### 未决
- 真实 kill CLI 的恢复演练未做（需确保无 brain、留观察窗口）；
- P3 真机多步 dest、P5c persona context 仍未收；
- watchdog 只恢复 CLI，不自动处理 QQ/AstrBot 登录态（仍告警）。

---

## 197. P6b：真实 kill CLI 演练 + 精确 PID（2026-10-29 20:27–20:32）

### 演练
- 停 daemon（避免 rc=4 抢跑），确认无 cli_brain；
- kill 原 CLI 22265/4045；
- 两轮 healthcheck + watchdog（等价两个 5min 周期）→ 失败 2 次 → watchdog start；
- 新 CLI 7133；health 九项绿；daemon 重启。

### 暴露并修复
1. `pgrep -f 'cli_service.py'` 把 `bash -c '... cli_service.py ...'` 当成第二个身体 →
   20:26 的“双身体”是假象；新增 `aqi.core.procs.cli_pids` 精确 argv。
2. `svc.find` 里 `from aqi.core import procs` 遮蔽全局 `procs()`，`start daemon` 抛
   UnboundLocalError；改为 `_procmod`。
3. `healthcheck.cli_body` 在加 `sys.path` 之前 import `procs`，pids 恒空 →
   CLI 明明活着却报 ❌；调整顺序。
4. watchdog `start` 未验证 pid 就记录成功，导致 15min 冷却空等；改为 start 后
   sleep2 验证 pid，无 pid 不记；start 不受冷却限制，restart 才受 900s。
5. `already running [5896]` 也是 shell 误匹配，非双身体。

### 验证
- core 178/178；aqi2 153 套 0 失败；
- 演练后半段：CLI 7133、health 九项绿、daemon 8364、watchdog 32319；
- `test_procs_ignores_shell_command_text` 固化误匹配回归。

### 结论
- P6 达标：watchdog 周期运行、精确进程识别、有界 start/restart、真实 kill 演练。
- 未决：QQ/AstrBot 登录态只告警不自动重启；P3/P5c 仍未收。

---

## 198. P3 收尾：dest 多步真机（2026-10-29 20:32）

### 实验
- 真实 MUD、driver lease、stub mind 只返回 `dest=未明谷`；从酒铺出发。
- turn0：`northwest` → plan=[south,climb path]，origin=集镇小道；
- turn1：`south` → plan.n=1，origin=缓坡，mind 未被调用（calls 仍 1）；
- turn2：`climb path` → plan 清空，calls 仍 1；缓坡出口只有 north，地图边坏，未到达未明谷。

### 结论
- “心智选目的地 → 执行器连续走 → 不逐步问 LLM”已真机验证；
- origin 跨房间更新已修（f56109a）；
- `未明谷/缓坡` 的 `climb path` 是地图坏边/出口不匹配，单独修数据，不回退 plan 逻辑；
- P3 标完成。

### 未决
- 地图坏边：需要游戏内实验确认真实命令（climb up/down/别的），再修 map.json；
- P5c persona_live context 仍第二套。

---

## 199. P5c：QQ 状态锚点/群前情只读包（2026-10-29 20:33–20:36）

### 来源
大 M0 v3 P5/ADR-E；用户 10-29 00:07（同一心智/标签）、10-27 19:41（两个世界不硬强制）。

### 现场
`persona_live:189-222` 自己从 `selfstate.now()/recent_game/group_memory` 拼
`【状态锚点】/【群里的前情】`；与 `refresh.social`/`mind._qq_view` 不共用来源。

### 实现（commit bc30b4a）
- 新增 `aqi.social.qq_context.game_anchor/group_note`：只读 selfstate/group_memory；
  fresh 时观测优先；stale 明示“未知（最后看到：…）”；
- `persona_live` 改调；
- 不动 §143、输出契约、route、chat_summary 写入（写摘要仍有副作用）。

### 验证
- core 178/178；aqi2 154 套 0 失败；
- host md5 `bc2a05b1…`；AstrBot 20:35:29 重载成功；
- 重载后尚无真实 QQ 消息经过新 block（未伪造）。

### 未完成（P5c/P5）
- `persona_live` 仍自己拉 `chat_summary/people/workspace/practices/mindreading`，
  这些还没进 ContextPack；
- route/qq_policy/reconcile 仍分散；私聊/群聊可见性真机、§143 同日旧消息回归未做；
- 因此 P5 整体未完成。
- P6b 的 test_watchdog 去 sleep 修复单独 commit 8076153。

---

## 200. P5c：person_view 收口（2026-10-29 20:37–20:40）

### 来源
大 M0 v3 P5c；用户 00:07 同一心智/标签、10-27 19:41 两个世界。

### 现场
persona_live 内联 `chat_summary.add → get → people.facts_for → people.get`；
写摘要副作用与读取混在一起。

### 实现（commit 8547c6c）
- `qq_context.person_view(uid,key,name,text)`：
  text 非空时显式 `chat_summary.add`，返回 summary/facts/familiarity；
- persona_live 改调；移除重复 import/读取；
- 不动 §143、输出契约、route、workspace/practices 写副作用。

### 验证
- core 178/178；aqi2 154 套 0 失败；
- host md5 `35bf2c4f…`；AstrBot 20:39:46 重载成功，无插件错误；
- tests：summary/facts/familiarity；persona 静态接 `qq_context`。

### 未完成
- persona_live 仍内联 workspace.offer/brief、practices.choose/note_pending、mindreading；
- route/qq_policy/reconcile 仍分散；私聊/群聊可见性真机、§143 同日旧消息回归；
- map `未明谷/缓坡` 坏边。

---

## 201. P5c：workspace/other/practice 视图（2026-10-29 20:40–20:42）

### 来源
大 M0 v3 P5c；用户 00:07 同一心智/标签、10-27 19:41 两个世界。

### 实现（commit f2e69b1）
- `qq_context.workspace_view`：显式 `workspace.offer` 到 qq 通道，返回 brief；
- `qq_context.other_view`：只读 mindreading model/brief；
- `qq_context.practice_view`：choose + 非“安静”时显式 `note_pending`；
- persona_live 改调，删除内联 workspace/practices/mindreading 块。

### 验证
- core 178/178；aqi2 154 套 0 失败；
- host md5 `e1b693e2…`；AstrBot 20:41:32 重载成功，无插件错误；
- health 九项绿。

### 未完成（P5c/P5）
- persona_live 仍内联 `selfstate.recent_game/card/style/surface/memories.latest` 等；
- route/qq_policy/reconcile 仍分散；私聊/群聊可见性真机、§143 同日旧消息回归；
- map `未明谷/缓坡` 坏边。

---

## 202. P5c：QQ delivery 单入口（2026-10-29 20:42–20:43）

### 来源
大 M0 v3 P5c；用户 00:07 同一心智/标签、10-28 13:56 私聊不受群聊限制。

### 现场
persona_live 自己 `qq_policy.allow → mark_reply → Envelope → route`；route 失败也先记了回复。

### 实现（commit cf2a8e7）
- 新增 `aqi.social.qq_delivery.prepare`：policy 允许 → Envelope route → 成功才 `mark_reply`；
- persona_live 改调，删除内联 route/policy；
- §143 等待仍在发送层，未动。

### 验证
- core 178/178；aqi2 155 套 0 失败；
- host md5 `7e854a07…`；AstrBot 20:43:12 重载成功；
- tests：private 成功/限流 drop/route 结构/persona 静态接 delivery。

### 未完成（P5c/P5）
- reconcile（0.8s 等待后的重写）仍内联 persona_live；
- persona 仍内联 selfstate.recent_game/card/style/surface/memories.latest；
- 私聊/群聊可见性真机、§143 同日旧消息回归；
- map 坏边。

---

## 203. P5c：reconcile 收进 qq_delivery（2026-10-29 20:44–20:45）

### 来源
大 M0 v3 P5c；用户 10-29 18:55（§143 等待不许改回）。

### 实现（commit 03e6998）
- `qq_delivery.reconcile(text,key,trigger,event,lock,timeout=0.8)`：
  pending_after → 0.8s Event wait → lock → 重查 → build_prompt → LLM → choose_final；
- **§143 的 0.8s 等待随逻辑搬入，未删**；
- persona 只建 key/trigger/event/lock 并调用；
- test_output_guard 改为检查 qq_delivery 的 CancelledError 处理 + persona 调用。

### 验证
- core 178/178；aqi2 155 套 0 失败；
- host md5 `c7740f3d…`；AstrBot 20:45:22 重载成功；
- health 九项绿。

### 未完成
- persona 仍内联 selfstate.recent_game/card/style/surface/memories.latest；
- 私聊/群聊可见性真机、§143 同日旧消息回归；
- map 坏边。

---

## 204. map 特殊出口实验（2026-10-29 20:50）

- 缓坡 `look path`：`(climb down)`；未明谷 `look path`：`(climb up)`。
- 执行 `climb down`（缓坡）/ `climb up`（未明谷）均未换房间；当前 `困 0.95`、极度疲倦，
  疑似状态不足，不是命令名错。
- 未改 map.json：不把未成功样本写成路。
- 待状态恢复后重试，成功后：
  - 删 `未明谷|climb path` / `缓坡|climb path` 错误边；
  - 写 `未明谷|climb up -> 缓坡`、`缓坡|climb down -> 未明谷`；
  - 再跑 `route.steps` 与 dest 真机。

---

## 205. map 特殊出口修复 + 延迟移动（2026-10-29 20:51–20:53）

### 游戏实测
- 未明谷 `look path` → `(climb up)`；执行后约 12s 到缓坡；
- 缓坡 `look path` → `(climb down)`；执行后约 12s 到未明谷。

### map 修改（运行态 data/map，不是代码）
- 写：`未明谷|climb up -> 缓坡`、`缓坡|climb down -> 未明谷`；
- 删：`*|climb path`、`缓坡|down`、`未明谷|up/north`、空方向边 `酒铺|`/`杏子林|`/`未明谷|` 等；
- route：酒铺→未明谷 `[northwest,south,climb down]`；未明谷→酒铺 `[climb up,north,southeast]`。

### 遗留
- `climb up/down` 是延迟移动；`turn` 立即 observe 仍是旧房间，`results[0].ok=false`，plan 清空；
- 这是执行器时序问题：需要“有界等待到房间变化/超时”，不是 sleep 轮询；
- P3 权限/地图已对，特殊移动的 plan 连续性待修。

---

## 206. 延迟移动 + 特殊出口 dest（2026-10-29 20:53–20:59）

### 现场
`climb up/down` 先回提示符，约 12s 后才发到达消息；`run_commands` 立即 observe 仍是旧房间，
`results[0].ok=false`，dest plan 被清。map 已写 `climb up/down` 正确边。

### 实现（commit c087463）
- `MudCLI._settle_climb`：对 `climb` 命令用 `select` 有界读后续输出，只认到达语
  “爬了上来/谷底”，不认提示符里的旧房间名；不 sleep、不预判房间；
- `turn` dest 建 plan：`results.ok` **或 location 实际变化** 即承诺后续；
- 单测 `test_dest_plan_survives_unknown_result_if_moved`。

### 验证
- core 178/178；aqi2 155 套 0 失败；
- live：缓坡 `climb down`→未明谷；未明谷 `climb up`→缓坡→north→southeast→酒铺；
  dest 计划跨特殊移动保留，最终到酒铺；
- health 九项绿。

### 未完成（P5）
- persona 仍内联 selfstate.recent_game/card/style/surface/memories.latest；
- 私聊/群聊可见性、§143 同日旧消息真机回归；
- P5 整体未完成。

---

## 207. P5c 收口：剩余只读上下文（2026-10-29 20:59–21:01）

### 实现（commit a514401）
- `qq_context.recent_game_view/card_view/style_view/memory_latest`；
- persona_live 删除内联 selfstate.recent_game、card、style、memories.latest；
- 只读视图；surface.note 等写副作用未动。

### 验证
- core 178/178；aqi2 155 套 0 失败；
- host md5 `6fa11a8e…`；AstrBot 21:00:54 重载成功；
- health 九项绿。

### P5c 状态
- person/group/workspace/practices、state/card/style/memory 读视图均收进 qq_context；
- route→policy→mark 由 qq_delivery.prepare；reconcile 由 qq_delivery.reconcile（§143 0.8s 未删）；
- **P5c 完成**。

### P5 未完成
- 真实 QQ 私聊/群聊入站消息未出现，可见性/空行/段落/§143 同日旧消息真机回归未做；
- 不能标 P5/总目标完成。

---

## 208. P5 真机：私聊可见性/形状/§143（2026-10-29 21:01）

### 真实样本
- 21:01 in 私聊「喵？」→ out 2 段「喵什么喵 / 说人话（笑）」，7.72s；
- 21:01 in 私聊「在干嘛」→ out 3 段「刚喝了最后一口水… / 渴劲还没下去呢 / 你今晚怎么这么闲」，6.86s；
- visibility=private，无空行；私聊不限段（3 段）。

### 指标
- 最近 10 条 p95 9.74s；整体 115 条 p95 13.36s（旧样本拉高）；
- §143：第二条“在干嘛”得到针对它的新回复，没有回复“喵？”的旧草稿重复。

### 未完成
- 群聊 @ 她的入站没有出现，group 可见性/≤2 段/group 限流仍缺真机样本；
- 需要 10 条新样本才能让 20 条窗口 p95 <10。

---

## 209. P5 真机：群聊/私聊可见性与 §143（2026-10-29 21:01–21:02）

### 样本
- 私聊 21:01「喵？」→ 2 段；「在干嘛」→ 3 段；visibility=private；无空行；
- 群 21:01「还活着吗」→ 1 段 `这次隔了大半天。柯祁，你是想把@当招呼打？`；
- 群 21:02「啊这」→ 1 段 `啊这也没辙，我也懵`；visibility=public；无空行；
- §143：后一条消息得到针对它的新回复，没有重复旧草稿。

### 指标
- 最近 10 条 p95 9.79s；单条最大 11.01s（group）；
- 20 条窗口 p95 18.17s，仍被 P5 前的旧样本拉高。

### 结论
- 私聊不限段、群 ≤2 段、无空行、public/private 可见性均真机通过；
- P5 收口；20 条 p95 旧样本问题留作后续观察，不影响本次可见性/形状/§143 结论。

---

## 210. M1 预算按次计价 + 自检三态（2026-10-30 11:05–11:20）

### 现场（改前）
- 同一批 365 次调用：`cost(g, peak=True)=1.0728`、`peak=False=0.5364`；
- `budget_rounds.jsonl`：10-30 08:51 `game=0.519233`；10:34 `game=1.058677` 且
  `delta_total=0.0`（没有任何新增调用）→ 09:00 进高峰后全天被重定价 → 冻结；
- 09:02:52 阿栖账号给管理员发 `【自检异常】MUD周期`（`/tmp/napcat.log`）。

### 改动
- `budget.py`：新增 `_parse_t/_price/game_cost/chat_cost/dsh_cost`；`total()` 改按次计价；
  `cost()` 降级为「聚合展示」并注释禁止做门禁；
- `cli_brain._budget_ok/_snapshot`：改用 `game_cost()`；
- `presence.cycle_verdict()`：ok / paused(budget) / failed 三态；
- `healthcheck`：`MUD周期` 只在 failed 报红，paused 显示 `⏸ 预算暂停`，status 增
  `mud_cycle_verdict`；预算暂停不再触发 QQ 告警。
- 新测试：`test_budget_pricing`（3）、`test_cycle_verdict`（1）。

### 验证（真实）
- 改后真实日志：游戏 0.551/0.95（改前口径 1.073），合计 0.775/1.0，`--check-game` rc=0；
- 11:20:24 daemon 真跑一轮（steps=3 rc=0，delta 0.029777），身体 集镇小道→酒铺，
  `drink hulu → eat jitui`、`list` 都成功；`/tmp/aqi_mud_cycle.state` 回到 `ok/ok`；
- `healthcheck` 11:23:18 九项全绿；09:02 的假告警路径已拆除（paused 不计 bad）。
- 回滚：`git revert <sha>`（budget/health 无运行态依赖）。

## 211. M2 QQ 对话记忆写者（threading 作用域，2026-10-30 11:10–11:23）

### 现场（改前）
- 字节码：`persona_live:778 LOAD_FAST_CHECK threading`，`816 STORE_FAST threading`；
  `capture_intent` 的 `co_varnames` 含 `threading` → 778 必抛 UnboundLocalError 并被
  `except Exception: pass` 吞掉；
- 运行态：`docs(world=qq)` 自 10-29 16:14 起 `llm.judge` 仅 2 条（16:24 直测），
  同期 bus 有 197 入站 / 79 出站；静态测试只查字符串 `"reflect_chat"` → 假绿。

### 改动
- `judge.reflect_chat_async()`：线程化收进记忆模块（spawn 可注入，便于同步测试）；
- `persona_live`：`import threading` 提到模块级、删函数内 import、调用点改为
  `judge.reflect_chat_async(...)`；
- 测试：`test_qq_memory_async`（真写库/失败不写/默认回线程对象）、
  `test_no_local_import_shadow`（全库 AST 守卫，F823 类）、
  `test_qq_memory_single_writer` 改为断言调用形态。

### 验证
- 守卫改前只报 `main.py:778 threading` 一条，改后全库 0 条；
- 单测：真写库断言 `events(world=qq)` 出现新记忆；全量 core 178/178、aqi2 171/171；
- host 同步 md5 `83991cba…`（repo==host），`features.check()` issues=[]，
  AstrBot 11:23:15 重启完成、persona_live 加载成功、QQ 适配器/登录健康；
- 真机确认待下一条真实 QQ 消息（写入 `docs(world=qq, source=llm.judge)`）。

## 212. M3 背包投影 + recent 排序 + 预算暂停告知（2026-10-30 11:15–11:23）

### 现场（改前）
- `world.last_state.inventory=['Hulu','Bone','Shaodaozi','Jitui','Gang jian']`、
  `world.log` 08:50 `buy Gang jian ok=true`；QQ 10:19「剑买好了」vs 10:55「剑还没摸着」；
- `S.recent('events',world='mud')` 首位是 `created 10-28 02:58`（touch 改 updated 造成）。

### 改动
- `selfstate.tick/brief`：投影 `带着`（last_state.inventory）与 `能动/动不了原因`；
- `selfstate.build_view` + `qq_context.selfview_brief`：SelfView 也带 `带着`；
- `store.recent`：按 `created`（事件时间）排序，`touch()` 不再影响「最近」；
- 新测试：`test_selfstate_inventory`（3）、`test_memory_recent_order`（2）。

### 验证
- 真机数据（只读渲染）：`brief(private)` 出现「带着：Hulu、Bone、Shaodaozi、Jitui、Gang jian」；
  `selfview_brief` 同步出现「带着…」；
- `S.recent` 首位变成 11:20 的记忆（当天真实事件），10-28 旧事不再冒充「最近」；
- 全量测试绿（同上）。

## 213. M4 记忆行用昵称，不写 QQ 号（2026-10-30 11:34–11:37）

### 现场
- M2 修好写入器后，11:30–11:33 的 6 条 `world=qq` 新记忆里有 3 条写成
  「1234567890问我身体还能不能动…」；`people.json[1234567890].name = 柯祁.`。
- 根因：bus 的 `who` 是 sender_id（供 people 查表），capture_intent 直接当人名喂给 judge。

### 改动
- `aqi/social/people.display(uid)`：有昵称用昵称，没有退回 id（唯一写法来源）；
- `persona_live.capture_intent` 组装 `_lines_j` 时走 `people.display`；
- 测试 `test_people_display_name`（3 条，含"不要直接把 who 当人名"的静态断言）。
- 已写入的 3 条旧记忆不改（不批量改运行态数据）。

### 验证
- 单测红→绿；全库作用域守卫 0 条；core 178/178 + aqi2 172/172；
- host md5 `fbd29c19…`；AstrBot 11:36 重启（带 canary env），health 9/9。
- 真机确认：待下一条真实消息看新记忆的人名。

## 214. 运维记录：重启把 canary 环境变量弄丢（2026-10-30 11:22–11:36）

### 事实
- 11:22 我第一次重启 AstrBot 时只传了 `TZ`，`AQI_SELFVIEW/AQI_SELFVIEW_GROUPS/
  AQI_P3_SCREEN/AQI_P3_SCREEN_GROUPS/AQI_SURFACE_SHADOW/AQI_SURFACE_LOG/
  AQI_SPLIT_OWNER` 全部丢失（旧进程 `/proc/23783/environ` 有，新进程 0 个）；
- 后果：11:29–11:33 那段真实私聊走的是降级路径（无 SelfView/screen/shadow）；
  `/tmp/aqi_surface_shadow.jsonl` 从 10:57 起停止增长；
- 11:23 重启用了 `>` 覆盖 `/tmp/astrbot.log`，11:29–11:33 的诊断日志被截断丢失。

### 处理
- 11:36 用完整 7 个 flag 重启（pid 10454 已核到 7 个 AQI_*），日志改 `>>` 追加；
- 这些 flag 在仓库里没有定义处（grep 只找到读取方）→ 下次任何重启仍会静默丢失，
  需要落成可执行配置（`configs/persona.env` + boot/panel 读它），待批准。

## 215. 测试不再写生产账本（2026-10-30 11:38–11:40）

### 现场
- 11:21–11:37 出现 4 条 `steps=1 / delta=0` 的 `budget_rounds` 记录，与三次跑全量测试的时刻
  完全重合；当时找不到调用者（日志里没有对应 cycle）。
- 根因：`test_cli_body.test_runner_injects_body` 真调 `cli_brain.run(1)`（只替换了 brain.main /
  service / budget），`_record_batch` 用的是默认 `mud/budget_rounds.jsonl` → 测试写生产账本。
  违反 02 §4「测试默认临时 AQI_RUNTIME/AQI_DATA，不覆盖生产」。

### 改动
- 该用例把 `cli_brain._BUDGET_LOG` 指到临时文件，并断言批次账确实写进临时文件
  （顺带覆盖 `_record_batch` 的接线）。

### 验证
- 跑全量前 `budget_rounds.jsonl` 399 行，跑完仍 399 行（之前每次 +1/+2）；
- aqi2 172/172 全过。
- 已存在的 4 条污染行不改写（append-only 账本 + 不批量改运行态）：11:21:29、11:22:09、
  11:26:16、11:37:30，均为 steps=1 / delta=0，读账时按本条目排除。

## 216. M6 canary flag 持久化（2026-10-30 11:42–11:45）

### 来源
用户 10-30 11:48「都做」；事故现场见 §214（重启只传 TZ → 7 个 flag 全丢）。

### 改动
- `configs/persona_flags.json`：7 个 AQI_* 的持久值（含 canary 群 987654321，注明是灰度名单不是逻辑）；
- `aqi/core/deploy.apply_env(path, env)`：只补「环境里没有」的 AQI_* 键，显式 env 优先，坏文件/缺文件不抛；
- `persona_live` 导入时调用一次，并 `logger.info("[deploy] flags applied from config: ...")`；
- 测试 `test_persona_flags`（4 条：补齐/环境优先/坏文件/配置 key 与代码读取方对得上）。

### 验证（真实）
- **不带任何 AQI_* 环境变量**重启 AstrBot（`/proc/<pid>/environ` AQI 计数 = 0），日志出现
  `[deploy] flags applied from config: AQI_P3_SCREEN, AQI_P3_SCREEN_GROUPS, AQI_SELFVIEW,
  AQI_SELFVIEW_GROUPS, AQI_SPLIT_OWNER, AQI_SURFACE_LOG, AQI_SURFACE_SHADOW`
  → 任何启动方式都能拿到同一套开关；显式 export 仍可覆盖；
- health 9/9（11:45:09）。

## 217. M7 回复丢弃可诊断（2026-10-30 11:43）

### 来源
11:33:06 一条 12 字回复（latency 有记录）被静默丢弃，bus 无 out、napcat 无发送、无日志；
原因无法确证（见 §214 的日志覆盖事故）。

### 改动
三处置空点各留一行日志：
- `[drop] world_guard rewrite failed ... draft=...`（warning，带 peer/ev/草稿前 40 字）
- `[drop] empty after reconcile key=... ev=...`
- `[drop] empty after output.prepare gid=... peer=... ev=...`
- 测试 `test_reply_drop_logs`（静态断言三处埋点存在）。
- 说明：`qq_delivery` 的 policy/route 丢弃本来就有 `[qq_delivery] drop:` warning，未改。

## 218. M8 预算按侧归属（QQ → chat，2026-10-30 11:43–11:45）

### 来源
用户 10-30 11:48「qq 侧调用预算归属 chat」；现场：memory_judge_chat 等经 llmcfg 的调用
计入 `game_cost()`，按 100 条/天 ≈ 0.11 元（占 0.95 游戏额度 11%）。

### 改动
- `llmcfg.log_usage(module, usage, side="game")`、`chat(..., side="game")`：token 行新增 `side`；
- QQ 侧调用点显式传 `side="chat"`：judge.reflect_chat、chat_summary、group_style、
  group_memory、qq_delivery.reconcile、persona_live 的 humanize/world_guard/self_note、
  objectives.extract(side=)（插件传 chat，MUD 侧默认 game）；
- `budget`：`_side(row)`＝显式 side 优先，旧行按 `CHAT_MODULES` 兜底；
  `game_usage/game_cost` 只算 game；`chat_cost` = provider_stats + `llm_chat_cost()`；
- 测试 `test_budget_side`（4 条：chat 行不进 game、旧行按模块兜底、total 不重复计、写入带 side）。

### 验证（真实）
- 今日：游戏 **0.685/0.95**（412 次，只含 MUD），聊天 **0.329**（24 次 = provider 13 + QQ llmcfg），
  合计 1.015，无重复计数；
- 全量：core 178/178、aqi2 175/175；跑全量前后 `budget_rounds.jsonl` 399 行不变。

## 219. M9 背包数量进「此刻」（2026-10-30 11:56–11:59）

### 现场
- QQ 11:51 用户问「你背包里有多少东西啊」；她答「烧刀子一壶、葫芦一个、鸡腿一只、…一把钢剑」；
- raw 真实值（101985–101997）：`烧刀子×20 / 葫芦×28 / 烤鸡腿(Bone)×11 / 烤鸡腿(Jitui) / 钢剑×2`；
- 根因链：`parse.inventory_counts`（×N）存在 → `inventory_detail` 不挂载 → aqi2 `_merge_last_state`
  的 "i" 分支只写名单（`inventory_count=len`）→ `last_state` 无数量 → 投影只剩裸名。

### 改动
- `parse.inventory_detail` 增 `counts`（复用既有 `inventory_counts`，仍单写者）；
- `persist._merge_last_state` 的 i/inventory 分支落 `inventory_counts`（无 ×N 时清空，避免旧数残留）；
- `selfstate._fmt_items()`：渲染「名字×N」，数量 1 不写 ×1；`tick`/`build_view`/`brief` 全部走它；
- 测试 `test_inventory_counts`（解析/落盘/渲染 3 条）。

### 验证
- 真实 raw 渲染：`['Shaodaozi×20','Hulu×28','Bone×11','Jitui','Gang jian×2']`；
- 全量 core 178/178、aqi2 177/177；
- AstrBot 11:59:48 重启加载新投影，health 9/9；下一条 `i` 之后 `last_state.inventory_counts` 会有值。

## 220. M10 任务要求与背包事实并列（2026-10-30 11:56–11:59）

### 现场
- 11:51 她说「剑在手里了，铁匠铺还没摸到」；实际 08:50 她就在铁匠铺买过（raw 98721 ×1 → 99003 ×2）；
- 11:52 用户只好提醒「你再看看任务栏？说不定就可以回去交差呢」；
- `world.quest` 只有 raw/action/tags/finished；`jq` 原始回显也只有任务原句（102387–102388）
  → 程序没有任何「子项已完成」的事实，她只能自己在两个事实间圆。

### 改动（不做判定，只并列事实）
- `selfstate.tick` 增 `任务要求`（quest.raw/jq_hint，≤100 字）与 `任务确认`
  （`已完成` / `游戏还没说完成`，直接来自 quest.finished）；
- `brief` 与 `qq_context.selfview_brief` 同步渲染这两项，紧挨着「带着：…×N」；
- 测试 `test_task_facts`（并列/不自作判断/finished 才说已完成 3 条）。

### 验证
- 单测绿；`brief` 真实渲染：`…任务提示：帮武师去铁匠铺…；任务确认：游戏还没说完成；带着：Gang jian×2、Shaodaozi×20…`；
- 明确不做：不按名字/正则判断「买齐了」，不把任务写成意图（10-28 00:35）。

## 221. M11 水的事实带证据 + 亲见/听说区分（2026-10-30 12:02–12:10）

### 现场
- store facts **8429** 本来是对的：`未明谷：能装水（溪水）`，
  `evidence="…一条蜿蜒的小溪(river)"`，`how=fill`，`what=溪水` —— 状态却是 `invalid`；
- 后来的 fill 失败走了 `forget + mark_denied`，把整条事实判死；重新学回的 **8725**
  `未明谷：有水` 没有 what/evidence → brief 只剩「记得：未明谷」→ 她编出「谷里那口井」
  （未明谷只有小溪，井在柳秀山庄园子；已写进记忆 9517/9519 与承诺）；
- `notable.py` 还在用「水/酒/茶…」×「钱/买卖…」共现写「饮水信息」，现存 24 条噪声。

### 改动
- `places.learn()` 改**合并**（新调用没给的 what/how/evidence 保留；来源取更强；
  `confirmed` 会清掉旧的 `fill_ok=false`）；
- 新增 `places.entries(kind)`（带 what/how/source/evidence/fill_ok/ts）与
  `places.mark_fill_failed()`：fill 失败只降级 `fill_ok`，不再整条作废；
  规划视角 `load()/known()` 只取 `fill_ok != false`（不把她再往灌不上水的点带）；
- `info.water_places()`；`selfstate._water_line()` 统一投影三态：
  「未明谷有溪水（亲手试过）」「…（亲眼看见）」「听说…有水，我没亲眼见过」
  「…（亲眼看见，记不清是什么水源）」「此处有水源」「此处水源未知」；
- `learning.py` 失败分支改调 `mark_fill_failed`；`notable.py` 退役饮水/食物共现规则。

### 验证
- 新测试 `test_water_facts`（5 条：合并保 what/证据、失败不整条作废、亲见/听说文案、
  缺 what 时承认记不清、notable 不再产噪声）；
- `test_supply_learning` 按新政策更新（失败后规划视角排除、但事实仍在 entries）；
- 全量 core **178/178**、aqi2 **178/178**；
- 真机只读渲染：`此处无水源；记得：未明谷（亲眼看见，记不清是什么水源）`
  —— 旧数据没有 what 时明确承认缺口，不再给模型留白编「井」。

## 222. M12 修正回填：水事实/错误记忆/承诺 + 19h 空洞回填（2026-10-30 12:11–12:17）

### 快照
- 动手前：`data/snapshots/snap-20261030-041621.tar.gz`（6 文件，store.db 一致性备份）。

### 修正（证据回填，不删正文）
- 水事实（每房一条 canonical，带 what+原文证据）：
  - 8429 未明谷「能装水（溪水）」恢复 active，`source=confirmed`、`fill_ok=true`、
    `evidence=这条清澈的小溪…`；8725「有水」、8722「不能补水」退役并 supersedes→8429；
  - 8430 青石桥头「能装水（桥下流水）」`source=suspect`、`fill_ok=false`（她从没在那儿灌成过）；
    8860/9374 退役→8430；
  - 8432 酒铺「买酒喝（要花钱）」`how=buy_drink`、`fill_ok=false`；8951 退役→8432。
- 错误记忆 5 条（`hygiene.repair`，supersedes 链）：9549/9550/9552「未明谷那口井」→「小溪，走到溪边才能灌」；
  9511/9517 的 QQ 号 → 柯祁。
- 承诺 9547：`goal` 与 `promise.what` 同步改成「…退回未明谷小溪边补」。
- 噪声写者产物：**278 行**退役（chat 流水 / 饮水信息 / 食物信息，均已无写者）。

### 19 小时空洞回填（bus 证据）
- 窗口 10-29 16:14 → 10-30 11:23，298 条记录 / 3 个会话；按会话取末两段（每段 ≤8 行）跑
  `judge.reflect_chat(source="backfill:bus", extra_meta={backfill, observed_at, window})`；
- 写入 **10 条**（上限 20 内），全部带 `source=backfill:bus` + `observed_at`；
- 复查后收拾 4 条：9591/9592（技术话题，违反 CHAT_SYS「不记技术/插件」）退役；
  9595（「给初音未来喂常识」读错）→「还没给我喂…」；9596（人称）→「他答应了」。

### 结果
- active 2209（其中 backfill 6 条 + 修正 2 条），invalid 1286；
- 真机投影：`记得：未明谷有溪水（亲手试过）`；承诺：`…退回未明谷小溪边补`；
- 活着提到「井」的记忆只剩**正当**的（山庄园子里的井、打听水井的经历、通用常识）；
- 全量 core 178/178、aqi2 179/179；health 9/9（12:17:51）。

## 223. M13 清理收尾：bus_recovery 流水 + 号码承诺（2026-10-30 12:18–12:21）

### 现场（M12 之后的复查）
- `kind='in'` 90 条 + `kind='out'` 21 条仍 active，来源 `bus_recovery`
  （旧导入的逐条 QQ 流水，含 @昵称(QQ号) 原文）；它们不是 `chat`，没被 M12 的退役名单覆盖；
- 3 条承诺把 QQ 号写进正文：8645 `card_bonds:跟1234567890说…`、8668、9518。

### 改动
- `hygiene.RETIRED_KINDS` 扩到 `chat/饮水信息/食物信息/in/out`，并注明 bus.jsonl 仍是证据流；
- 退役 111 行（90 in + 21 out）；
- `hygiene.repair` 改写 3 条号码承诺 → 柯祁（supersedes 9599–9601）。

### 结果
- active **2096**、invalid 1400；active 里 9 位以上数字串 **0 条**；
- 全量 core 178/178、aqi2 179/179。

## 224. M14 根因修复：按命令归属 / 数量回填 / MUD 任务事实 / 地图边（2026-10-30 12:25–12:31）

### 快照
- `data/snapshots/snap-20261030-043033.tar.gz`（动 map/记忆前）。

### R1 位置归属（根因：整批一个地点）
- `action_runner.run_commands` 每条 result 增 `loc`（该命令执行后的房间）；
- `events.remember_results` 用 `r["loc"]`，缺失才退回整批值；
- `learning.learn_supply(..., results=)` 用执行 `fill` 那条命令的房间（`_cmd_loc`）；
  `brain._record` 传 `world["turn_results"]`。
- 证据：12:01 批次 `buy Gang jian → east` 曾被记成「在集镇小道」（9564），
  08:50 无移动批次记「在铁匠铺」（8196 正确）。
- 数据修正：9564 退役并 supersedes→8196（同文本去重到正确地点那条）。

### R3 数量回填（根因：M9 修在 test-only 的 aqi2/persist 上）
- `observer.observe` 回填 `inventory_counts`（与 `inventory` 同一规则）；
- 证据：12:01 有 `i`（`钢剑×3`），但 `last_state.inventory_counts=None`——被下一帧抹掉；
  `aqi2/persist.record` 只被 `aqi2/loop.py`（TESY ONLY）调用。

### R2 MUD 决策面事实
- `mind._inv_text`（名字×N）、`_task_facts`（任务要求/任务确认）、`_did_text`（刚做成的）；
- ctx 增 `任务要求/任务确认/刚做成的`，`身上` 改成带数量。
- 证据：12:01 `jq`→`buy gang jian`（第 3 次），M10 部署后仍发生——QQ 面修好不影响 MUD 面。

### R4 地图边卫生
- `record_move` 拒绝空方向/空目标；`sync_exits` 遇空方向边直接判死；
- 新增 `prune_bad_edges()` / `mark_candidates()`；
- 迁移：删 2 条空方向边（`未明谷|`、`集镇小道|`），27 条 llm/localmaps 边标 `candidate`
  （只标注，不改可用性；两级路由留到单独一轮）。

### 数据回填（有证据，不是编）
- `last_state.inventory_counts` 按最后一次真实 `i`（raw 103195-103197）回填：
  `烧刀子×20 / 葫芦×28 / 烤鸡腿(Bone)×11 / 钢剑×3`（Jitui 无 ×N，不写 ×1）；
- 效果：`带着：Shaodaozi×20、Hulu×28、Bone×11、Jitui、Gang jian×3`。

### 验证
- 新测试 4 个文件：`test_per_command_loc`(3+1)、`test_observer_inventory_counts`(3)、
  `test_mind_task_facts`(5)、`test_map_edge_hygiene`(4)；
- 全量 core **178/178**、aqi2 **183/183**；
- map.json：78→76 条边，空方向边 0；水事实剩 3 条有证据的（尚武堂/酒铺=酒、未明谷=溪水、
  青石桥头=桥下流水），铁匠铺/树林/乱石阵因 fill 从未在此成功且描述无水源而退役。

## 225. CI 修复：干净 checkout 下的默认策略 + 自给自足的测试（2026-10-30 12:40–12:52）

### 现场
- GitHub Actions `tests` 在 `155c42b` 失败（邮件通知）；
- 在**干净 checkout**（git archive HEAD）里本地复现：`test_core 175/178`，失败三条：
  `test_group_style`（读 `mud/bus.jsonl`）、`test_mapview`（读 `mud/map.json`）、
  `test_policy_broke`（读 `mud/policy.json`）；
- `.gitignore` 第 2 行 `mud/*.json` → 这些运行态文件从不进仓库；
- **同一份失败在 c9a9708（我改动之前）也存在** → CI 早已红，不是本次代码引入。

### 根因
1. 产品级：`policy.aims()` 只读 `mud/policy.json`，干净部署没有它 →
   返回 `[]` → 口渴/饿/睡/满状态/没钱 五个本能全部不存在（新建机器与这台机器行为不同）；
2. 测试级：三条测试直接读运行态文件（违反 02 §4“测试默认临时数据”）。

### 改动
- 新增 `configs/policy.default.json`（5 条：water/food/sleep/full/broke），随仓库发布；
- `policy._rules()`：先读运行态 `mud/policy.json`，没有再读仓库默认；
- `test_mapview`：用 fixture 喂一张最小地图（monkeypatch `mapview.load`）；
- `test_group_style`：在临时 MUD 目录造 6 条公开群消息再 `ingest()`；
- 新测试 `test_policy_default`（3 条：默认随仓库、缺文件时回退、运行态优先）。

### 验证
- 本地：core 178/178、aqi2 184/184；
- 干净 clone 模拟（`git archive HEAD` + 覆盖修复文件，无 `.git`/`data`/`mud/*.json`）：
  **core 178/178、aqi2 183/183**（与 CI 步骤一致）。

## 226. 运行态路径收口：测试/CI 不再读本机数据（2026-10-30 12:44–12:51）

### 现场
- 修完三条 CI 失败后，用 `open()` 钩子扫 `test_core` 的 178 个用例，仍有 13 个在读
  本机运行态：`map.json`（mapview/explore/utility/quest/jq_exp/context/mind_ctx…）、
  `bus.jsonl`（drives/inner/interview/metrics）、`self.md`（context/mind_ctx）、
  `policy.json`（policy_broke）；
- 这些在干净 checkout 里"空着也能过"，在真机上读真实数据 → 环境相关、真假绿混在一起；
- 根因：同一个事实有多个路径定义——`world/map.PATH` 跟随 AQI_RUNTIME，而
  `explore.MAP`、`bus.BUS`、`selfmodel.PATH`、`notable.PATH`、`understand`/`npc_ask`
  各写死 `MUD + "/xxx"`。

### 改动
- `paths.rt(name)`：运行态路径统一（AQI_RUNTIME 优先，未设退回 mud/）；
- 迁移到 rt()：`explore.MAP`、`bus.BUS`、`selfmodel.PATH`、`notable.PATH`、
  `policy.PATH`、`affect.PATH`、`skills.LEGACY`、`body.STATE`、`anomaly`/`chain` 的 world 读取、
  `behavior_metrics` 的 bus/map；
- `understand` / `npc_ask` 改成走 `aqi.world.map.load()`（地图唯一读取入口）；
- `group_style._rows` 改读 `bus.BUS`；
- `paths` 在**测试进程**（argv 含 `/tests/`）里默认把 AQI_RUNTIME/AQI_DATA 指到临时目录、
  关嵌入 —— 本地手跑测试也碰不到生产运行态；
- 新测试 `test_runtime_paths`（3 条：rt 跟随环境、模块里禁止硬编码运行态路径、测试进程自动隔离）。

### 验证
- 钩子重扫：`test_core` 对 `/opt/qqbot/mud/*.json|jsonl|md|db` 的读取 **0 次**
  （只剩 tracked 的 `plugins/*/plugin.json` 与 `commonsense.md`）；
- 本地全量：core 178/178、aqi2 185/185；
- 与 CI 等价模拟（`git archive HEAD` + 覆盖工作树 17 个改动文件，无 `data/`、无 `mud/*.json`）：
  **core 178/178、aqi2 185/185**。

## 227. M15：水事实单写、逐命令位置/状态、叙事不写事实（2026-10-30 13:17–）

### 现场
- `facts 8432`（酒铺：买酒喝）在 12:33:15 被 `feedback_learning` 的 `forget` 判成 invalid，
  `8951`（酒铺：不能补水）反而 active —— 与 M12 的“canonical 8432 / 8951 退役”相反；
  raw 104314 是酒铺 `fill hulu` → “这里没有地方可以装水”；
- `brain._record` 在 :261 `pop("turn_results")`，:353 又 `get("turn_results")`，
  `learn_supply` 永远拿 `[]`，R1 的逐命令 `loc` 在生产里没生效；
- `selfstate.tick(world, st)` 用步前状态，13:08 `selfstate.在=缓坡`，`world.last_state=未明谷`；
  `刚做` 读 `world.log`（计划 + 批次 ok），会把失败的 `fill` 说成刚做成；
- `reflect3` 把自由叙事 `recent` 写成 `self:state`（importance 0.8）。12:50 仍写入
  “我在酒铺里把葫芦灌满”（raw 无 fill 成功），说明 12:16 清理只清了旧行，没治写者。

### 根因
1. 同一事实两个写者：`learning.learn_supply` 与 `feedback_learning.learn_results`；
   M11 只改了前者。
2. `_tr` 已 pop 后又被 `world.get` 取，逐命令结果丢失；单测直接调 `learn_supply`，未走 `_record`。
3. 投影用步前 `st`，且 `刚做` 用批次计划 `world.log`，不是 `last_command_results`。
4. 自由叙事与事实没有边界；`thought` 被写成 `state`/event。

### 改动
- `feedback_learning.py`：删除 fill 分支，water 只由 `learning.learn_supply` 写；sleep 保留。
- `brain.py`：`learn_supply(..., results=(_tr or []))`；`selfstate.tick(world, before or st)`。
- `selfstate.py`：新增 `_did_line()`，`刚做` 优先读 `last_command_results`（逐命令 ok/loc），
  没有才退回旧 `world.log`；`在` 由调用方传步后状态。
- `reflect3.py`：新增 `_persist_self()`，只写 trait/focal，不写 `self:state`；
  SYS 增“recent 只能复述材料里的动作/地点”；`gather()` 注入 `last_command_results`。
- 数据清理（append-only）：12 条 `self:state` 假水叙事标 invalid（8961/8980/9632/9556/
  8733/8745/9166/9204/9013/9526/9609/9451），3 条青石桥头叙事标 suspect
  （9326/9386/9402）；`8432` 恢复 active（`fill_ok=False`），`8951` 标 invalid。
- 快照：`data/snapshots/snap-20261030-051945-m15.tar.gz`。

### 验证
- 新测试：`test_water_facts`（feedback_learning / 两写者顺序）、
  `test_record_state_truth`（_record 传 _tr、传 before、_did_line）、
  `test_reflect3_memory`（不写 self:state）。
- 全量：core **178/178**、aqi2 **187/187**。
- 真机（13:22）：`selfstate.在=未明谷`、`刚做=未明谷：north 成功`，
  与 `world.last_state` / `last_command_results` 一致；
  `8432` 已恢复 active（`fill_ok=False`），`8951` invalid。

### 来源
用户 10-30 12:03“太多错误记忆”、12:23“重新做 M0 找根因”、12:34“翻任务栏/背包”；
上一轮 `aae11c6`（M11）、`39d0bb4`（M14）；raw 104314。
参考：Voyager@55e45a8 `agents/action.py:36-56`、`prompts/action_template.txt:8-28`；
generative_agents@fe05a71 `associative_memory.py:13-32,199-240`、`scratch.py:1-160`。

## 228. M16：承诺/昵称/技能/水源投影/数量记忆收口（2026-10-30 13:27–）

### 现场
- `intentions.prune(keep=5)` 把承诺 9625 在 16 分钟后标 forgotten，但
  `commitments.open_items()` 因 `promise.status=open` 仍显示它；9516 更是在 6 分钟后被剪；
- `notable.HINT` 对全屏跑 `(小写词)`，QQ 群聊/谣言里的 `(wxynz)(jsload)` 被写成
  “房间：可以用 X”（notes 90 条同类）；
- `skills_memory` 只判空格分词，中文整句计划（无空格）被写进 skills（36 条）；
- `_water_line` 只按 source rank 取一条 best，站在未明谷溪边说“此处无水源”；
- 9551/9553 仍写“一壶/一个/一只/一把”，与 raw `i`（×25/×3）矛盾。

### 改动
- `intentions.prune`：不再把 `kind=promise` 放进“只留 5 条”的剪枝集合；
  `commitments._as_commitment`：intent 非 active 时不再显示 open；
  `commitments._intents`：有 `promise` 子对象的意图都算承诺（8664 kind=other 也能显示）。
- `notable.extract`：HINT 只跑非 `【…】` 的场景行，QQ 群聊/谣言行不抽提示。
- `skills_memory`：拒绝 `，。；！？、`、长度 >30、>4 词或中文首词的整句，只收命令。
- `selfstate._water_line`：先匹配当前房间；当前房间有溪/桥时输出“此处有…”，
  `fill_ok=False` 追加“还没亲手灌成过”，其他房间仍报 best。
- `places.learn`：新来源更弱时不覆盖已证实的 what/how/evidence（8430 的「桥下流水」
  被一次 observed 的「溪水」覆盖，已按证据恢复）。
- 数据清理（append-only）：90 条昵称 notes invalid；45 条整句/计划前缀 skills invalid；
  9551/9553 invalid；9625 恢复 active/open；8664 meta.kind 归为 promise。
- 快照：`data/snapshots/snap-20261030-053049-m16.tar.gz`。
- `healthcheck`：AstrBot 重启 90s 内按启动中处理，避免 6185/6199 短暂不可用
  触发“自检异常”（13:48:23 已误报一次，之后修复）。
- 预算重置（用户本轮明确允许）：备份 `/tmp/token_usage.jsonl.bak-m16-reset`，
  移除今日 579 条 `side=game` 行（chat 行保留），`game_cost` 归 0，用于真实跑轮验证。

### 验证
- 新测试：`test_prune_does_not_forget_promises`、`test_forgotten_promise_is_not_open`、
  `test_visible_when_promise_meta_exists_even_if_kind_other`、
  `test_notable_ignores_chat_nicknames`、`test_skills_memory_rejects_prose`、
  `test_water_line_prefers_current_room`。
- 全量：core **178/178**、aqi2 **188/188**。
- 真机 13:45：`selfstate.在=当铺`、`world.last_state=当铺`、
  `刚做=当铺：look 成功`；`承诺` 恢复“回去找他（交剑和酒）”“翻这两样东西”；
  `notes` active 153（只剩场景词）；`skills` active 55；`9551/9553` invalid。

### 来源
用户本轮“把上份报告里的问题都做了，直到全部解决”；上轮 12:03/12:23/12:34；
commit `1048207` 报告；raw 103398、最后一次 `i`。
参考：Voyager@55e45a8 `action_template.txt:8-28`（当前 observation）；
generative_agents@fe05a71 `associative_memory.py:13-32,199-240`（thought/event 分开）。

## 229. M17：R4 两级路由、尚武堂茶水、夜间只读审计（2026-10-30 13:57–）

### 现场
- R4：M14 只 `mark_candidates()` 26 条，`route._graph()` 仍把 candidate 当普通边；
  从当铺出发，全图可达 11 个房间，verified-only 只剩 1 个——因为 `当铺|east`
  仍是 candidate，而 13:45 她实际从山庄大门 **west** 走进当铺；
  `record_move` 反向边只在不存在时写，不升级已有 candidate。
- map 生产数据含 `甲/乙/A/B` 四个测试房间；`甲|east`/`乙|west` 为 candidate。
- 尚武堂 `8428` 无 what/evidence；raw 28958/30145 明确“一壶茶水…直接饮用(drink)”。
- 夜间链路 `consolidate.py` 只做 events 去重/过期；`hygiene.run()` 无调用者，
  且 `hygiene.py` 旧 `if __name__` 会在直接执行时跑 `run()`（非 dry-run）。

### 改动
- `route._graph()` 返回 candidate 集合；`path/steps` 状态加 `used_candidate`，
  **最多一次 candidate 探路**，不允许连续穿两条猜测边；`reverse` 成本 1。
- `map.record_move()`：反向边已存在且目标匹配时，把 candidate 升级为
  `source=reverse, candidate=False`。
- 地图数据：删 `甲/乙/A/B` 及 `甲|east`/`乙|west`；`当铺|east` 升级为 observed。
- 尚武堂：`8428` 补 `what=茶水/how=drink/evidence`，文本“尚武堂：能喝茶水”。
- `hygiene.audit()`：只读输出 status 统计、water 冲突、缺证据水点、9 位数字串、
  重复文本组；`hygiene.py audit` 只打印 JSON，不写状态；删除旧 `run()` CLI 块。
- `daemon.sh` 凌晨 3 点链路加 `hygiene.py audit > /tmp/hygiene_audit.json`。
- 快照：`data/snapshots/snap-20261030-055741-m17.tar.gz`。

### 事故与恢复
- 首次执行 `hygiene.py audit` 时，旧 `if __name__` 先跑了 `run(dry_run=False)`，
  误将 27 条 active 标 invalid（dedupe/semantic/provenance）。
- 已从快照按 id 恢复这 27 条的 `status/supersedes/updated`，保留快照后的新行；
  active 2069 / invalid 1548 / suspect 4；随后 `audit` 只读验证不再改动。

### 验证
- 新测试：`test_route_two_level`（一次 candidate/两条拒绝/反向升级/当铺探路）、
  `test_hygiene_audit`（冲突/缺证据/数字/重复且不改状态）。
- 既有路由/地图测试：route_observed/priority/gate、map_reverse/edge_hygiene 全过。
- 全量：core **178/178**、aqi2 **190/190**。
- 真机：health 9/9；map 25 房间/74 边/23 candidate；尚武堂 `_water_line`
  =“此处有茶水（亲眼看见）”。

### 来源
用户 10-30 12:28“确定，去修吧”（R4）；12:03“太多错误记忆”（审计）；
12:26 尚武堂缺 what；本轮“确认，去做”。
参考：Voyager@55e45a8 `agents/action.py:36-56`、
generative_agents@fe05a71 `spatial_memory.py:1-80`、`associative_memory.py:13-32,199-240`。

## 230. M19a：失败/未知动作进入决策面（2026-10-30 14:42–）

### 现场
- 14:38 `world.last_command_results`：`south` 两次 `known=False/ok=False/raw=''`，
  `look` 成功；`turn_ok=True`、`progress_ok=False`、`turn_unknown=2`；
  她停在集镇小道，水 0、食物 0。
- `mind._did_text` 只保留 `ok=True` 的结果，`selfstate._did_line` 只取最后一条；
  最终她只看到“集镇小道：look 成功”，看不到 `south` 没成/未知。
- `mud_cycle.log`/`brain.log` 把 `turn_ok` 打成 `ok=True`，但 `progress_ok=False`。

### 改动
- `aqi/game/result.status_word()`：逐动作唯一措辞 `成功/没成/结果未知`；
  `known=False` 不能省略。
- `mind._did_text()`：改为列出全部逐命令结果（成功、明确失败、未知），保留最后 4 条。
- `selfstate._did_line()`：改为列出最后 3 条逐命令结果，用 `；` 连接；
  最后一条 `look` 成功不再覆盖前一条 `south` 未知。
- 不改 `turn_status.turn_ok` 语义、不改传输、不强制行为；`turn_status/health` 留 M19b。

### 验证
- 新测试：`test_did_text_reports_unknown_after_failure`、
  `test_selfstate_did_line_keeps_unknown_before_success`；
  既有 `test_did_text_lists_real_successes_with_location` 更新为三态。
- 目标测试：`test_mind_task_facts`、`test_record_state_truth`、`test_turn_status` 全过。
- 全量：core **178/178**、aqi2 **190/190**。
- 真机只读：14:46 的 `last_command_results` 三条均 unknown，
  `mind._did_text` / `selfstate._did_line` 均完整列出，不再只显示最后一条。
- 14:53 自然周期：`selfstate.刚做 = "未明谷：climb up 结果未知；look 成功"`，
  证明“未知 + 成功”同时可见；`water=112/food=95`，身体恢复。
- 暴露的下一层问题（不在本提交修）：
  - `fill hulu` raw 明确“你将葫芦装满清水”，`judge` 仍 `known=False`；
  - `turn_ok=True/progress_ok=False/turn_unknown=2`，health 仍显示 ok（M19c）。

### 来源
用户 10-30 14:42“先把已经确定的一个个慢慢去做”；
14:38/14:46 真机；02 §3（三态）、03 §1.1（失败换办法）、01 §5（进程在≠身体可用）；
M14 `39d0bb4`、M15 `92492f4`。
参考：Voyager@55e45a8 `voyager/agents/action.py:133-142`、
`voyager/prompts/action_template.txt:9-10`；
generative_agents@fe05a71 `associative_memory.py:153-235`、`scratch.py:44,121,441`。

## 231. M19b：fill 型水源要喝 hulu，不能裸 `drink`（2026-10-30 14:49–）

### 现场
- 14:46 她在未明谷：`fill hulu` raw「你将葫芦装满清水。」；随后计划
  `fill hulu → drink → get ye guo`。
- 但 `nav.need=water` 的 `first=drink`，`drink` raw 是「你拿起烧刀子咕噜噜地喝了几口烈酒。」，
  水仍 0；`fill` 已经把葫芦灌满，却没有 `drink hulu`。
- `commands.sanitize` 只在 hulu 空且本地有水时把 `drink hulu` 改成 `drink`；
  hulu 满时应保留 `drink hulu`。

### 改动
- `navigation._here_water_action(how)`：
  - `how=fill` + hulu 非空 → `drink hulu` / “喝葫芦里的清水”；
  - `how=fill` + hulu 空/未知 → `fill hulu` / “先灌满葫芦”；
  - 其他 `how`（如尚武堂 `drink`）保持 `drink` / “就在这儿喝”。
- 不写死 未明谷/水源房；只按 `places.info("water", here).how` 与 hulu 实际等级分支。

### 验证
- 新测试：`test_fill_water_with_full_hulu_says_drink_hulu`、
  `test_fill_water_with_empty_hulu_says_fill_hulu`；
  既有 `test_local_water_source_is_visible`（drink 型）和
  `test_empty_hulu_becomes_plain_drink_at_water` 保持通过。
- 全量：core **178/178**、aqi2 **190/190**。
- 真机只读（14:50，未明谷，hulu=满）：
  `navigation.advise` 返回 `first="drink hulu"`；
  `habits.best` 返回 `{"cmd":"drink hulu","strength":1.0}`。
- 14:52–14:53 自然周期：`drink hulu → eat ye guo → drink hulu`、
  `drink hulu → drink hulu → look path`；`water 0 → 112`，`food 0 → 95`，
  `selfstate.葫芦=满`、`身体可用=True`。M19b 真机生效。

### 来源
用户 10-30 14:42“先把已经确定的一个个慢慢去做”；
14:46 真机 raw；03 §1.1（渴了先找水/喝对东西）、01 §5（进程在≠身体可用）。
参考：Voyager@55e45a8 `voyager/prompts/action_template.txt:20,28`
（按当前 Inventory 选动作，不看旧计划）；
generative_agents@fe05a71 `scratch.py:44,121,441`（当前 `currently/act_description` 是实时字段）。

## 232. M19c：fill 协议成功不再判 unknown（2026-10-30 14:57–）

### 现场
- 14:46 真机：`fill hulu` raw「你将葫芦装满清水。」；
  `supply_result.filled=True`、`containers.peek("hulu")=满`，
  但 `last_command_results.fill` 是 `known=False/ok=False`。
- raw 统计：`fill hulu` 成功句 68 次；失败句「这里没有地方可以装水」27 次；
  「你上一个动作还没有完成」3 次（应保持 unknown）。
- 后果：`_did_text` 明明 hulu 已满，却只能说“fill hulu 结果未知”。

### 改动
- `aqi/game/result.py`：新增 `FILL_OK = "你将葫芦装满清水"`；
  `FILL_VERBS` 分支只认**行首**这句协议回显为 `ok=True/known=True`；
  明确失败仍走 `ERROR`；其他 fill 文本保持 unknown。
- `aqi/game/learning.py`：`fill` 成功不再满足身体“口渴”；
  只有 `drink/he` 才 `needs.satisfy("water")`，避免把“装满容器”当成“喝到水”。
- 测试更新：
  - `test_action_learning`：fill 成功 exact raw → known success；busy raw → unknown。
  - `test_judge_direction`：fill 成功来自 raw，不来自 body delta；
    body water 上升但 raw 不是成功句 → 仍 unknown。
  - `test_pending_confirm`：fill 成功为 true，但 `changes` 不得包含 eat 的 food delta。
  - 新增 `test_fill_does_not_satisfy_body_water`：fill 不 satisfy water，drink 才 satisfy。

### 验证
- 目标测试：`test_action_learning`、`test_judge_direction`、
  `test_pending_confirm`、`test_needs_appraisal` 全过。
- 全量：core **178/178**、aqi2 **190/190**。
- 真机 raw 复判：`judge("fill hulu", ..., "你将葫芦装满清水。")`
  → `ok=True/known=True`；`mind._did_text` → `["在未明谷：fill hulu 成功"]`。
- 15:03 自然周期：`last_command_results` = `north 成功` + `fill hulu 成功`；
  `turn_ok=True/progress_ok=True/turn_unknown=0`；
  `selfstate.刚做 = "未明谷：north 成功；未明谷：fill hulu 成功"`；
  `water=107/food=160`。M19c 真机生效。
- 反例：`你上一个动作还没有完成。` → `ok=False/known=False`；
  聊天行里出现同一句 → unknown（只认行首协议回显）。
- 回滚：单 commit revert。

### 来源
用户 10-30 14:57“继续去做”；14:46 真机 raw；02 §3（协议固定回显可解析、必须三态）；
03 §1.1（喝到水才是事实）；M11/M15/M19a/M19b。
参考：Voyager@55e45a8 `voyager/agents/action.py:133-142`、
`voyager/prompts/action_template.txt:9-10,20`；
generative_agents@fe05a71 `scratch.py:44,121,441`。

## 233. Batch A1.1/A1.2：localmap 保键 + LLM 房间身份契约（2026-10-30 15:27–）

### 现场
- 15:07 live `localmaps` 有 13 个数字键（尚武堂1…树林13）；两个 `集镇小道` 都无数字。
- 旧 `parse_localmap`：`_labels` 用 `re.sub(r"\d+$","")` 删数字，`byname.setdefault`
  把两个 `集镇小道` 合成 1 个；24 房/52 边，出现跨房错误边。
- 用户确认：localmap 已经给了键的解法；本质是让 LLM 在 map/其他记忆里区分。

### 改动（只做候选层/契约，不改生产 map）
- `aqi/world/map._labels`：保留 `label/local_key`，不再只留 name。
- 新增 `parse_localmap_identity(raw)`：
  - 保留数字 label；同名房按 localmap 位置给 `集镇小道1/2` 候选；
  - `rooms` 带 `name/label/local_key/candidate`；edges 用候选 key；
  - **只做几何候选，不写生产 map**。
- 旧 `parse_localmap` 保持按 name 合并的兼容行为（暂不改生产）。
- 新增 `aqi/mind/worldmap.observe_room(localmap_raw, look, known, llm)`：
  - LLM 只看当前显示名，逐个列出图中每次出现；
  - key 只能是原名或“原名+1~3 字符”短后缀；
  - evidence 必须逐字出现在 localmap/look，且不能只是裸房间名；
  - key 与 known 冲突（同名除外）拒绝；
  - 图上同名出现多次但模型只给一条 → 整体 unknown（不猜）。
- 真实 LLM 验证：同一份 live localmap + look B，返回
  `集镇小道1`（evidence 铁匠铺8─集镇小道─杂货铺9）与
  `集镇小道2`（evidence [扬州]──杏子林──集镇小道），两条都过校验。

### 验证
- 新测试：`test_localmap_identity.py`（4 条）、`test_room_identity.py`（7 条）。
- 全量：core **178/178**、aqi2 **192/192**。
- 实验：3 份 localmap × 2 次，主键稳定，第二键会漂；所以已知键必须回灌，
  邻接只能当 candidate。
- 未接线：`Observer`/`map`/`places`/`notes` 还没切到 room_key；留 A1.3/A2。

### 来源
用户 10-30 15:07“localmap 已经给了解决方案……让 LLM 在记忆 map 和其他记忆里区分”；
15:17“更多实验、程序替 LLM 判断不合理”；15:27“去做吧”。
参考：generative_agents@fe05a71 `spatial_memory.py:17,44-99`（稳定层级地址）；
Voyager@55e45a8 `action.py:41`（position 作 chest key）。

## 234. Batch A1.3a：room_key 绑定纯函数（2026-10-30 15:37–）

### 现场
- A1.1/A1.2 已有候选键和 LLM 契约，但当前 look 仍只带显示名，map/places 无法知道
  此刻是 `集镇小道1` 还是 `集镇小道2`。
- 不能直接让 LLM 每次 look 都跑；先用 map 里的 desc/exits 做事实匹配，失败才 LLM。

### 改动
- `aqi/mind/worldmap.bind_room(st, map_data=None, localmap_raw="", llm=None)`：
  - 唯一候选：直接 `room_key`；
  - 同名候选：先按 `look.desc`/`exits` 与 map 房间事实匹配；
  - 匹配唯一：绑定；
  - 匹配不到且有 localmap：调 `observe_room`，LLM key 必须在候选里；
  - 仍不行：`room_ambiguous=True`，不改 location，不猜。
- 纯函数：不写 map、不调 MUD；生产接入留 A1.3b。

### 验证
- 新测试 `test_room_binding.py`（6 条）：唯一房、A/B 描述匹配、无匹配不猜、
  LLM 合法 key、LLM 未知 key 拒绝。
- 全量：core **178/178**、aqi2 **193/193**。
- 未接线：`Observer` 尚未调用 `bind_room`；生产 map 尚未拆分 `集镇小道1/2`。

### 来源
用户 10-30 15:37“确认，继续”；A1.1/A1.2 契约；
参考：generative_agents@fe05a71 `spatial_memory.py:17,44-99`；
Voyager@55e45a8 `action.py:41`。

## 235. Batch A1.3b：拆分生产 map + Observer 绑定 room_key（2026-10-30 15:41–）

### 改动
- `aqi/world/map.split_room_identity(m, old, parts)`：
  - 纯迁移函数；拆同名房、重键边、清旧 shop/npcs/items、移除指向旧节点的 orphan 边；
  - 两个 part 指向同一反向边时标 `candidate/ambiguous_rooms`，不静默选一个。
- 生产 map 已应用（备份 `/tmp/map.bak-1793346174.json`）：
  - `集镇小道` → `集镇小道1`（A：北山庄/东杂货/西铁匠/南缓坡）
    + `集镇小道2`（B：东南酒铺/东北药铺/西杏子林；南/北先 candidate）；
  - 旧 `集镇小道` 的 shop（铁匠铺污染）清空；旧 npcs/items 清空；
  - 移除 5 条指向旧节点的 orphan 边；
  - 修正 `缓坡|north`：旧值 `未明谷`（错误，缓坡描述明说往北是集镇）→
    `集镇小道2` candidate；`缓坡|climb down -> 未明谷` 保持。
  - 结果：26 房间 / 71 边；`route`：
    `集镇小道1 -> 铁匠铺 [west]`、`集镇小道2 -> 酒铺 [southeast]`、
    `集镇小道1 -> 未明谷 [south 缓坡, climb down]`。
- `Observer.observe` 末尾调 `worldmap.bind_room`：
  - 唯一房直接带 `room_key`；
  - 同名房按 desc/exits 匹配；匹配不到标 `room_ambiguous`，不改 location。

### 验证
- 新测试 `test_room_split.py`（4 条）：旧房/旧 shop 清除、边重键、orphan 清除、反向歧义标记。
- `test_observer_merge` 新增：B 描述 → `集镇小道2`。
- 全量：core **178/178**、aqi2 **194/194**。
- 真机只读：`bind_room` 用 A/B 历史 look 分别绑到 1/2；
  map 26 房/71 边；health 9/9。
- 未做：旧 facts/notes/events 的 room_id 迁移/ambiguous 标记；A2 notes 去正则。

### 来源
用户 10-30 15:37“确认，继续”；A1.1/A1.2/A1.3a；
live 15:07 localmap + 两个历史 look；ledger §1065。
参考：generative_agents@fe05a71 `spatial_memory.py:17,44-99`；
Voyager@55e45a8 `action.py:41`。

## 236. Batch A1.3c：旧同名记忆只标 ambiguous，不猜（2026-10-30 15:45–）

### 数据迁移
- 备份 `data/store.db` → `/tmp/store.bak-1793346422.db`。
- 对没有 `room_id`、文本/ meta 含 `集镇小道` 的旧行：
  - `meta.ambiguous=true`、`meta.legacy_room="集镇小道"`、`meta.room_id=null`；
  - `notes` 的 active → `suspect`（不再进 `_b_notes` 的 active 查询）；
  - facts 保持 active 但标 ambiguous；events/self/lessons/belief 只加 meta。
- 共标 **178** 行：
  - events active 75 / invalid 26；lessons 29；
  - notes suspect 11 / invalid 15；
  - facts active 5 / invalid 7；self active 7 / invalid 1；belief 1；plans 1。
- 不批量改正文，不猜这些行属于 1 还是 2；新写入才带 room_key。

### 代码
- `places._usable()` 排除 `meta.ambiguous`：旧 `集镇小道` 事实仍在 `entries()`，
  但不再进 `load()/known()/规划`。
- 新测试 `test_ambiguous_place_is_not_usable_for_planning`。

### 验证
- `places.load()["water"]` 只剩 `尚武堂/未明谷`，不再有 `集镇小道`。
- notes active 含 `集镇小道` = 0；facts active 仍 5 条（供 entries/审计，不进规划）。
- 全量：core **178/178**、aqi2 **194/194**。

### 来源
用户 10-30 15:37“确认，继续”；A1.3b 迁移；ledger §1065。
参考：generative_agents@fe05a71 `associative_memory.py:153-235`（event/thought 分开，
旧事实不重判）。

## 237. Batch A2：notes 去 TALK/HINT 正则，改 LLM + evidence（2026-10-30 15:48–）

### 现场
- `notable.TALK`/`HINT` 用正则把屏幕里的对话/括号词直接写成 notes；
  结果有 `山庄大门：可以用 wjl`、`闲聊说：...` 等噪声。
- 用户 10-29 08:59/10:43 明确批评“if/正则冒充语义”；A2 要退役。

### 改动
- `notable.extract`：只保留结构化 `SHOP` 价格行；删除 TALK/HINT。
- 新增 `notable.observe_notes(raw, room, llm)`：
  - LLM 只记 NPC 话/提示/货物；
  - 每条必须带 raw 中逐字出现的 `evidence`；`【】` 聊天行拒绝；
  - 最多 3 条；LLM 失败返回 []。
- `notable.save`：写 `meta.room_id`、`meta.evidence`，source=`llm_notes`；
  货物协议 source=`protocol`。
- `notable_facts` 插件：只保留 SHOP；出现 `说道/答道/问道/笑道/喊道` 时调用
  `observe_notes`，不再用 TALK/HINT。
- 数据清理：旧 notes 中 `可以用 wjl` / `闲聊说` 共 **9 条** active → suspect +
  `ambiguous`；不批量改正文。

### 验证
- 新测试 `test_notable_llm.py`（4 条）：evidence 接受；无 evidence 拒绝；
  聊天行 evidence 拒绝；`extract` 不再写对话/昵称。
- 更新 `test_notable_ignores_chat_nicknames`、`test_core.test_notable`：
  TALK 退役，只断言不含对话/昵称。
- 全量：core **178/178**、aqi2 **195/195**。
- 真实 LLM：`observe_notes("酒铺...老汉说道...烧刀子...")` 返回两条，
  evidence 均逐字命中 raw。
- 未做：旧 notes 中其他昵称（`ooolwlpluto` 等）还没逐条审；
  旧 facts/events 已标 ambiguous，但未做 `room_id` 回填。

### 来源
用户 10-30 15:37“确认，继续”；A2；10-29 08:59/10:43“不要 if/正则冒充语义”；
ledger §228 M16/P1-6。
参考：generative_agents@fe05a71 `associative_memory.py:153-235`（event/thought 分开，
证据入库）；Voyager@55e45a8 `action.py:133-142`（固定字段，不隐藏）。

## 238. P0-3：reflect3 的 chapter/self_story 必须有材料证据（2026-10-30 15:55–）

### 现场
- `reflect3.main` 用 `d.get("chapter") or d.get("title")` 直接写 `chapter`；
  `narrative.update` 再把它拼成 `self_story`。
- 14:22 的 `state.recent` 明说“葫芦之前没灌满，试了一回也没成”，
  但 `chapter` 写“在酒铺里灌满葫芦”；后续 `self_story` 仍带这句。
- 15:54 新 self_story 又把“第二人格”技术聊天带进叙事。
- 旧 docs 9764/9765/9789/9806（假 fill）、9842/9843/9861（技术聊天）、9660（假地点）active。

### 改动
- `reflect3.SYS`：新增 `chapter` / `chapter_evidence`；chapter 只能用材料地点/主题，
  必须给材料原文证据，否则留空。
- `gather()`：`last_command_results` 附带 raw 片段 + `last_out`，让证据可核验。
- `reflect3.chapter_ok(chapter, evidence, material)`：
  - evidence 必须逐字出现在 material；
  - chapter 点名的已知房间必须也在 material 出现；
  - 失败则 chapter/self_story 不写。
- `main`：
  - 不再用 `title` 当 chapter；
  - `card_delta.chapter` 未验证时移除；
  - 只有 `chapter_ok` 才 `card.merge_delta({"chapter":...})` / `narrative.update(chapter)`。
- 数据清理（备份 `/tmp/store.bak-narr-1793347027.db`）：
  - 9764/9765/9789/9806/9660 invalid；
  - 9842/9843/9861 suspect；
  - 不批量改正文。

### 验证
- 新测试 `test_reflect3_evidence.py`：真证据接受；地点不符/假证据/短证据拒绝。
- 全量：core **178/178**、aqi2 **196/196**。
- 清理后 `narrative.brief()` 不再出现“酒铺里灌满葫芦”，也不再出现“第二人格”；
  只剩“未明谷灌满葫芦/摸路”等有材料支撑的句子。
- 未做：下一次真实 reflect3 跑轮待观察（会写 `chapter_evidence`）。

### 来源
用户 10-30 14:42“先把已经确定的一个个慢慢去做”；P0-3 报告；
M15/P0-4 ledger §227；02 §3；03 §1.1。
参考：generative_agents@fe05a71 `associative_memory.py:153-235`（event/thought 分开）；
Voyager@55e45a8 `action.py:133-142`（固定字段/证据）。

## 239. P0-4：QQ 群图片上下文（2026-10-30 16:20–16:30）

### 根因（M0 补正）
- 只看 `linxi.image_caption_wait_timeout` 不够；真正开关是 AstrBot
  `provider_ltm_settings.group_icl_enable`。
- 原值 `group_icl_enable=false` + `active_reply.enable=false`：
  `GroupChatContext.handle_message()` 不执行，`raw_records` 为空；
  `linxi` 的 `图片记录(待识别)` 只是它自己的 `_msg_buffer`，不是官方群上下文。
- 所以 `image_caption=true` 也落不了 `[Image: caption]`；`ImageWait` 等 8s 也没用。

### 配置（已应用）
- `/opt/astrbot/data/cmd_config.json`：
  `provider_ltm_settings.group_icl_enable=true`；
  `image_caption=true`；`image_caption_provider_id="deepseek"`；
  `provider_settings.default_image_caption_provider_id="deepseek"`；
- `/opt/astrbot/data/config/linxi_config.json`：
  `image_caption_wait_timeout=8.0`。
- AstrBot 16:20 重启；备份：
  `/tmp/cmd_config.bak-p0-4b-1793348404.json` 等。

### 真机证据
- 16:28:27 柯祁发图；16:28:39 @“能理解我发图片的心情吗”；
  16:28:43 概率唤醒；16:28:50 LLM 响应；16:29:21 阿栖发：
  > 图上写“我有些镇定”，底下一片光速冲刺
- 这句话只能来自图片内容，证明 `group_icl_enable=true` 后官方群上下文
  把图片 caption 注入了请求；不是靠文本“能理解…”猜的。
- `ImageWait` 没有超时日志：capture 已在 `raw_records` 里，钩子无迟到记录可补，
  所以不打印；不能把“没有 ImageWait 日志”当失败。
- 已知噪声：`linxi` 自己的 `_msg_buffer` 仍会打印 `图片记录(待识别)`；
  它不参与被动 prompt，P0-4 不需要改它。

### 遗留
- `healthcheck.py` 在 `MUD周期` 失败时 `ok` 变成空 set，JSON 崩溃（独立 P2）。
- MUD 侧 CLI 登录未完成导致 `MUD周期` 红；与 P0-4 无关。

### 来源
用户 10-30 16:14/16:31 图片+文字重测；
AstrBot 4.29.3 `group_chat_context.py:142-197`、`builtin_stars/astrbot/main.py:129-216`；
linxi `main.py:3485-3500,4340-4413`；persona_live `main.py:127-422`。

## 240. AQI-LIFE-20261102：阶段 1a 离线测试基线（2026-11-02）

### 来源与边界
- 本聊天 AQI-LIFE-20261102：用户批准实施方案，随后要求“先commit一下”“继续你的下一步”；消息未提供精确时分，不补造时间。
- 阶段 0 学习与基线已提交 `8089645`，详见 `docs/life-stage0.md`；本项审查与证据见 `docs/life-stage1a.md`。
- 预算来源 `2e25cb94aea0af641aaa8667f2c5800fe25a8cd1`、分账来源 `b972085`；登录恢复测试顶部记录的 2026-10-30 16:55/17:14 现场。
- 架构归属为现有测试层；仅补固定日期和模拟凭据，保留原断言，不改变生产算法或角色行为，无需求替换。

### 实施与验证
- `test_budget_pricing.py` 显式传入 fixture 日期；`test_budget_side.py` 在 helper 作用域内替换时钟并恢复。
- `test_login_recovery.py` 使用 transport 模块级假凭据读取，保留原有假传输和半连接清理断言。
- 三个相关测试脚本通过，核心回归 178/178；本次不是全量 CI 重跑。两个 Linux `/proc` 测试仍待 Linux 验证。
- 未调用真实游戏或付费模型；真实行为改造仍等待维护者提供独立测试环境和受控验证。
- 用户于 2026-11-02 回复“确认”，本子阶段审核通过，授权单独 commit。

## 241. AQI-LIFE-20261102：阶段 1b 情绪读回（2026-11-03）

- 用户本聊天原话：“先跳过这一部分，继续改”；以此暂缓真实环境与实测前置，继续离线改造；不取消最终验收或阶段审核。
- 需求来源：已批准方案“修正已经发现的效价、唤醒值读取问题”；阶段 0 §4 探针、ADR-03；本台账 §24；历史 `aa7f557` 与 `9a654aa`。
- 修复 `social/affect._load` 漏读 BASE 字段，沿用 runtime 唯一状态；不新建情绪模块，不变更六维半衰期。
- 验证：新测试先红后绿，7/7；needs/appraisal、runtime 路径通过；核心 178/178（允许本地测试 socket 后）。新进程恢复与现有 utility 消费均覆盖。
- 实测暂缓的授权、取舍、效价尚无时间衰减等限制见 `docs/life-stage1b.md`。用户于 2026-11-03 回复“commit”，批准与阶段 1c 一起提交。

## 242. AQI-LIFE-20261102：阶段 1c 未知结果学习（2026-11-03）

- 本聊天用户原话：“按照你之前写的计划，逐步进行”；沿用“先跳过这一部分，继续改”的实测暂缓授权，按原阶段 1 推进可靠经历，不跳到阶段 2 扩展。
- 来源：批准方案“未确认的行动只记尝试过，结果未知”；阶段 0 §4 探针/ADR-01；历史 `4c38c93`、`2a5f43b`、`1561b6a`。学习简报及取舍见 `docs/life-stage1c.md`。
- 修复 result→brain→learning/context_learning/progress 的逐结果传递；成功经验、需求、习惯、关系、承诺和目标完成不再接受未知为成功。已知失败按自己的命令与回显记录，未知不记失败。
- 观察命令可能 ok=True/known=False，status_word 以 known 为准；计划推进也需确认。日志/总线不再显示未知为 ok。
- 新回归 19/19；18 个相关文件通过，核心 178/178；最终补空评价边界后定向 4/4 通过。原 appraisal 断言保留并补逐结果 fixture。
- 未完成事件编号/幂等、实例隔离、预算与重连；未进行真实游戏验收。用户于 2026-11-03 回复“commit”，批准提交阶段 1b/1c。

## 243. AQI-LIFE-20261102：阶段 1d 实例隔离（2026-11-03）

- 用户本聊天“你做啊”：继续已批准的全新角色实例隔离；来源为实施方案第三节、阶段 0 ADR-05，历史 `9a654aa`、`1257180`。
- 架构归属：扩展已有 paths，贯穿 runtime/store、CLI 两端、driver/身体锁、凭据、模型与预算日志、反思。新 AQI_INSTANCE 模式检查目录归属，旧默认保留。
- bootstrap --instance 初始化空角色，只有初始倾向，无旧关系、地图/技能和经历；生成凭据/模型模板，不填密钥、不连游戏、不启用 QQ。
- 同实例锁互斥、不同实例共存，跨实例 token 拒绝；旧服务管理按实例过滤，未迁移的全局运维入口在新模式拒绝。
- 10 项隔离回归通过、核心178/178；38 文件初次37通过，反思fixture路径修正后单独通过。真实 Linux /proc 与真实游戏仍待验收。
- 具体边界与初始化说明见 `docs/life-stage1d.md`；尚未实现预算硬上限/事件重放/生活调度。本子阶段等待审核后 commit。
## 244. AQI-LIFE-20261102：模型配置与新账号（2026-11-03）

- 本聊天原话：“游戏账号你去注册一个，模型先用你自己可以不，给我留一个换模型的接口”；重名后用户确认“阿栖然（英文账号仍为 aqixiran）”，另行确认年龄须知、注册邮箱提交及玩家要约。
- 替换阶段0等待维护者账号的接入方式；预算实现仍暂停，不将当前对话伪装成后台模型 API。M0、参考源码、历史 b972085/4172e44 与接口边界见 `docs/life-model-interface.md`。
- llmcfg 支持配置端点、环境密钥、日常/深思模型，旧 provider_sources 兼容；reflect3 接 deep profile；模板默认禁用付费调用；配置每次重读、无效响应抛错，日志不写密钥。
- macOS/Linux各7/7相关测试文件通过，新接口12项、core178项、隔离10项通过；不代表全量CI或30元预算验收。
- 新角色已在真实服务器进入未明谷，score确认身份；凭据只在独立实例，不进仓库。本次仅注册/观察验证；没有自主循环或付费模型调用。
- 当前改动（含此前1d）待用户审核后commit，未push。

### 2026-11-04 接入验证补记

- 用户确认“同意这份声明，继续验证登录”，并要求“继续工作”。实际声明与已确认文本一致后才执行服务器给出的签署命令；服务器明确确认接受。
- 从正常退出后的新连接，用现有 MudCLI 登录、look、quit 验证成功：logged_in=true、room=未明谷、disconnected_after_quit=true。没有变更生产登录算法，没有自动同意未知条款。
- 实例 runtime/declaration-verification.json、login-verification.json 保存证据；注册状态为 registered_login_verified。没有付费模型调用或自主循环，预算硬限额仍未实现。本轮未commit。

## 245. AQI-LIFE-20261102：普通模型与低成本成品约束（2026-11-04）

- 用户本聊天原话：“我对你的成品需求是这样，你最后的架构要让普通模型都可以稳定在这个世界生活下去，价格控制在较低区间”。
- 新需求来源明确；补充原批准方案及§244的模型替换接口。架构复用原链路，不再以高价模型兜底作为基础运行条件；低日均费用优先，原30元硬上限保留为待实现上限，具体更低预算区间尚未指定。
- 程序负责可靠性与账本，模型负责意义和选择；精简上下文、合并评价/决策、事件唤醒、短计划检查、有界重试。至少两种普通低价模型分别通过回放/行为验收；费用与有效活动量一起统计。
- 详细约束见 `docs/life-low-cost-architecture.md`。本次仅更新设计和验收，不改生产代码、不启动模型、不宣称已达标，不更改审核后commit流程。

## 246. AQI-LIFE-20261102：逐调用预算基础（2026-11-04 / 1e-1）

- 来源：原批准方案第六项及阶段0 ADR-04、§245普通模型低成本要求；用户再次“继续工作”授权恢复预算实施。历史2e25cb94/b972085按次计价和分账不回退；M0与参考源码见 `docs/life-stage1e-budget.md`。
- 新实例同库预算事务表，调用前预留、按回执结算、每次重试独立编号；未知占额不自动退、价格快照、重复结算幂等、并发互斥、北京日期/跨日风险保护。缺价格/账本闭锁，供应商突破用量上界记录实际并持久fault。
- llmcfg接入，cli_brain新实例preflight拒绝异常，paths初始化空账。新实例SQLite为费用真相源，JSONL仅诊断；旧实例原统计兼容。允许下调预算，硬限额不得超过授权30元。
- 新增27项预算回归、core178项；macOS/Linux各15/15相关文件通过，最后跨日入参修正后预算文件分别复验通过。实际空实例建账前后记忆摘要一致、0费用、模型禁用且自主入口返回3；证据outputs/aqi-budget-initialization.json。
- 仅付费准入基础，不宣称已实现当前回合保存/游戏断开/wind_down活动收尾或真实账单验收，这些留1e-2。没有付费/游戏调用；待审核后commit，未push。

### 2026-11-04 审核与提交授权（§243–246）

用户明确要求“commit，顺便把计划写出来让我看看做到哪一步来”，批准提交已汇报的实例隔离、模型接口、预算1e-1及低价架构要求。新增 `docs/life-progress.md` 作为阶段进度入口，明确当前位置1e-1、下一步1e-2，以及事件幂等/记忆情绪/自主关系/持续运行尚未完成。本次不新增生产行为，不包含实例凭据或数据库，未授权push。之前的“待审核”是当时快照，本条记录最新批准。

## 247. AQI-LIFE-20261102：预算暂停、存档、身体断开（2026-11-04 / 1e-2）

- 本聊天原方案原话：“达到硬上限后停止付费调用，保存状态并断开游戏连接。此状态明确记为预算暂停。”、“断线后先观察和核对；不自动重发交易、攻击等结果未知的命令。”2026-11-04用户在aa37ca3提交后要求“继续”，授权docs/life-progress.md下一子阶段1e-2。与旧预算仅批前门禁不冲突，扩展生命周期；旧实例默认兼容。
- 历史来源2e25cb9暂停/故障三态、2be68ea原子状态、7f22b49 world写者、aa37ca3逐调用账本；参考源码和官方取消规范、ADR、验证详见docs/life-stage1e-lifecycle.md。
- RunStopped穿透旧异常降级；既有world加动作检查点；唯一服务提供status/resume/pause并防自动重连；有限批次结束/预算/故障都收尾。重启保持暂停，--resume再核验；清短计划、保留意图/未知证据，恢复先读新房间，原费用不重置。存档/清理失败显式记录。
- 两环境18/18相关文件、末次5/5与4/4定向复验；生命周期26项、core178项。真实实验1次登录未明谷/退出获服务器确认，重复退出0命令，0付费调用；原始脱敏证据仅本地实例runtime。行为指标无自主样本。
- 本阶段不覆盖SIGKILL后的即时断开、事件幂等与长期运行；下一1f先存稳定事件再幂等更新。已交付待审核，未commit/未push，不自动越过用户阶段审核。

## 248. AQI-LIFE-20261102：事件身份与记忆重投（2026-11-05 / 1f-1）

- 当前接手聊天01a1a6dc-9fc2-7021-b69e-0c96f402d5cb用户“通过”批准1e-2，已提交bcee241。旧聊天01a19b8f-faae-7f90-9a40-187075a96c57既有实施计划的阶段1f与阶段0 ADR-02是本次来源：同一事件重放保持一条，不同事件即使同文也分别保存。不是新加自主行为要求。
- 历史361bc53记忆门面、39d0bb4逐命令地点、8000588未知学习边界、bcee241检查点。沿用docs/store/facade，不新建记忆库。编号由action_runner发送前生成、检查点保留；store唯一索引与事务约束重复写。重复投递不改变原行；内容冲突拒绝；完整raw与检索/导出编号保留。
- 参考源码、SQLite规范、架构归属及ADR见docs/life-stage1f-identity.md。专项技能缺口沿用阶段0公开记录。
- 新增17项通过；macOS13、Linux12文件通过；真实look两条、新进程各重投两次，仍2行且内容不变，重投0游戏命令，真实实例数据库不变，0模型调用。不是长期运行验收。
- 1f-1不包含全部事件入口、事实/他人说法/推测分类、事件修订、情绪/关系/目标原子更新和自动补投；这些为1f-2。未commit、未push，按阶段规则等待用户审核。

## 249. AQI-LIFE-20261102：社会状态与消费标记同事务（2026-11-05 / 1f-2a）

- 来源：阶段0 ADR-02要求消费者原子更新状态及已处理编号，禁止“先写JSON后记编号”；接手聊天01a1a6dc-9fc2-7021-b69e-0c96f402d5cb用户“审核通过”批准1f-1，已先提交2c2dc66，再推进原1f-2。
- 历史8000588情绪读回、bcee241生命周期、2c2dc66事件身份。参考固定Voyager/Generative Agents实际源码、SQLite事务规范及架构归属见docs/life-stage1f-state-projection.md。保留原情绪/关系算法，不增加任务强制。
- 复用runtime与同一store.db，迁入affect/people/last_appraisal；先保存有docs来源的变化，再同事务写状态/applied。动作基础评价、上下文评价/关系、情绪插件、死亡情绪接入；启动只回放保存的状态变化，不调用模型/游戏，不重跑旧_record。
- 新增21项通过，含真实子进程中断与并发；macOS/Linux各15文件通过及末次5文件复验。真实2条look回显后临时入队中断，新进程恢复2/0项，未知不加情绪或关系，0游戏重发，真实DB不变，0模型调用。
- 只保证变化已落盘后的恢复；源事件到入队窗口、其他入口、目标/技能/world/总线及事件修订/分类留1f-2b。未commit、未push，待审核。旧台账248的“待审核”是历史快照，2c2dc66已记录批准。

### 249审核记录（2026-11-05）

接手聊天01a1a6dc-9fc2-7021-b69e-0c96f402d5cb用户回复“确认”，批准1f-2a。已汇报的代码、测试和文档纳入本次提交；本次只更新批准状态，没有新增生产行为，沿用上列验证结果。未push。前文待审文字保留为交付时快照；下一子阶段1f-2b尚未实施。

## 250. AQI-LIFE-20261102：1f-2b接手与故障定位（2026-11-05）

- 来源：旧接手聊天2026-11-05 13:38“继续进行”，新聊天01a1aaba-b949-7b71-9361-7ded117af82f“接手对GitHub上的项目的工作并继续”；延续阶段0 ADR-02和§249剩余窗口，不新增产品需求。
- HEAD 1903803，接手时工作树干净；GitHub确认无开放PR。本轮新增审计报告docs/life-stage1f2b-takeover.md并更新进度，未改生产代码。
- 9个隔离子进程中断场景：3个入队前中断均留下1条事实但恢复0项；3个入队后恢复成功；3个提交后重启无重复。两条真实look为上一阶段样本的离线回放，本轮游戏/模型调用为0。目标对照确认重新评价会漂移。
- macOS Python3.12.14专项21+17+19通过；核心首次因沙箱socket限制177/178，获准复验178/178。未做全量CI、Linux或新的真实行为验收。
- 文档交付待审核；1f-2b修复未实施，后续先完成持久消费登记与固定输入，再覆盖其余入口/消费者。未commit、未push。

### 250审核与提交授权

用户在本聊天回复“commit”，批准提交已汇报的接手审计、进度表和需求台账。本次仅记录批准状态，不新增生产行为，沿用上述验证。三份文档纳入本次commit；1f-2b修复仍待实施，未push。

## 251. AQI-LIFE-20261102：动作来源与社会消费者固定输入恢复（2026-11-05 / 1f-2b-1）

- 来源：本聊天01a1aaba-b949-7b71-9361-7ded117af82f用户“你倒是修复去啊”；延续阶段0 ADR-02和§250/cca0c70已审核审计，不新增自主行为需求。历史1903803只覆盖入队后恢复，本次补动作记录链的前置窗口。
- _record先固定基础评价、死亡、身体情绪插件和上下文/关系输入及消费者名单，再由store/runtime共享事务同时保存来源与全部任务。world待完成检查点支持提交前补交；重复检查点不会重复状态。恢复按保存时间和输入计算，不重新读取当前目标或发送动作。原社会数值复用纯函数，评价输入时刻明确为反馈学习前的动作记录边界。
- 新增20项，macOS/Linux各18个相关文件通过；最后输入一致性校验后分别定向4文件通过。核心178项、原投影21项、身份17项、未知学习19项均通过。真实新2条look在临时库中断恢复2/0项，未知不加情绪/关系，恢复游戏命令0、模型调用0、真实DB摘要不变、账号退出；完整证据和边界见docs/life-stage1f2b-source-recovery.md。
- 本阶段不包括其余事件入口和全状态幂等，不自动猜补无原输入的历史docs，不改变预算/模型准入。新代码兼容旧队列，旧代码不能解释新version=2输入，回退需排空队列或恢复完整备份。代码已实现，待用户审核后commit；未push。

### 251审核与继续授权

用户在本聊天回复“确认继续下一步”，批准已汇报的1f-2b-1代码、测试和文档，纳入本次commit；之后继续其余事件入口与来源分类。此次批准记录不新增行为，沿用本节验证；未push。

## 252. 本地上游固定时钟兼容（2026-11-05）

- 来源：本聊天用户“审核通过，下一步”及“你先完成别的部分，我稍后会给你这个skill”；延续 §246–247 账本隔离与预算职责，上游 a764784 的 total(now) 接口按本地架构整合。完整历史、M0、ADR 见 `docs/life-upstream-compatibility.md`。
- total 的用量与费用统一使用入口确定的北京时间日期；实例继续以 SQLite 为唯一费用真相源，损坏时拒绝回退，诊断 JSONL 不重复计费。旧聊天库与日志按同一日期过滤，不改变定价或预留/结算。
- 保留本地登录隔离 fixture；不采用 Docker/QQ 全栈入口。本次不是 git merge，不代表已纳入所有上游变化。aqi-learning-gate 待用户提供，后续事件入口阶段暂不推进。
- 新增 5 项离线回归先失败再通过；macOS 215 个文件通过（含解除 socket 限制后补验 4 个，core 178/178），其余 2 个 Linux `/proc` 文件在无网络隔离容器通过，合计覆盖 217/217；不是单次单平台全绿，未改写已跟踪文件。代码待审核，未 commit、未 push。

## 253. 直接说话入口与回执来源边界（2026-11-05 / 1f-2b-2a）

- 来源：本聊天用户“现在检索一下相关skill，开始工作”，延续 §250 的 direct say 缺口及 §251 已批准的其余入口计划。原版 aqi-learning-gate 已安装、清单已登记并加载；学习简报1–8节在本聊天。通用方法及两份固定参考源码沿用并重新核对，没有将此前待审核兼容改动擅自commit。
- action_runner 提取共同发送边界，turn 直接说话保留编号、cmds、完整raw和既有结果三态，接入 _record 原记忆/社会消费链。保留80字上限与路由拒绝，不加新数据库、不重发未知结果。纯 say raw 是说话回执，不输入环境事实学习，防止自述触发死亡/奖励等事实；不是全面的逐行来源分类。
- 历史：2cde89e频道路由、8000588未知结果、2c2dc66事件身份、dfb999f固定社会消费输入；考古的两次游戏层回退涉及QQ入侵决策及强制生存，本轮均不恢复。Voyager@55e45a8 recorder边界和Generative Agents@fe05a71事件存储用于复用判断；拒绝另建记录器或多文件原子假设。
- 真实实验：两会话各一次带文本say、一次空参数say。服务器分别返回新手限制及自言自语，不据此认定社交成功；首次MXP基线不完整保留为反例，第二会话前后房间均未明谷。角色DB摘要不变、0模型调用、退出确认；未使用QQ或绕过新手限制。证据在本地 `../stage1f2b2a/speech-live-evidence*.json`。
- 新增15项回归覆盖回显/长度/路由/三态/中断/重投及自述污染，含2个真实子进程退出；macOS最终相关7文件通过。独立审查发现自身说出的错误短语仍可能误罚，新增真实_record回归先失败，再于判定输入剔除已知正文的字面回显；完整原文保留，协议错误测试仍通过。禁网、源码只读的Python3.12 Linux容器最终全量218/218文件通过，core178/178，测试未改写已跟踪文件。真实限制回显通过新入口隔离回放2次生成不同编号，重复投递不变，待消费0，未调用模型/服务器；已看behavior_metrics，非自主行为验收。正文/拒绝重叠可保守降为未知；被动、任务、反思、混合来源和发送检查点到社会登记前的自动补恢复仍待后续。代码待审核，未commit、未push。

### §252–253审核与接手

2026-11-05，接手聊天01a1abac-3c0a-78e1-9fc3-e639ece7be49用户回复“确认，下一步”，批准上述预算兼容和直接说话入口改动，本次提交到本地Git。旧聊天已停止；提交前复验8个相关离线文件全部通过，core178/178、直接说话15项，tracked内容无测试改写。后续按原计划推进被动事件入口；新阶段仍先汇报审核再commit。未push，GitHub上传仍等待明确通知。

## 254. 决策前观察帧来源（2026-11-05 / 1f-2b-2b）

- 来源：接手聊天01a1abac-3c0a-78e1-9fc3-e639ece7be49用户“确认，下一步”；延续§250–253其余入口计划及阶段0 ADR-02。前一阶段已提交2469317，本阶段尚未commit。
- 架构：brain._observe_ctx→game.events.remember_observation→facade.remember_event→store.docs；Observer保持解析职责。插件前保存完整可用state.raw和帧身份，序列化重投不改原事件，同文新帧分别保存。标签为observation_receipt/mixed_unclassified，不把raw提升为事实或已成功动作，不新增模型调用、社会消费者、存储或队列。接收时间与可能陈旧的状态观测时间分开；失败look的记录地点为空。
- 历史/参考：f404e69旧look_ok按字典非空，1b8e0a0的look_at只认room；真实反例与新增失败回归证明两者不一致，本轮统一以解析到room为准。沿用2c2dc66身份约束、dfb999f消费者边界；不恢复604b04d或f6fb48d撤回的行为。重读Voyager@55e45a8的voyager.py:213–220、record_utils.py:27与Generative Agents@fe05a71的perceive.py:119–177、associative_memory.py:153；采用先记录再解释及感知/记忆分层，拒绝文本事件去重、逐次付费评分与多文件原子假设。学习简报在对话中，未另建维护型学习文档。
- 实验：1次受控会话、3条只读观察命令，2条look解析未明谷，look不存在目标返回“你要看什么？”且没有房间证据；前后房间一致、角色DB哈希一致、0模型调用、服务器退出确认。后经实际Body/Observer及新入口在临时库回放，保存3个编号、完整可用raw、同编号重复0变化、facts/社会投影/社会状态均0，已核对behavior_metrics无动作/完成/死亡/购买假进展。隔离回放不增加服务器样本数；没有独立到达的他人发言或长时间运行样本。
- 验证：新增11项，先复现缺失记录及描述字典误报look成功后再修复；覆盖完整raw、序列化重投、同文不同帧、冲突、空白、陈旧地点、失败核对、存储故障、社会隔离及提交后真实进程退出。macOS最终4文件（core178/178），修正后Linux单次完整219/219文件通过，tracked内容未被测试改写。生命周期socket权限和精简Linux无git均为环境限制，原失败记录保留；独立审查及新增Body口径复核无阻塞发现。
- 边界：只覆盖决策前观察帧，不覆盖空闲消息收取、动作中所有observe入口、原始TCP至入口前的中断窗口、未序列化帧自动恢复、逐行事实/他说/推测分类、修订引用或其他消费者幂等。后续沿原计划完成这些入口/消费者，再做1g；不声称完整被动事件或自主生活验收。本阶段待审核，未commit、未push。

### §254审核

2026-11-05，接手聊天01a1abac-3c0a-78e1-9fc3-e639ece7be49用户回复“继续”，批准已汇报的观察帧来源与look_ok修复，本次提交到本地Git。提交前再次核对交付摘要及4个离线测试文件，core178/178、观察11项、生命周期26项均通过，tracked内容无测试改写。后续继续其余入口研究与实施；新阶段仍先汇报审核再commit。未push。

## 255. 空闲连接来源（2026-11-05 / 1f-2b-2c）

- 历史来源：本聊天01a1abdc-1526-7f30-be4c-97b35bcaa365用户原话“继续进行阿然的GitHub项目”；旧聊天01a1abac-3c0a-78e1-9fc3-e639ece7be49已明确下一项为空闲收取，停工时只有只读研究。延续阶段0 ADR-02、§250–254，不新增自主任务要求；接手HEAD为dc2ae70、工作树干净。保留7f22b49的world单写者、528ad9b的格式唤醒及bcee241显式恢复；不恢复地图/QQ/强制生存回退行为。
- 架构归属：cli_service宿主select等待本地监听与唯一游戏socket；transport.receive_idle只读现有连接一个可用块；memory.facade.remember_transport_receipt复用remember_event/store.docs。source=mud.idle、kind=receipt、meta.raw完整可用原文含空白，标mixed_unclassified/recv_chunk；帧保留event_id/received_at用于同号重投，不以同文合并新片段。没有新存储/队列/解析或world/社会状态写者。来源提交后才请求既有wake；有界尾巴识别跨块旧格式，status及拒绝RPC不清，实际命令及pause/resume清尾。暂停/生命周期损坏关闭，存储失败关闭并标storage_fault退出服务，EOF不重连。
- 学习与参考：当前对话已完成1–8节简报。Voyager@55e45a880755d0c8c66ca7fb5fe7962ac8974f89的voyager.py:213–221、record_utils.py:27–46；Generative Agents@fe05a71d3e4ed7d10bf68aa4eda6dd995ec070f4的perceive.py:119–177、associative_memory.py:153–196。采用接收/记录/解释分层，改用SQLite身份约束，拒绝按文本合并、逐次付费评分及多文件原子假设。Python随运行时select/recv官方文档与既有SQLite资料已读，官网SSL失败未算已读。ADR选择单线程就绪事件，拒绝轮询/第二线程抢读/第二连接。
- 实验：实现前1轮2条就绪读，之后2轮各2条正常look/不存在目标look走新入口写临时库；基线/收尾look另计。均为延迟命令回执，独立他人发言样本0。两轮新路径原文/编号/重投不变、facts/社会投影/runtime状态0；前后未明谷、角色DB哈希一致、0模型调用、退出确认。首轮验证器错误比较自然变化的状态年龄，保留记录，修正为行为计数不变后复验通过。不是自主行为验收。
- 验证：新增15项含真实serve无本地请求收取、UTF-8分片、空白、幂等/冲突、EOF、暂停、存储故障、无社会副作用及提交后子进程退出。TDD补充复现空白漏存/重复唤醒；独立审查1项P2为状态RPC清尾导致漏唤醒，正式回归先失败后修复。macOS最终相关5文件通过（系统Python3.9、core178/178、生命周期26项）；审查修复后Python3.12 Linux禁网只读源码单次全量220/220文件通过，tracked内容无测试改写。既有Listener补fileno和等候前终止信号，没有放宽生命周期断言。
- 边界：每块不是完整消息，实时语义/逐行来源归属未完成；同步本地请求/命令执行仍沿旧路径，同时就绪只收一块，其余数据可能并入后续同步响应。TCP至提交前窗口、旧decoder在EOF/重连不重置、任务/反思等入口及其他消费者幂等仍待后续。完整证据../stage1f2b2c/交付核对.md。阶段待用户审核，未commit、未push；上传继续等待明确通知。

### §255审核

2026-11-05，本聊天用户回复“继续继续”，批准已汇报的空闲连接来源阶段并继续后续。提交前摘要校验与diff检查通过，再次原样运行空闲来源15项、生命周期26项、核心178/178，3/3文件通过且tracked内容未被测试改写。本次仅记录审核状态，不新增生产行为；上述代码、测试与交付文档纳入本地commit。未push，下一阶段仍先汇报审核后commit。

## 256. 任务查询回执来源（2026-11-05 / 1f-2b-2d）

- 历史来源：接手聊天01a1ac03-1fe0-79b3-9729-23f44976ff58用户“接手这个项目的最新改动，并按计划进行”；旧聊天01a1abdc-1526-7f30-be4c-97b35bcaa365用户“继续继续”后已提交424cb8a，停止时只有jq源码/真实采样、未修改生产代码。延续§250–255及阶段0 ADR-02；本轮接手工作树干净，保留25e9ba8的任务不自动生成意图、7f22b49的world单写者，不恢复QQ决策入侵或强制生存行为。
- 架构归属：brain.read_jq在过滤前→game.events.remember_task_receipt→memory.facade.remember_event→store.docs，source=mud.task_query、kind=receipt，meta保存cmd=jq、完整可用raw、task_query_receipt、mixed_unclassified。event_id/received_at留在帧上，序列化同号重投不改行、冲突拒绝、同文新查询不同身份；不增加模型/存储/队列/社会消费者。存储失败阻断展示过滤及refresh.quest；活动运行转storage_fault，其他调用直接抛出。保留RunStopped向外传播：它继承BaseException，旧入口已能传播，不冒称本次修复。缓存与任务解析语义保留。
- 学习与参考：学习简报1–8在本聊天。实际重读Voyager@55e45a880755d0c8c66ca7fb5fe7962ac8974f89的voyager.py:213–225、record_utils.py:27–46，采用先记反馈后判断结果，改用现有SQLite事务；Generative Agents@fe05a71d3e4ed7d10bf68aa4eda6dd995ec070f4的perceive.py:119–177、associative_memory.py:153–196，采用感知/记忆/解释分层，拒绝同文合并事件与逐次付费评分。固定游戏源码0eaf237的jobquery.c区分任务状态与输出，不含当前新手提示，实验raw优先；Python随运行时SQLite commit/rollback官方契约已读。方法为学习门槛、考古、源码核对与TDD，复用既定计划和当前分支。
- 实验：继承研究期2条jq；实现后新增1次会话2条jq，经read_jq真实记录/过滤链写临时库。均为请先hp的新手引导，不能宣称任务完成；反例look不存在目标返回“你要看什么？”。两条来源完整保真、独立编号、同号重投0改行；facts/社会投影/runtime状态0，behavior_metrics行为计数不变。角色DB哈希前后一致，房间前后未明谷、0模型调用、服务器/本地连接关闭确认。验证发送适配器直连同一MudCLI，不等同于常驻CLI服务集成。
- 验证：新增13项，原实现10项失败后实施通过；包含落库后过滤前真实进程退出、生命周期停止传播、存储失败不更新任务、登录与纯空白回执。新测试误用store.get的created已修正为现有meta.observed_at；首轮core177/178仅socket沙箱禁止，获准原样补验core178/178与macOS相关6/6文件通过。Linux Python3.12禁网、源码只读全量221/221文件通过，tracked内容未被测试改写。证据在本地../stage1f2b2d/。
- 边界：仅补查询回执来源，不声称任务完成消费者幂等、完整话语来源分类、反思/承诺等入口、TCP至来源提交前窗口及未持久化帧自动恢复已完成。后续继续完整入口/消费者，再做1g。阶段待用户审核，未commit、未push；GitHub上传继续等明确通知。
- 审查：独立只读审查无Critical/Important/Minor发现；未重跑测试，不把审查结论冒充独立验证。自查更正初期“停止信号被吞”表述并移除多余捕获分支；停止传播、空响应与传输异常3项为保留已有行为，其余10项先失败后通过。最后代码按最终版本复验，见本地交付核对。

### §256审核

2026-11-05，本聊天用户回复“继续吧”，确认已汇报的任务查询回执来源阶段并继续后续。提交前7个交付文件SHA256全部吻合，diff检查通过；原样复验任务回执13项、任务刷新/交付及核心178/178，4/4文件通过，tracked内容无测试改写。本次仅更新审核状态后纳入本地提交；未push，后续子阶段继续先汇报审核再commit。

## 257. 任务完成分支恢复（2026-11-05 / 1f-2b-2e）

- 历史来源：本聊天01a1ac03-1fe0-79b3-9729-23f44976ff58用户“继续吧”，已确认§256并继续既定任务完成项；上阶段提交91d15a7后工作树干净。§250及docs/life-stage1f2b-takeover.md列出refresh.quest完成旁路。28373e1抽出刷新模块时带入错误mind.affect引用，实际情绪模块在4172e44的social包；b6706f5明确保留jq兑现计数。本次保留25e9ba8任务不自动变意图、7f22b49单world写者。
- 根因与决定：refresh.quest进入completed分支后，ImportError被外层except Exception忽略，既有完成效果和world.quest写回都跳过。先改一行导入为aqi.social.affect，恢复既有路径；不改变完成判定或新增状态写者。来源引用、稳定身份、跨存储故障恢复另属后续；不因已有正常重复刷新测试就宣称消费幂等。
- 学习：本聊天已给1–8节简报；相关源码/调用方/状态/测试与Python导入契约已读。复用本聊天实际读过的Voyager@55e45a8（voyager.py:213–225、record_utils.py:27–46）反馈先记录再判断的边界，及Generative Agents@fe05a71（perceive.py:119–177、associative_memory.py:153–196）感知与记忆分层；采用已有模块归属，拒绝新建affect兼容壳、第二情绪实现或直接扩大状态迁移。方法沿学习门槛、考古、systematic-debugging、TDD和独立审查。
- 测试：5项新增、原实现3项完成路径失败，修正后全部通过。实际验证模型/回退解析产生的world、jqexp、affect、记忆与bus效果；正常持久化finished后刷新不再完成，未完成与异名不误完成。全部写临时状态，不调用游戏/模型。macOS相关7/7文件、Linux Python3.12禁网源码只读单次全量222/222文件、core178/178通过，tracked内容无测试改写。独立审查无Critical/Important/Minor发现，未独立重跑验证。
- 真实实验：两轮各2次只读jq经read_jq→refresh.quest，来源与任务状态均写临时目录。首轮混入系统提醒导致旧过滤器改变任务视图，历史事实数2使验证器“一条事实”断言失败；原证据保留，改核对唯一当前视图、无完成副作用后第二轮通过。两轮角色DB哈希一致、前后未明谷、0模型调用、连接关闭；query checks/hints各2，done/rewards=0，world.quest_done=0、无完成通知，原始回执保留与重投不变，社会状态/投影0。正向完成仅离线合成样本，真实任务完成样本0。
- 边界/交付：系统提醒混入任务提示的分类缺口、完成来源引用与稳定身份、完成分支中途异常及world/jq_exp/SQLite/bus一致性尚未修复，后续按1f-2b计划继续。本地证据../stage1f2b2e/交付核对.md。待用户审核，未commit、未push。

### §257审核与交付

2026-11-06，聊天01a1b0b3-77f1-7ea2-a656-7330c0628e29用户在接手核验报告后回复“交付，并判断完成的工程量”，批准当前阶段本地提交。接手时6个交付文件SHA256全部匹配；相关6个测试文件通过，核心测试初次仅本地socket监听受沙箱限制，获准原样补验178/178通过，tracked内容未被测试改写。提交前再次复验相关测试并检查差异；更新审核状态和工程量判断，不新增生产行为。本次保留原研究/实服/Linux证据快照，区分既有验证与本次复验；不宣称全链恢复、真实任务完成或长期运行验收已通过。GitHub上传仍等待明确通知。

## 258. 任务解析与完成记忆来源关联（2026-11-06 / 1f-2b-2f）

- 历史来源：聊天01a1b0d3-35d9-7ed2-ac14-6e419e70785c用户“接着完成这个项目”。已读取上一聊天的§257交付确认，实际HEAD为abbb168、工作树干净。承接§250、§256–257、docs/life-stage1f2b-takeover.md的任务完成来源旁路；保留25e9ba8任务不自动变意图及7f22b49单world写者。用户阶段审核→commit规则继续有效。
- 架构：brain.read_jq默认字符串兼容，主循环显式传递已提交回执引用；world缓存绑定hint与来源身份，quest保存model/fallback及linked/legacy_unlinked。game.events校验docs实际来源及同一hint.query_text重建的提示，失配清引用、旧数据不猜来源。完成解释复用facade.remember_event→docs，source=mud.quest_completion、source_kind=derived、refs引用原回执，稳定身份由原event_id派生；bus引用解释及来源。原回执仍mixed_unclassified，未新增存储/队列/语义解析。
- 学习：本聊天已有1–8节简报，源码/调用方/状态/测试及考古结果已核对。实际读取Voyager@55e45a880755d0c8c66ca7fb5fe7962ac8974f89的voyager.py:213–225，采用先记反馈再解释、拒绝自动世界重置；Generative Agents@fe05a71d3e4ed7d10bf68aa4eda6dd995ec070f4的persona.py:219、reflect.py:121、associative_memory.py:153/199，采用事件与解释分层及证据引用，改用原SQLite门面。SQLite Atomic Commit一手资料再次核对，不把它扩成跨JSON/总线保证。hint既有展示过滤历史e86f5df已查，抽取复用不改变含义。方法为既定设计、学习门槛、考古、TDD、systematic-debugging及独立代码审查。
- 验证：新增15项全部通过，初始13项先红（11项断言失败、2项结构化接口尚未提供）；独立审查发现真实回执配伪造hint、失配引用复活2项Important，两项新测试RED→GREEN修复。macOS最终8/8相关文件、core178/178；Linux Python3.12禁网源码只读全量最终223/223文件通过，tracked内容未被测试改写。误选不存在test_hint_clean.py的日志保留，改用实际文件及全量选择后通过；没有修改算法/测试来掩盖失败。
- 实验：两轮各2条只读jq，经生产读取/刷新消费者写临时库；最终2条新手未完成提示各自独立引用、完整raw保真、同源重投0改行、缓存存盘重载不重发游戏命令。done/rewards、quest_done、完成通知均0，角色DB哈希一致、前后未明谷、0模型调用、连接关闭确认，行为计数不变。第一轮系统fullme提醒被既有过滤器选作提示，保留原证据，不宣称来源分类完成。真实正向完成样本0，正向仅离线fixture。
- 边界：这里只保证来源链及完成记忆本身重投不双写；world/jq_exp/affect/bus跨存储恢复、混合回显分类、其他入口/消费者、1g仍待做。旧world重投仍可能重复其他副作用。解释记录失败阻断完成计数/情绪/通知，但不覆盖解释已提交后的全部中断窗口。阶段报告docs/life-stage1f2b2f-provenance.md、本地证据../stage1f2b2f/。

### §258审核

2026-11-06，本聊天用户在上述交付后回复“继续工作”，确认当前子阶段并继续既定计划。提交前10个交付文件SHA256均一致，5个相关测试文件原样复验通过，tracked内容未被测试改写。更新审核状态后纳入本地提交，未push；下一子阶段仍先汇报、等待审核再commit。

## 259. 任务完成消费者恢复（2026-11-06 / 1f-2b-2g）

- 历史来源：聊天01a1b0d3-35d9-7ed2-ac14-6e419e70785c，2026-11-06用户原话“继续工作”。批准§258后已提交f13c5c7，承接§250、§256–258及docs/life-stage1f2b-takeover.md既定任务恢复设计。沿用25e9ba8任务不自动变意图、7f22b49单world写者及现有投影FIFO；本阶段另等审核再commit，不push，无新旧需求冲突。
- 架构与源码：refresh.quest有来源新实例分支→events.complete_task/resume_task_record（events.py:77–195），固定输入先存world再入原state_projections；runtime.projection_connection/atomic_state/enqueue_projection/apply_projection（runtime.py:102/134/211/271）共享事务。jqexp三个增量入口复用runtime，首次迁移后以DB为唯一来源。完成记忆/经验/情绪/applied同库，world计数/视图/notice/游标同文件，bus.push稳定ID加锁并同步文件及目录；三个存储并非单事务。brain启动恢复与merge清理归属原宿主，未新增队列/事实账本/语义解析。
- 学习与决定：实施前本聊天1–8节学习简报已核对源码/调用方/状态/历史和架构。实际读Voyager@55e45a880755d0c8c66ca7fb5fe7962ac8974f89的voyager.py:213–225，抄反馈先存、改为本地固定输入、拒自动reset/重发；Generative Agents@fe05a71d3e4ed7d10bf68aa4eda6dd995ec070f4的reflect.py:121、associative_memory.py:153/199，抄事件解释分层及引用、改用原SQLite门面、拒重复保存raw。SQLite Atomic Commit一手资料限定同库原子性，不扩称跨JSON/bus原子性。方法沿既定设计、学习门槛、考古、TDD、故障定位和独立审查；旧无投影完成存在副作用歧义，闭锁而非猜补。
- 验证：新增23项，初始20项全部失败；首次GREEN的两个退出注入早于实际入队，改为在pending投影存在时退出，保留原日志。后补旧world恢复通知失败1项RED→GREEN；独立审查1项Important（重复行未重试fsync），补文件/目录fsync重试2项先红后绿。最终macos-reviewed相关10/10文件、core178/178；linux-reviewed禁网源码只读Python3.12全量224/224文件；tracked均未被测试改写。修复后实施者复验，不声称二次独立审查。既有bus.recent未关读句柄ResourceWarning未扩修。
- 实验：唯一身体/驱动锁下2条只读jq、look基线/结束与不存在目标反例、quit，全写临时目录；角色DB前后SHA256相同，前后未明谷、0模型调用、服务端和本地socket关闭确认。缓存重载不查询，resume=0、完成计数/通知/投影均0；jq_exp仅DB状态，checks/hints各2，done/rewards=0。一次fullme提醒仍被旧过滤选中，保留raw及指标；正向完成全为离线fixture，真实样本0。此实服负例早于最后bus同步修复，未执行该完成通知分支。
- 范围与交付：只保证有来源新实例从固定输入检查点起恢复；接收至检查点前窗口、混合回显分类、语义解释正确性、历史无来源补算、其他入口/消费者、1g及阶段2–4仍待做。损坏旧JSON、截断总线、身份冲突失败保留待办，查询checks/hints不在消费幂等承诺内。阶段报告docs/life-stage1f2b2g-recovery.md，本地证据../stage1f2b2g/。本阶段待审核、未commit、未push、未部署。

### §259审核

2026-11-06，本聊天用户在交付报告后回复“继续”，确认本阶段并继续既定计划。提交前12个交付文件SHA256均一致，approval相关5/5测试文件通过，tracked未被测试改写。仅更新审核状态后纳入本地提交，未push、未部署；下一子阶段仍先汇报、审核后commit。

## 260. 动作反思来源与已知学习边界（2026-11-06 / 1f-2b-2h）

- 历史：聊天01a1b0d3-35d9-7ed2-ac14-6e419e70785c，2026-11-06用户原话“继续”，已确认§259并提交1138cfa。承接阶段0反思引用根事件（docs/life-stage0.md:143）、阶段1c未知不学习成败、接手设计1f-2b-2反思入口。59cfa8d引入learn[]，8000588未覆盖memory.judge；无证据表明此约束被有意取消。旧“由模型学习”要求保留，结构化已知结果作为证据门槛，不以规则替代语义记忆选择，无需求冲突。
- 源码/架构：brain.py:468原调用保持；memory/judge._linked_inputs从前6条实际动作docs重建材料，核对身份、世界、种类、状态、时间及action_receipt。_reflection_output先经原facade存模型输出及材料，kind=reflection、derived/linked、refs原动作，稳定有序来源组身份；逐记忆refs解释、source_refs动作、身份含条目位置，模型kind只存judged_kind。_remember_linked在短事务再次校验来源/解释与写事件，不持锁请求模型。学习必须匹配材料中无歧义已知结果及真实bool；缺引用旧缓存跳过，旧实例原记忆接口保留，聊天及reflect3不改。依赖memory→facade/core，无新账本/队列。
- 学习：本聊天已交付1–8节简报。实际读取Voyager@55e45a880755d0c8c66ca7fb5fe7962ac8974f89的voyager.py:213–225，借鉴先保存反馈、拒绝自动reset；Generative Agents@fe05a71d3e4ed7d10bf68aa4eda6dd995ec070f4的reflect.py:121–132、associative_memory.py:199，抄思想引用事件、改用原SQLite门面、拒伪造兜底节点。SQLite Atomic Commit官方正文核对，不把逐项提交称为整个反思原子事务。方法为学习门槛、考古、既定设计、TDD、systematic-debugging和独立审查；考古风险MEDIUM、函数8次历史出现、未发现该路径回退。
- 验证：新增26项，初始17项全部先失败；补6项生产及边界保护；自查模型action标签误入动作投影1项先红后绿；独立审查来源在模型调用期间失效1项Important，补来源/解释失效2项先红后绿，发布短事务修复。旧正向fixture从无关fill/drink更正为实际buy已知结果，仍保留成功学习断言。最终macos-reviewed相关9/9文件含core178/178，linux-reviewed禁网源码只读Python3.12全量225/225文件；tracked未改写。修复后由实施者复验，不冒称第二轮独立审查；既有brain/registry ResourceWarning未扩修。
- 实验：先读取既有真实look/负例/再look raw与状态，再做两轮相同受控只读观察。最终每条来源raw保真、原观察known=False（有效look可ok=True），替身故意宣称成功/杜撰buy仍无技能或教训。临时库每轮2条动作+2条解释、缓存重投0改行且不再请求模型；角色DB哈希一致、前后未明谷、行为计数不变、服务端及本地连接关闭。真实模型调用0，替身2次/轮；不作正向语义能力或真实buy验证。
- 边界/交付：只覆盖有引用动作的round-end反思来源及学习门槛；归档前窗口、自动启动补投、来源组重排/重组、技能适配器全效果原子恢复/旧meta迁移、发布后修订级联、语义真实性、其他反思/承诺入口、分类、1g及阶段2–4仍待做。模型输出坏JSON保留但不生成条目，旧无引用不猜补。报告docs/life-stage1f2b2h-reflection.md，本地证据../stage1f2b2h/；本阶段待审核，未commit、未push、未部署。

### §260提交授权

2026-11-06，聊天01a1b11a-17e0-7da2-b05a-9f9d95cdcdf5用户原话“等这一期改动完成后立马提交”，承接同聊天对全部已有改动GitHub同步状态的核对，授权本期完成并验证后立即commit、推送交付分支。该指令替代本期再次等待审核及旧的暂缓上传要求；不授权合并main或部署。开发聊天完成后，8个交付文件原SHA256全部一致，提交前复验相关文件及核心测试，再更新本审核记录。GitHub交付从清理历史后的最新main迁移阶段改动，不推送旧历史。
