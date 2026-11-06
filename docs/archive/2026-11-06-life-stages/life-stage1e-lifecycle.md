> 2026-11-06 阶段交付快照，已冻结、不再维护。文中进度、提交/推送状态、行号和验证数字均是本地交付时的记录；后续状态以 Git 和 GitHub 为准。
> 来源：本地 `docs/life-stage1e-lifecycle.md`，版本 `569d132cb564c1cea0c163f86e50ea9d56352150`。

# 阶段1e-2：预算暂停、保存与身体断开

日期2026-11-04，基线aa37ca3，来源AQI-LIFE-20261102。用户已提交1e-1后要求“继续”，授权本子阶段；不自动commit。

## 改动前学习简报

来源：原方案预算达到上限保存状态并断开游戏，未知命令不自动重发；最新普通低价模型要求由程序承担可靠性；计划life-progress.md的1e-2五项验收。历史`2e25cb9`区分预算暂停与故障，`2be68ea`引入原子状态写，`7f22b49`规定world唯一写者，`aa37ca3`完成费用预留。已阅读台账§243–246与TAKEOVER历史快照，不冒称取得其他会话原件。

调用链/扩展点（修改前）：`cli_brain.run:80`持driver租约但只有批次前门禁；`brain.main:409`运行回合，`_record:256`最后才保存；`action_runner.run_commands:56`先发送再judge，预算在judge处耗尽会遗失当前局部回显；`llmcfg.chat:72`集中模型入口，业务层大量except Exception会吞掉BudgetError；`cli_service.serve:129`持唯一物理连接，启动即连并在send时自动重连；`CLIClient.send:15`和Body._act_locked把错误降级为普通结果；`presence.py`已负责运行状态与原子写；`runtime.py`是world写入门面。

两个参考项目实际源码：Voyager@55e45a880755d0c8c66ca7fb5fe7962ac8974f89，voyager/env/bridge.py的step/reset/close/pause（105/130/164/175），借鉴宿主与环境生命周期分离、控制接口检查响应，拒绝模拟世界pause和自动重启/重放对真实MUD直接适用。Generative Agents@fe05a71d3e4ed7d10bf68aa4eda6dd995ec070f4，reverie/backend_server/reverie.py:155–185保存整体进度及persona，借鉴显式存档边界，改为同一world增量检查点，拒绝复制另一套存档和用“文件存在”代表已断线。

