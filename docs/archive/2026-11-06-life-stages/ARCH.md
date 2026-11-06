> 2026-11-06 阶段交付快照，已冻结、不再维护。文中进度、提交/推送状态、行号和验证数字均是本地交付时的记录；后续状态以 Git 和 GitHub 为准。
> 来源：本地 `mud/ARCH.md`，版本 `569d132cb564c1cea0c163f86e50ea9d56352150`。

# 阿栖的机制契约

目标：同一件事只有一个真相源；每一层只做一件事；所有链路首尾相接。

## 1. 分层与职责

| 层 | 模块 | 只负责 | 真相源 |
|---|---|---|---|
| 身体 | session / parse / state | 把游戏回显变成状态 | `world.last_state` |
| 世界记忆 | worldmap / explore | 房间、出口、NPC、物品、店货 | `map.json` |
| 记忆 | store / memories / knowledge / skills / lessons | 事件、事实、知识、技能、教训 | `store.db` |
| 行为记忆 | recipes / behavior / ops | 通用步骤、前置条件、实例化 | `store.recipes` + `behavior_seqs` |
| 需求 | drives / readiness / survival | 从状态推导需求 | 推导值，不落盘 |
| 情绪 | affect | 评价后更新情绪 | `affect.json` |
| 意图 | intentions | 她认下的目标 | `intentions.json` |
| 执行 | plan | 当前选中链的执行 | `world.plan` |
| 决策 | stage_retrieve / utility / mind | 候选、打分、最终选择 | `world.candidates` |
| 学习 | brain._record / reflect3 | 把结果写回上面各层 | 写入方 |

**规则：推导值不落盘；落盘值只有一个写入方；候选必须带 `need / goal / plan_steps`。**

## 2. 主循环

```
observe → parse → state
  → refresh（读 jq / 任务 / 配方 / 导航 / 意图）
  → decide
       plan 有效        → 直接执行下一步
       生存/整备触发    → supply routine
       否则             → 候选 → 效用 → 软随机 → LLM
  → act（只发当前状态允许的命令）
  → record（事件 / 技能 / 行为 / 情绪 / 意图进度）
  → reflect（夜间：人格 / 配方 / 索引）
```

## 3. 意图 → 行为 → 记忆

```
intention (目标)
  → behavior.lookup(goal, state, world)   查前置条件匹配的通用步骤
  → ops.instantiate(...)                  用当前地图/背包落地
  → plan.set(steps)                       承诺执行
  → plan 执行                             不逐步重决策
  → 成功：behavior.record(goal, steps, pre)
  → 意图 touch/complete
```

## 4. 关键不变量

1. 地点真相：`last_state.location`；地图只记录“走过/见过”。
2. 补给真相：`water_here` / `food_here`，不再有 `supply_here`。
3. 意图真相：`intentions`，`autonomy` 只提供视图。
4. 行为记忆：`behavior/recipes`；候选不得直接塞具体旧命令。
5. 外部提示：`quest`（jq）只进候选，不自动变意图。
6. 计划：只在选定路线后建立；路断/濒死/超时才重新考虑。
7. 学习：只有成功且可复现的序列才编译配方；带前置条件。
8. QQ：做法由规则选，语言只负责措辞；限流按轮计。

## 5. 已知缺口

- ops 对水/睡的实例化只覆盖一部分（买水、买吃的、客栈睡觉）。
- 做法落地归因仍粗（有人接话即算）。
- 群上下文仍有 `group_memory` / `qq_mind` / `ambient` 三处。
- 店货记忆不会在离店后用于比价。
- 没有统一注意力调度器；游戏与 QQ 各自决定。

## 6. 离线回归的环境边界（AQI-LIFE-20261102）

预算日期与假凭据由测试 fixture 提供，不读取执行日或真实游戏账号来决定测试结果。
预算用量和费用接口均可显式传入 fixture 日期；`total(now=None)` 在入口固定一次北京时间日期，
向各用量和费用查询传递同一时刻。新实例继续只读 SQLite 费用账本，JSONL 不参与汇总。
登录恢复测试的凭据文件读取由 transport 模块级替身接管；传输继续使用原测试的模拟方法。
登录测试不改变运行职责。预算固定时钟兼容整合见 `docs/life-upstream-compatibility.md`；
不改变定价、预留/结算写入或预算门禁。

## 7. 情绪读回契约（AQI-LIFE-20261102 / 1b）

