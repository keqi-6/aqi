> 2026-11-06 阶段交付快照，已冻结、不再维护。文中进度、提交/推送状态、行号和验证数字均是本地交付时的记录；后续状态以 Git 和 GitHub 为准。
> 来源：本地 `docs/life-stage1f2b-takeover.md`，版本 `569d132cb564c1cea0c163f86e50ea9d56352150`。

# 阿栖接手与1f-2b恢复缺口审计

日期：2026-11-05（北京时间）。需求：AQI-LIFE-20261102。
状态：本轮接手、故障复现和实施拆分已完成；用户已回复“commit”批准提交本阶段文档。**没有实施1f-2b修复**。

## 接手基线

- 仓库：https://github.com/keqi-6/aqi
- 本地：/Users/male/Documents/Codex/2026-11-02/jia/work/aqi
- 分支：codex/life-stage0；基线：1903803bd73894e1615656fc4b4a0d5a20c62aaf。
- 接手时工作树干净，上次中断没有留下代码修改。最近三个提交为1903803、2c2dc66、bcee241。
- GitHub只读查询确认默认分支main，当前没有开放PR。未fetch，未比较最新远端提交图，不能据此保证本地已包含全部远端变化。
- 本阶段文档已获用户授权，纳入本次commit；未push、部署或启动付费模型。

历史来源：聊天01a1a6dc-9fc2-7021-b69e-0c96f402d5cb，2026-11-05 13:38用户原话“继续进行”，当时工作明确为1f-2b；本聊天2026-11-05再次要求“接手对GitHub上的项目的工作并继续”。既有依据为docs/life-stage0.md:162的ADR-02、mud/REQUIREMENTS_LEDGER.md第248–249节及docs/life-progress.md。1903803已实现入队后的恢复，报告明确留下入队前窗口；没有将已验收的1f-2a重新当作未完成。当前阶段审核规则继续有效，取代更早台账中“一鼓作气”的工作节奏。

## 架构、真相源与缺口

主链仍是cli_brain → brain → turn/action_runner → _record → events/facade/store。只复用这条链；v2不参与。

| 位置（基线行号） | 实际职责和缺口 |
|---|---|
| mud/aqi/game/action_runner.py:59 | 发命令前生成编号；prepared/received/judged检查点保留结果。world是活动检查点，不是可替代完整事件消费登记的队列 |
| mud/brain.py:264、:313 | _record先调用remember_results提交动作记忆，然后继续基础评价、学习、上下文等副作用；中断可能只留下事实 |
| mud/aqi/game/events.py:22、:86 | project_social也先remember_results，再find/enqueue，再replay；两个提交之间没有持久的消费任务 |
| mud/aqi/core/store.py:74 | docs保存动作事实和完整raw；事件身份去重；不记录该事件应交给哪些社会消费者 |
| mud/aqi/core/runtime.py:179、:223 | 队列落盘和状态应用分两个事务；状态与applied原子更新正确，但只能恢复已经入队的变化 |
| mud/brain.py:474 | 启动扫描pending projections；保留中断活动供核对并清短计划，不会把未入队事实补成社会变化 |
| mud/aqi/mind/appraise.py:10、:16 | 评价相关性读取当前intentions.current()；恢复时重算可能改变评价 |
| mud/aqi/game/context_learning.py:109–144 | 评价还依赖预测、身体、驱动和任务状态；不能只凭动作raw重建原来的数值 |

依赖方向：game依赖memory/core/social；social依赖runtime；runtime依赖store/paths。事务和消费登记放在现有存储/运行态层，解释社会变化留game层，不让存储反向调用游戏、插件或模型。沿用阶段0已披露的mind.info/navigation函数内循环，不声称本轮证明了全仓无环。

事实真相源是docs；affect/people/last_appraisal由runtime写同库runtime_state；state_projections和state_projection_sources是派生工作的持久记录。后续输入快照应引用来源编号，不能再造一份事件事实库。

## 故障实验

实验前假设：来源已保存、队列未插入时退出，重启扫描找不到工作；入队后退出则能恢复且不重复。使用真实子进程os._exit和新进程恢复，不用sleep或轮询。

样本：1条合成已知成功结果，以及上一阶段2026-11-05 12:41采集的2条真实look回显。后两条保持known=False；本轮只在临时库回放既有脱敏回显，没有重新登录游戏。每个样本在3个边界中断，共9个场景；它们是确定性故障定位，不能当作9次真实游戏实验。

| 中断边界 | 样本数 | 中断后事实/待处理数 | 首次恢复 | 再次恢复 | 分类 |
|---|---:|---|---|---|---|
| enqueue调用前 | 3 | 各1条事实、0项待处理 | 各0 | 各0 | 缺口复现，来源存在但消费任务丢失 |
| 入队后、应用前 | 3 | 各1条事实、1项待处理 | 各1 | 各0 | 已有1f-2a恢复有效 |
| 状态应用提交后 | 3 | 各1条事实、0项待处理，1项已处理 | 各0 | 各0 | 无重复消费 |

合成成功对照：入队前中断后没有affect状态；入队后恢复得到play=0.23、seeking=0.37；再次恢复状态完全相同。真实look在可恢复场景中只完成消费标记，没有凭空增加情绪。