规范：[Python官方asyncio.exceptions文档](https://docs.python.org/3/library/asyncio-exceptions.html)的CancelledError使用BaseException避免被业务Exception处理吞掉；本项目同步链采用专门的RunStopped控制信号，只在新实例受控回合上下文启用，最外层必须捕获并清理，不使用它表示一般错误。SQLite费用账本不变；runtime/presence原子写补flush/fsync保证已确认检查点。专项技能缺口同阶段0，lean-ctx CLI继续使用。

## 架构决议与范围

- 不建第二个调度器：扩展既有presence记录宿主生命周期，cli_brain唯一驱动者写状态；费用是否可用仍来自budget账本。生命周期JSON只记录运行/暂停原因、存档和连接清理结果，不复制费用余额或角色事实。
- 新实例身体服务启动时不自动登录；显式resume控制需当前driver token、有效生命周期状态和预算。pause由服务在已有连接上最多发一次quit，然后无论游戏是否允许退出都关闭TCP；不得为了退出重连。status不发送游戏命令，暂停后普通look也不能重新登录。旧实例接口兼容。
- 只在执行当前已经选择的短动作列表以及本轮记录时进入finish作用域；不可由普通调用随意绕过收缩规则。每条命令和付费调用仍检查硬限额。到收缩线后不开始下一轮、不做非必要轮末反思。
- world在发命令前保存未知的待发送记录，收到raw后和得到判定后更新检查点；未发/已尝试/回显已收到分别标注，不能把无判定视作成功。停止或恢复时清除待执行的短计划，保留长期意图与已有事件，不自动重播上轮_record；完整事件幂等仍属1f。
- 预算不足、费用账本故障、模型故障、身体断线、服务不可用和存档失败分别记录。保存失败仍尽力断开，不谎报已保存；清理未获确认时不谎报身体已离线。正常批次结束也退出身体。跨日不自动覆盖暂停，显式--resume仍须重新检查费用和配置。
- 本阶段处理受控批次与正常异常退出；SIGKILL/机器断电时不能发送清理RPC，下次启动检测未完成状态并禁止自动重放。服务重启不自动连接。常驻事件接收、失联驱动者的即时检测与完整状态统计归后续调度阶段，不能声称已有实时守护。

## 验证计划与真实实验假设

离线：临时runtime/SQLite、假HTTP/假游戏；覆盖停止信号穿透旧降级捕获、判定前中断保存raw为未知、硬限额不发下一动作、收缩只执行已选短列表、存档失败仍断开、两次pause只发一次quit、断线绝不重连退出、服务重启保持断开、鉴权拒绝、暂停后不重连、--resume重查预算与不重发旧计划、原因分类。必要时用真实Unix socket验证控制协议；不调用付费API或读写真实角色库作为测试fixture。

受控真实实验：仅用独立已注册账号登录、look后调用一次disconnect，预期正常quit/或明确TCP关闭；第二次disconnect不发命令不重连。记录前后连接状态和服务器回显，不移动、不交易、不战斗，不调用模型。该实验验证实际断开语义；预算/崩溃组合仍以离线回放验证，不假称完成长期运行验收。

## 交付结果（2026-11-04，待审核，未commit）

已接入原主链，不另建调度器或费用账本：

| 责任 | 实现位置（本次交付） |
|---|---|
| 停止信号、执行上下文、存档检查点、当前活动收尾范围 | `mud/aqi/core/presence.py:15` / `:85` |
| 租约持有、显式恢复、终止原因、断开确认与退出码 | `mud/aqi2/cli_brain.py:79` |
| 服务启动不连游戏、控制协议鉴权、命令前费用门禁 | `mud/aqi2/cli_service.py:110` / `:161` |
| 判定前保留raw和未知结果、已判定结果立即检查点 | `mud/aqi/game/action_runner.py:57` |
| 新实例重启清短计划、先观察再决策、异常收尾保存 | `mud/brain.py:171` / `:418` / `:461` |
| 仅在现有连接退出一次，始终关闭TCP | `mud/aqi2/transport.py:241` |
| 严格读取world；原子写后同步文件和目录 | `mud/aqi/core/runtime.py:50` / `:61` |

费用真相源仍为store.db；lifecycle.json仅保存宿主状态。world.json中的transport_pending、last_command_results与interrupted_activity是现有事实的检查点/中断快照，不写作新经历。新实例读坏world不会覆盖为空角色；观察器回填旧地点不能通过恢复门禁。

### 可复查的离线演示

`test_budget_stop_after_raw_saves_before_disconnect`使用临时SQLite与原费用门禁：

1. 已选短列表为`drink hulu`、`north`，先发第一条并取得raw。
2. 在观察后的测试边界模拟费用达到上限；接着原llmcfg网关尝试判定，被真实账本门禁拒绝，没有HTTP请求。
3. 保存第一条为known=false、ok=false，保留raw；不发north。
4. 断开控制RPC收到时，测试读取已经落盘的world，证明保存发生在断开之前。
5. 最终状态paused/budget_paused，saved=true；显式恢复仍不重置费用。测试费用仅在临时库，未写真实角色账本。

另有真实本地Unix socket集成：服务启动离线，status不触发游戏；租约持有者resume后才能look；连续两次pause只发一次quit，暂停后look返回resume_required且不重连。游戏传输为替身，控制客户端与服务循环是真实实现。

### 验证结果

- macOS Python 3.12.14：18/18相关测试文件通过，日志`work/stage1e2-final/`；核心178/178、预算27/27、实例隔离10/10。
- 现有Linux Python 3.12.15容器：相同18/18文件通过，日志`work/stage1e2-linux/`。镜像固定sha256:a6e34c598f2467ed0e9a8d349809fcd8b5c603269512df273a0bb1784edc11b1；禁网、仓库只读、没有真实凭据挂载。
- 补充恢复观察门禁后，两环境各5/5定向文件通过：`work/stage1e2-reconcile/`、`work/stage1e2-linux-reconcile/`。
- 最后故障退出码修正，两环境各4/4定向文件通过：`work/stage1e2-exit-code/`、`work/stage1e2-linux-exit-code/`。最终生命周期回归26/26；不是全量CI报告。
- 第一次受沙箱限制的本地socket失败单列，不冒充产品失败；新测试自身的预算fixture与socket替身已修正。原预算门禁测试改为断言budget_fault及失败退出码4，同时加强“不启动brain、不resume、仍尝试pause”的断言。

### 真实游戏受控实验

2026-11-04 21:12（北京时间），独立账号aqixiran/阿栖然，样本量1次新连接：

| 步骤 | 真实结果 |
|---|---|
| 登录、完成文字协商、look | 已登录；房间“未明谷” |
| 第一次disconnect_once | quit_attempted=true、server_closed=true、socket_closed=true、无错误 |
| 第二次disconnect_once | quit_attempted=false、新发命令0、仍断开 |
| 模型调用 | 0；未填密钥/价格，未开启付费自主循环 |

原始脱敏回显、前后连接状态、命令序列、behavior_metrics前后快照在独立实例`outputs/aqi-new/runtime/disconnect-verification.json`，不随代码提交。实验脚本为工作区`work/verify_aqi_disconnect.py`，复用MudCLI并先取得驱动/身体锁。未移动、交易或战斗。behavior_metrics没有新增自主行动、意图或记忆样本，不能用于声称生活能力已通过。第二次调用是“已离线不重连”的反例；服务器拒绝quit、存档失败与服务不可用等组合用离线注入验证，未人为让真实角色陷入战斗。

### 使用与剩余边界

原环境变量仍按实例配置；运行身体服务后，`python -m aqi2.cli_brain --steps 1`执行有限批次。被暂停/失败/上次异常中断时，只有显式`--resume`才尝试恢复；它仍先核验模型配置、价格、账本与费用。无密钥/价格时不得启用自主循环。只读查询在Python中调用`aqi2.cli.control("status")`，不登录游戏。

返回码0表示批次完成且断开获确认；2为驱动占用；3为正常暂停；4为故障或断开未确认。预算原因和save_error/cleanup/lifecycle_error分别保存，存档失败不会被混算成正常休息或成功暂停。保存/清理本身失败时保留最近成功的快照，明确记录未确认；不保证硬件故障时能够成功写盘。

本阶段解决受控批次生命周期。SIGKILL/断电不能发退出RPC；下一次启动会保留中断状态并要求显式恢复，但本阶段没有常驻失联检测，不能保证杀死驱动后身体立即退出。完整事件幂等、崩溃中间的跨模块一次更新、全事件历史、目标与关系连续性尚未实现；不重复重放旧_record不能替代阶段1f。真实付费模型、低价模型对比、2小时/24小时/7天验收均未开始。下一子阶段为1f稳定事件与重放，仍先审核commit再推进。