affect 继续通过 runtime 的 affect.json 保存八个情绪数值、ts 和 why。
`_load` 同时恢复 BASE 与 SYS，缺字段沿用默认值；效价不会在下一次读取时复位。
utility 消费保存的效价作为评分输入，原六维半衰期不变；效价/唤醒的时间衰减、
事件幂等与评价入口合并仍待后续实现，不新增第二套情绪状态。

## 8. 动作学习的证据边界（AQI-LIFE-20261102 / 1c）

result.learning_results 在原结果层按命令位置/名称检查已返回的证据，缺行或错位投影为未知。
brain 将同一份逐条结果传给事件记忆、学习、上下文与进度；turn_ok 仍只代表没有已知失败。
整段成功在本轮局部计算；行为序列与整目标完成要求全部确认，身体满足与承诺匹配只用确认成功的命令。
未知不奖励、不惩罚，失败教训使用各自回显；总线和日志保留未知状态。
旧无 results 接口仅作兼容，生产入口总是显式传入结果列表。事件编号、幂等与双评价入口仍待处理。

## 9. 新实例资源归属（AQI-LIFE-20261102 / 1d）

paths 继续负责路径解析；可选 AQI_INSTANCE 派生独立 data/runtime/config，并验证资源不越界。
主链客户端/服务端共用 CLI_SOCK；driver、身体锁、凭据、模型配置、预算日志与反思都使用实例路径。
默认不设实例标识时保留旧部署，显式 AQI_RUNTIME 覆盖临时文件默认值。
bootstrap --instance 仅创建空角色与无密钥模板，不复制旧记忆、关系、地图和技能，不部署 QQ。
进程识别按 AQI_INSTANCE 过滤；新实例拒绝旧全局调度与 watchdog。实例目录不是操作系统安全沙箱。
# 2026-11-03 模型配置接口补充

AQI-LIFE-20261102：`core/llmcfg` 仍为唯一模型入口。实例 model.json 可配置 Chat Completions 地址、环境密钥、日常/深思模型；reflect3 使用 deep profile。每次调用重读配置，旧 provider_sources 兼容，usage 增加请求模型/提供方。新实例默认禁用付费调用。没有新增决策器或预算账本；价格/硬限额尚待原阶段1后续实现。详见 `docs/life-model-interface.md`。

## 10. 普通低价模型的成品约束（2026-11-04）

用户新增成品要求：普通模型可稳定生活且成本低。程序承担事实、持久化、调度、命令检查、恢复和预算；模型承担事件意义与自主选择。按需提供相关上下文，合并评价/决策，有界修复，短计划逐步检查；不以规则脚本取代人格语义。强模型兜底不得成为基础运行前提。至少两种普通低价模型分别通过行为及稳定性验收，同时统计有效活动量与费用。详细职责、指标及未实现边界见 `docs/life-low-cost-architecture.md`；本节为架构目标，不是已实现能力。

## 11. 新实例逐调用费用真相源（2026-11-04 / 1e-1）

`budget.py`负责同一store.db内budget_meta/budget_calls的事务写入；`llmcfg`网前reserve、回执settle、未知mark_unknown，每个重试独立占额。新实例费用读取SQLite，token_usage.jsonl降为诊断，不能双计；旧实例继续原日志/AstrBot分账。BEGIN IMMEDIATE在检查额度与插入预留间互斥，纳元整数计费，价格/输入上界固定在预留快照。缺库/表/价格闭锁，不自动建空账；bootstrap显式初始化，新旧费用迁移需核对。

北京完整日期、跨日未决占用、跨日回执风险保护；违规用量记实际费用并fault。cli_brain新实例preflight失败不启动；purpose=finish只保留接口，完整的回合保存/断开/收缩生命周期留1e-2。详见 `docs/life-stage1e-budget.md`。

## 12. 受控实例的停止与恢复（2026-11-04 / 1e-2）

presence提供RunStopped与受控执行上下文，信号穿过业务Exception降级；cli_brain唯一持租约并写lifecycle，brain仍唯一写world。动作发出前/回显收到/判定完成分别存检查点，未知不补成功。费用仍读budget同库账本；finishing仅围绕已选动作与本轮记录，下一轮/非必要反思走普通门禁。