评价输入对照：相同“找水”事件、相同world/动作，仅将模拟当前目标从“找水”改为“练剑”，相关性从1.0变成0.0，情绪变化从play +0.08 / seeking +0.05变为空。因此“扫描旧事件并用当前目标重新评价”不能作为保持原评价的恢复方案。

原真实证据SHA256：acff9ae38070bdda17fe817c1e19c9ad7f07bce4ee603481be3cbdc87a69282a。
本轮脚本：当前聊天work/probe_recovery_gap.py；结果：work/recovery-gap-evidence.json。每个场景记录退出码、数据库前后状态、首次/再次恢复数。原始raw继续保留在上阶段证据文件，不复制账号资料到仓库。
本轮游戏调用0、模型调用0；未读取或修改真实角色DB。未产生新的行为指标样本，也未重新测量线上behavior_metrics，不能声称完成真实行为验收。

## 测试基线

Python 3.12.14，macOS。每个文件使用隔离data/runtime，嵌入禁用。

- test_state_projection.py：21项通过。
- test_event_identity.py：17项通过。
- test_unknown_learning.py：19项通过。
- test_core.py：首次177/178，唯一失败为沙箱禁止测试本地socket；获准原样复验后178/178。
- 故障探针9个场景和目标漂移对照按预期完成。

这是4个相关测试文件的本机接手基线，不是全量CI、Linux复验或长期运行验收。测试通过不代表已修复本报告复现的缺口，因为原21项投影测试主要从入队后开始。

## 两个参考项目与规范

已重新读取实际源码，固定版本未变：

1. Voyager@55e45a880755d0c8c66ca7fb5fe7962ac8974f89，voyager/utils/record_utils.py:27的record与:50的resume。其编排/环境/记录职责分离、按保存的事件顺序恢复统计可借鉴；阿栖保留已有身体与心智分层。改为稳定编号和同库消费登记，不照搬文件名时间排序及文件保存作为跨状态原子保证。
2. Generative Agents@fe05a71d3e4ed7d10bf68aa4eda6dd995ec070f4，persona/memory_structures/associative_memory.py:115–153。借鉴Persona持有记忆、认知模块消费记忆以及event/thought区分；沿用阿栖facade和来源编号。拒绝照搬nodes/kw_strength/embeddings分文件保存作为本项目恢复机制。
3. SQLite官方Atomic Commit文档：https://www.sqlite.org/atomiccommit.html。读取前阶段保存的官方页面正文，确认“单一事务全部发生或全部不发生”。不把多个连接独立commit或数据库提交加world JSON写入解释为一个原子操作。

已使用github、lean-ctx、self-improvement。ctx MCP本轮没有暴露，使用lean-ctx CLI。aqi-learning-gate等专项技能本机缺口与阶段0记录一致，未声称已安装；没有因近似名称自行安装未知来源。当前完成的是接手研究，不宣布所有后续行为实现门槛已满足。

## ADR与后续实施拆分

**选择方向**：在现有store/runtime边界保存来源及可恢复的消费工作，复用现有队列、唯一约束和解释器。消费输入必须包含生成原评价所需的固定上下文或已计算变化，并绑定来源/消费者版本。细化实现时先定义事件时刻与评价时刻的语义，防止把“固定输入”偷偷变成更改原评价时序。

不选择以下捷径：重跑整个_record；仅扫描docs猜测该给谁消费；只移动一个commit却遗漏其余消费者；恢复时发命令、调模型或读取当前目标补造原评价。单纯把facts和即时计算放进一个大事务，也不能自动解决计算失败时保留已发生事实的问题，必须规定失败后怎样保留和补做工作。

| 后续子阶段 | 具体落点与通过条件 |
|---|---|
| 1f-2b-1 来源与四条社会消费者恢复 | 审计_record首次写入、基础评价、死亡、插件、上下文评价的顺序；来源落盘时一并登记可恢复工作；保存必需输入，已有数据不猜补；覆盖来源写入/登记/计算/应用每个中断点和重复组冲突 |
| 1f-2b-2 其余事件入口与来源分类 | direct say、被动事件、任务完成、反思/承诺等逐项接入；事实/他人说法/推测与修订引用明确，不能把“有编号”当作全链已验收 |
| 1f-2b-3 其余消费者及1g联合验收 | 目标/技能/world/总线分别核验幂等与状态所有权；结合预算、重启、断线核对、实例隔离验收；恢复不自动重发未知交易/攻击 |

具体旁路：turn.py:80的direct say直接send且返回空结果；refresh.py:210任务完成发bus；progress.py:4更新意图/承诺；growth.note除社会状态还有world/记忆/bus。这些是已定位的待覆盖路径，本轮未声称完成全仓入口穷举。

下一实现阶段验收须新增未入队故障测试、固定输入漂移测试、进程中断/并发/旧数据兼容测试，并补充受控实测和行为指标。已有事件缺少原输入时要明确标记不可重建，不能静默重算；错误、编号冲突、重复消费、事实损失任一出现即停止验收并保留证据。

## 本轮交付与审核

本轮新增这份接手审计，更新进度索引；不改生产代码、配置或测试。原实现未修复，当前位置仍为1f-2b，不能进入1g联合验收。

用户在本聊天回复“commit”，批准提交此接手与诊断子阶段。审计报告、进度索引与台账纳入本次commit；提交号可用git log -1 -- docs/life-stage1f2b-takeover.md查询。下一步为上表首项实现；上传GitHub仍另行处理。
