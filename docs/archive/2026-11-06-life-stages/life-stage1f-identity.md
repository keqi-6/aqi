> 2026-11-06 阶段交付快照，已冻结、不再维护。文中进度、提交/推送状态、行号和验证数字均是本地交付时的记录；后续状态以 Git 和 GitHub 为准。
> 来源：本地 `docs/life-stage1f-identity.md`，版本 `569d132cb564c1cea0c163f86e50ea9d56352150`。

# 1f-1：稳定事件身份与记忆幂等

需求：AQI-LIFE-20261102。基线：`bcee241`。日期：2026-11-05。
状态：已实现并验证，待用户审核后 commit；1f 整体仍未完成。

## 行为变化

过去，store.put按命名空间和文本去重，两次独立的同文经历会合并。现在，类型化remember_event每次新经历生成独立编号；显式重复投递同一编号返回原记录，不更新访问时间/重要性、不复活已作废记忆。同编号携带不同内容、来源或显式时间时拒绝写入。

动作执行前生成event_id和时间，复用1e-2的world检查点保存。编号随回显、判定结果、逐条记忆传递；回显在动作结果与情景记忆中完整保留，检索和JSONL导出提供事件编号。未知结果即使误带ok=True，记忆仍标记未知且ok=False。

事件仍在现有store.db/docs，没有增加另一份事件库。数据库以(world,event_id)唯一索引和事务约束重投；实例仍由独立数据库隔离。旧行编号保持NULL，不伪造历史身份；facts/intentions等保持原去重。旧通用facade.put('events',...)无编号调用保留兼容，不能声称所有历史入口已幂等。

## 学习、来源与架构

当前聊天01a1a6dc-9fc2-7021-b69e-0c96f402d5cb用户回复“通过”，批准1e-2。已先提交bcee241，再推进既有计划1f。需求来源是旧聊天01a19b8f-faae-7f90-9a40-187075a96c57的AQI-LIFE-20261102方案；阶段0§2记录原话及计划授权，ADR-02明确要求“同一事件重放一条、不同事件同文分别保存”。本轮重读旧聊天2026-11-04用户的“commit，顺便把计划写出来让我看看做到哪一步来”及普通低价模型稳定生活要求。

历史核对：361bc53收敛记忆写入facade；39d0bb4修复逐命令地点；8000588补未知结果学习边界；bcee241提供暂停检查点。本次保留这些边界，不恢复旧强制行为、不导入旧角色经历。

入口链：cli_brain → brain._run_loop → turn.take → action_runner.run_commands → brain._record → events.remember_results → facade.remember_action → store.put。发送前/收回显后检查点归presence/world；记忆归docs；情绪与关系仍有runtime文件写者。core.store只依赖core.paths等底层库，不反向导入game/mind/social；facade依赖store；game依赖facade/presence，没有新增反向依赖。既有全仓循环分析见阶段0§3.3，本轮不声称重做全仓环扫描。

当前代码定位：

- mud/aqi/core/store.py:32：迁移与唯一索引；:73：身份与内容事务；:250、:309：读取与导出。
- mud/aqi/memory/facade.py:113：类型化事件身份；:128：未知与完整回显；:179：检索编号。
- mud/aqi/game/action_runner.py:59：发送前编号、检查点及完整raw。
- mud/aqi/game/events.py:22：沿用结果身份，受控存储错误转storage_fault，穿透旧业务异常降级。
- mud/brain.py:312：现有记忆调用方；恢复仍保留证据、清短计划、先观察，没有新增自动重投。
- mud/aqi2/tests/test_event_identity.py：17项专项验证；既有memory/loc/unknown/lifecycle/budget/isolation/core测试回归。

参考源码与取舍：

| 固定源码版本 | 架构与代码层取舍 |
|---|---|
| Generative Agents fe05a71d3e4ed7d10bf68aa4eda6dd995ec070f4，persona/memory_structures/associative_memory.py:153、199 | Persona→认知模块→关联记忆；借鉴独立事件/思想及引用，拒绝内存节点数量作为持久身份。阿栖复用SQLite唯一约束。此参考代码不提供本项目的崩溃事务保证。 |
| Voyager 55e45a880755d0c8c66ca7fb5fe7962ac8974f89，voyager/voyager.py:203、218、353 | 编排器→环境反馈→记录/critic→技能；借鉴反馈与评价分层，拒绝失败时恢复物品或重新执行游戏动作。重投只写记忆，不能调用发送器。 |