cli_service新实例启动不连游戏；status只查状态，resume/pause及普通命令均按现有租约鉴权，resume另查配置费用；服务重启无内存运行token，禁止普通send自动登录。disconnect_once只退出现有连接，不论服务器是否接受都关闭TCP。cli_brain分别记录原因、存档是否成功与断开确认，恢复不自动清预算、不重发未知动作；损坏world闭锁，旧地点回填不能当恢复成功。完整事件幂等/常驻失联检测留后续阶段，详见docs/life-stage1e-lifecycle.md。

## 13. 事件身份与记忆写入（2026-11-05 / 1f-1）

action_runner发送前分配UUID，并复用presence/world检查点保存；events沿用结果中的编号和时间，经facade写入同一docs表。store负责(world,event_id)唯一约束、迁移、同身份内容核验；不新增事件库。类型化remember_event没有编号即新经历，重投必须显式保留编号；相同编号不touch、不复活、不改变重要性，内容冲突报错。完整raw在动作结果与记忆meta保留，get/recall/export提供身份。

旧行NULL编号保留，普通facts等去重不变；旧通用put无编号路径仍兼容，不能混称全链幂等。world检查点与docs不是跨文件事务；情绪/关系/目标更新、全量日志、被动事件和自动补投仍由1f-2处理。阶段边界和验证见docs/life-stage1f-identity.md。

## 14. 新实例社会状态事务（2026-11-05 / 1f-2a）

runtime仍为情绪/人物关系/最近评价的统一接口，新实例将affect/people/last_appraisal首次严格迁入同一store.db/runtime_state，之后不再读取或双写旧JSON；旧实例文件行为不变。state_projections保存待应用变化，state_projection_sources约束消费者与来源docs的唯一归属，不另建游戏事实库。短事务内写状态和applied，回放只解释已保存操作，固定持久化时间、按队列顺序应用；存在pending时普通社会状态写拒绝。

game.events负责动作来源→变化入队→社会状态应用，runtime不导入game/social；brain在新实例loop前恢复。基础动作评价、上下文评价/关系、affect_react插件和死亡情绪已接入；行为语义未重写，评价合并另属阶段2。源事件提交到变化入队的窗口、其他事件入口、目标/技能/world/总线仍未完成，不得重跑整个_record。原始JSON迁移后仅是旧快照，备份需包含完整store.db。详见docs/life-stage1f-state-projection.md。

## 15. 动作来源与固定社会输入（2026-11-05 / 1f-2b-1）

新实例_record在反馈学习改变意图前调用events.remember_social_action，冻结基础评价、死亡、已启用affect_react和上下文/关系输入及消费者名单。经facade/store的共享连接，把docs来源和state_projections任务放在一个SQLite提交中；解释器支持旧version=1操作及新version=2固定输入，复用既有模块的纯计算，不读当前目标/身体、不调用模型/游戏。state与applied仍在原runtime事务内写入，没有第二套事件库。

提交前将固定输入保存到既有world.social_record_pending检查点；brain.main先补交该记录再顺序恢复。数据库已提交而world尚未清理时，以稳定来源/消费者编号跳过已处理项。world是待完成活动快照，成功后删除，不与数据库宣称跨文件事务。固定输入的相关性/意外值/身体数值取动作记录开始时；旧待处理队列兼容。后来启用插件不能改变旧事件消费者名单。回退前必须处理version=2队列或恢复完整数据库/world备份。

四条动作社会路径的来源到登记窗口已修复；direct say、被动事件、独立任务/反思等入口及其他状态仍待后续，历史缺失评价输入不猜补。cli_brain既有预算/模型准入保持原样。详见docs/life-stage1f2b-source-recovery.md。

## 直接说话的动作来源（AQI-LIFE-20261102 / 1f-2b-2a）

turn 的直接 say 复用 action_runner.send_recorded：路由允许后，先存事件编号与 prepared
检查点，再发送并保留完整 received 回显；沿 result.judge 的既有三态判定，不新增社交成功推断。
判定输入排除已知发送正文的精确字面回显，避免自述错误短语制造失败教训；正文与拒绝文本
重叠时可能保守降为未知。原文不变，不声称识别所有服务器改写/分行回显格式。
原 80 字文本上限及无需额外身体观察的行为保留。批量命令共用同一发送边界。
cmds、turn_results、raw 交给既有 brain._record → events → facade/store 记忆与消费链。
纯 say 回合的 raw 只作为动作回执，不能输入死亡、奖励、商店等环境事实学习；完整 raw
仍存事件，last_out 保留展示摘录。该边界不处理混合动作批次中的逐行说话分类。
不增加状态库或队列。准备/收到阶段的检查点可保留未知结果，但本次不新增自动重发或
自动重建所有未登记消费者的能力；社会消费已登记后的恢复沿用原机制。
被动事件、任务完成、反思、修订与其他消费者仍待后续，不能宣称1f整体完成。

## 决策前观察帧来源（AQI-LIFE-20261102 / 1f-2b-2b）

brain._observe_ctx收到状态后、核对断线恢复及调用on_observe之前，调用既有game.events的
remember_observation。Observer仍负责解析/回填，不直接写记忆。frame内的observation_event_id、
observation_received_at用于序列化重投；observation_memory_id指向同一docs事件行。
来源为mud.observation，kind为observation，meta保存完整state.raw及新鲜性标记；text允许
存储层归一化空白，meta.raw不截断。上游Body已有的清洗/捕获行为未改变。
这是混合来源未分类的接收证据，不是已确认的环境事实，也不调用动作判定、社会投影或模型。
look_ok与look_at统一以实际解析到room为准；失败时meta.loc为空，Observer仍可为状态视图
回填旧地点。帧接收时间不沿用可能陈旧的observed_at。空白回显不制造事件。
记忆仍以docs为唯一真相源：同编号同内容重投不改行，冲突拒绝；新帧同文分别保存。
记录失败在活动生命周期内转storage_fault并停止，插件不继续。提交后的证据可重投；没有
声明TCP接收至此入口无丢失窗口、未序列化帧自动恢复，或插件副作用与记忆提交原子。
本轮不接空闲主动收取，不覆盖动作中所有observe调用，不实现逐行说话/事实/推测分类。

## 空闲连接来源（AQI-LIFE-20261102 / 1f-2b-2c）

cli_service作为唯一身体宿主，在同步命令之间用select等待本地监听socket与现有MUD连接。
每次游戏就绪最多读一个8192字节块；MudCLI.receive_idle复用原增量解码/清洗，不等prompt、
不发送、不重连，且不把空闲回显留在命令buf中。此方法仅供该单线程宿主在命令之间调用。
宿主通过memory.facade.remember_transport_receipt→remember_event→store.docs保存来源。
source=mud.idle、kind=receipt，meta包含完整可用raw、transport_receipt、mixed_unclassified、
recv_chunk；即使纯空白片段也保留，只有空读取不建事件。event_id和received_at留在帧内，
同编号重投不改原行、冲突拒绝、同文新片段分别保存。没有增加记忆库、状态队列或解析器。
提交后才请求既有wake；有界尾巴识别跨片段的旧格式，不重复匹配已经完全位于旧尾巴的词。
纯status及拒绝请求保留尾巴，实际发送命令、显式pause/resume切断尾巴；不改变原唤醒节流。
实例只有running且已resume的连接可收取；暂停或生命周期损坏先关闭，存储失败关闭身体并
标storage_fault、退出服务，不吞掉错误反复空转。EOF只关闭现有连接，不能自动重连。
此入口不解析或更新world、任务、情绪、关系；persisted=False仍表示不投影游戏状态。
一块不是一条完整话语：同步RPC及命令执行期间仍沿原同步路径；同时就绪时处理一块后
接受本地请求，剩余游戏数据可能进入后续命令响应。原始网络至提交前中断、完整话语来源
分类、其他消费者幂等仍未解决；原_decoder在EOF/重连时未重置的既有缺口也未在此修改。

## 任务查询回执来源（AQI-LIFE-20261102 / 1f-2b-2d）

brain.read_jq在send_wait返回后、登录提示判断/频道过滤/hint.clean之前，把完整可用raw
交给game.events.remember_task_receipt，复用memory.facade.remember_event→store.docs。
source=mud.task_query、kind=receipt，meta包含cmd=jq、task_query_receipt、
mixed_unclassified和未截断raw。每次新查询生成独立身份及received_at；同一帧序列化重投
不改原行，冲突拒绝。非空的纯空白回执也保存，空响应/传输异常不伪造收到的证据。
停止信号向外传播；来源存储失败在活动运行中变为storage_fault，其他调用者直接获知异常，
都不继续过滤或refresh.quest更新。保留原展示过滤、缓存及任务解析行为；入口本身不写
任务完成、意图、事实或社会状态。refresh.quest消费者的幂等与来源引用仍在后续范围。
新入口不增模型调用、队列、连接或第二份事件存储。保存的是传输层已解码可用回执，
不保证原始TCP字节保真，也不覆盖收到回显至提交前窗口或未持久化帧的自动恢复。