已核对SQLite官方[UNIQUE constraints](https://www.sqlite.org/lang_createtable.html#unique_constraints)：唯一组合由数据库执行，NULL允许并存，旧无编号行因此可保留。事务只覆盖SQLite写入，不涵盖world JSON、网络或其他状态文件。

方法：沿用github、lean-ctx CLI、源码/历史/实验核对，使用self-improvement记录工具和测试错误。ctx MCP及aqi-learning-gate/superpowers/codebase-analysis/code-archaeologist/SDD专项技能仍不可用，已核查个人与插件目录；不冒充已加载，不安装近似包。此缺口延续阶段0记录。

## ADR与边界

选择扩展docs与现有facade，不新增平行日志库。生产者发送前分配身份，消费者不得用文本散列当身份。没有编号的类型化调用意味着新经历；重投必须保留首次编号。显式不同时间属于身份冲突；没有显式时间的重投沿用首次时间。

1f拆为1f-1身份/记忆写入和1f-2状态投影/恢复，因为_record在记忆写入前已有学习副作用，runtime JSON与SQLite也没有跨文件事务。仅加编号不可能让全部消费者自动获得原子性。

## 验证

- macOS Python 3.12.14：13个相关文件通过。首批10文件中6文件直接通过；3个socket相关文件受沙箱限制，允许本地socket后与专项测试共4文件通过；另补3个动作/确认/状态文件。
- Linux Python 3.12.15：禁网、只读仓库的现有容器中10文件通过，另补2个确认/状态文件，共12文件；未把macOS额外的action_runner复验计入Linux。
- 新增17项全部通过；核心178/178，生命周期26项、预算27项、实例隔离10项通过。
- 专项覆盖：同文不同事件、无编号新事件、重投不touch/不复活、身份冲突、world/隐私边界、8线程并发首次开库与重投、旧schema迁移、facts兼容、完整raw/检索/导出、JSON保存后重投、提交前失败回滚、提交后确认丢失、存储故障停止、发送前身份、收回显后中断、无效身份及旧meta编号兼容。
- 首次专项失败为JSON重读时tuple转list的测试比较问题，预期按JSON规范归一化后通过；没有删断言或修改真实数据。runner按现存文件筛选，以上按实际执行数报告。

原始日志在旧工作区work/stage1f1-tests、stage1f1-verified、stage1f1-actions、stage1f1-linux、stage1f1-linux-actions。这是针对性回归，不是全量CI。

### 真实观察与隔离重投

预先假设：两次look各有事件身份；存档后在新进程各重投两次，记忆仍为两条且内容不变，重投不产生游戏命令。

2026-11-05 09:19北京时间开始，独立角色阿栖然，取得driver/body锁后登录、2次look、正常退出。两条作为观察回显处理，known=False，不当作行动成功奖励；这不是交易/战斗样本。随后使用临时数据库与新进程调用现有记忆入口重投。

| 观测 | 结果 |
|---|---|
| 原始观察 | 2条，各有独立编号和完整回显 |
| 首次写入/重投后行数 | 2 / 2 |
| 新进程重复投递 | 全行内容保持不变 |
| 重投产生游戏命令 | 0 |
| 实际角色数据库SHA256前后 | 相同 |
| 付费模型调用 | 0 |
| 连接结束状态 | 正常退出、socket关闭 |

原始脱敏回显、命令序列、前后连接状态和behavior_metrics快照在本聊天work/event-receipts-evidence.json（0600），不提交；脚本work/verify_event_receipts.py。本次没有自主活动样本，指标不能证明生活能力。重复投递是反例；内容冲突、故障、未知和并发用离线测试，未制造真实游戏损失。

## 未完成与下一步

1. 没有全量事件日志、自动补投、跨情绪/关系/目标事务，也未保证所有状态更新都晚于事件入库；仍沿用1e-2保留证据、清短计划、先观察。
2. 编号贯通run_commands与类型化记忆；直接say、被动事件、总线和旧通用put入口需在1f-2审计。同编号重新判定不同结果目前会报冲突，有来源的修订事件尚待实现。
3. 目前只标明action_receipt，不自动分类raw中的“他人说法/推测”；不能把收到的话全部当作世界事实。
4. 旧行保留NULL身份，不能恢复历史上已被文本去重丢失的经历；完整raw的容量/保留策略待长期实测。
5. 1f-2应完成持久事件→带消费编号的原子状态投影、处理中崩溃重放与修订契约，再进入1g联合验收。两种低价模型及2小时/24小时/7天验收仍未开始。

1f-1未commit、未push，按用户子阶段流程等待审核。