## 任务完成刷新职责修复（AQI-LIFE-20261102 / 1f-2b-2e）

refresh.quest完成分支统一引用实际情绪模块aqi.social.affect，修复错误的mind.affect导入。
原quest.completed判定及消费者顺序保留：清除复命标记、jqexp兑现计数、world计数/通知、
情绪、情景记忆、bus，再写回当前quest。此修复使原分支可达，不增加模块或状态写入方。
正常保存finished状态后再次刷新不会再次完成；在分支执行中途发生故障时的跨world、
jq_exp文件、SQLite和bus一致性，以及完成事件的来源身份/引用，仍须后续单独接入。

## 任务解析与完成记忆来源（AQI-LIFE-20261102 / 1f-2b-2f）

brain._refresh显式获取read_jq(with_receipt=True)的紧凑回执引用，默认字符串接口保留。
完整raw仍只在docs；world.jq_receipt将展示hint与memory_id/event_id/received_at绑定。
game.events.task_receipt_source校验实际来源类型/身份/状态/时间，并通过同一
mind.hint.query_text从持久化raw核验展示文字。失配缓存清除引用，旧缓存不猜补。
任务视图保存model/fallback与linked/legacy_unlinked，原完成判定不变。
完成解释由events.remember_task_completion→facade→docs持久化，稳定编号派生于
原回执身份，refs引用原查询、source_kind=derived；原回执仍mixed_unclassified。
解释存储失败以storage_fault中止，先于完成计数/情绪/通知；bus引用解释及原回执。
不新增存储或队列，不声称world/jq_exp/affect/bus跨存储恢复。旧world重复消费仍可
重复其他副作用；这里只保证完成记忆不双写。改变展示过滤规则时须核对旧缓存兼容，
不能无声把已有绑定解释成新的提示。

## 任务完成消费者恢复（AQI-LIFE-20261102 / 1f-2b-2g）

新实例且完成解释有查询来源时，refresh.quest→events.complete_task先保存固定输入到
world.quest_record_pending，再复用state_projections。指定任务消费者可引用真实任务查询
回执；其余消费者来源约束保留。任务解释沿用首次已登记的固定输入，不在恢复中重算。
完成记忆、jq_exp.done、两项情绪增量、applied在原SQLite事务共同提交；jq_exp首次迁移
后只读写DB。其他runtime文件仍各自保存，旧实例/无来源缓存保留旧完成路径。
resume_task_record按原FIFO恢复DB投影，再将quest、quest_done、notice和游标同文件保存。
补world之前持久化待办，bus确认后才清除；brain启动接入，并禁止merge复活已清理字段。
bus.once采用稳定完成身份、线程/文件锁、内容冲突检查、文件及目录fsync；同ID重试也
同步，失败保留待办。通知refs指完成记忆、source_refs指原查询，不成为另一份事实。
不新增账本/队列，不把world/bus称为SQLite事务。保证从固定输入已保存开始；无投影的
旧完成记忆、损坏输入或截断总线显式闭锁。接收前窗口、分类及其他消费者继续待做。

## 动作反思来源与学习边界（AQI-LIFE-20261102 / 1f-2b-2h）

brain原round-end→memory.judge.reflect_turn不另接入口。新实例从前6条有引用的原动作
docs重建材料，旧缺引用缓存跳过；不信world缓存文字、不扫描同文猜来源。模型输出先由
facade记入同一docs，source=llm.judge.output、kind=reflection、meta=derived/linked及
refs原动作，身份由有序来源组派生。相同来源重试沿用原输出，坏JSON保留但不生成条目。
逐条记忆refs指解释、source_refs指动作，kind统一reflection、模型标签存judged_kind，
防止带编号的模型action记忆误入原始动作消费者。发布输出/记忆的短事务内再次核验来源
及解释有效，检查与该事件写入同连接；模型调用在事务外。故障显式storage_fault。
known优先于ok；learn只接受实际可见命令的无歧义已知结果及真实布尔works，旧接口也受
该门槛约束。技能/教训仍由原适配器写，不迁移旧meta、不保证所有副作用原子恢复。
复用memory→facade→core，不新建队列/存储；聊天及reflect3不改。归档前窗口、自动启动
补投、来源组变化、发布后的级联撤销及语义真实性不在本阶段保证内。
