> 2026-11-06 阶段交付快照，已冻结、不再维护。文中进度、提交/推送状态、行号和验证数字均是本地交付时的记录；后续状态以 Git 和 GitHub 为准。
> 来源：本地 `docs/life-upstream-compatibility.md`，版本 `569d132cb564c1cea0c163f86e50ea9d56352150`。

# 本地上游兼容整合（2026-11-05）

## 来源和边界

本聊天 `01a1ab16-25df-7b30-adf0-7fff1c401a55`，2026-11-05 用户原话：
“审核通过，下一步”；随后“先补齐原版专项技能，再改代码”，
再指示“你先完成别的部分，我稍后会给你这个skill”。
原版通用技能已安装校验，`aqi-learning-gate` 待用户提供；本次先完成兼容项，
不宣称已通过该自定义 skill，不推进后续事件入口阶段。
用户“先只保存在本地，上传时再说”持续有效；本阶段待审核后才能 commit。

审核更新：2026-11-05，接手聊天01a1abac-3c0a-78e1-9fc3-e639ece7be49用户“确认，下一步”，批准本阶段和直接说话入口改动提交到本地Git；未push。

本地起点 `dfb999fdfea8540cdfcd2e05d7e61064e4a1d60e`。
上游参考 `ba204932f83bda75979b9443fcb172270a19ea2e`，公共基点
`3801f4ae04e41f7cc6ea882193d0c18ce21783a7`。
上游文件由 GitHub API 获取并逐 blob 校验；不是 git fetch 得到的提交历史，
本次是选择性兼容改造，不是 merge，不修改或伪造远端跟踪引用。
证据在仓库外 `../stage0-compatibility/manifest.json`、`upstream.patch`。

## M0：架构与历史

- 归属宿主预算层，复用 `mud/budget.py:195` 的 `ledger_summary` 和
  `:308` 的 `ledger_usage`；调用者 `mud/aqi2/cli_brain.py:19、55、79`
  分别展示、检查预算和控制实例生命周期。
- 唯一付费入口 `mud/aqi/core/llmcfg.py:71、94、102` 预留后请求，再结算。
  实例 `store.db` 是费用真相源，`llmcfg` 通过 budget 写入；total/门禁读取。
  JSONL 仅为实例诊断，旧模式保留 token/DSH 日志和只读 provider_stats 查询。
  无新增层、数据库、派生状态或反向依赖；扩展点为已有可选 `now` 参数。
- 历史：上游 `a7647842600935078f0c20f00b4f6a50776633aa` 增加 total 的时钟参数；
  本地 `d188dc3` 已固定日期/凭据 fixture，`aa37ca3` 与台账 §246 要求实例隔离账本，
  `bcee241` 与 §247 负责预算暂停。检查 total 历史未见预算回退；
  archaeology 的 mud 全局回退提示指向路径规划，不据此回退预算设计。
- 冲突：直接采用上游 total 会丢失实例账本；仅给费用传 now 会混用两个日期。
  因此保留本地实例分支，把同一时刻贯穿用量、费用和旧聊天库日界。
  本地登录恢复的 transport 凭据替身符合实例路由；不采用上游直接写源码目录假凭据。

## 参考源码与 ADR

已读 Voyager `55e45a880755d0c8c66ca7fb5fe7962ac8974f89`：
`voyager/voyager.py:165、203` 编排环境与 agent，
`voyager/utils/record_utils.py:27、48` 分离记录与恢复。
架构采用边界内复用，代码层改为预算查询注入时刻；拒绝引入另一套环境/记录器。

已读 generative_agents `fe05a71d3e4ed7d10bf68aa4eda6dd995ec070f4`：
`reverie/backend_server/persona/persona.py:185` 传递回合时刻，
`memory_structures/associative_memory.py:112、153` 分离存储和事件时间。
架构采用显式时间传递，代码层改用北京时间账期；拒绝复制记忆落盘格式做费用账本。

SQLite 官方 [Atomic Commit](https://sqlite.org/atomiccommit.html) §1 说明事务的全有或全无。
本次不改事务协议；指定日期只是查询条件，不能清除未决责任或放宽预留门禁。

ADR：total 入口只取一次当前时刻；外部带时区时刻先转换为北京时间。
用量仍按账本调用所属日，费用仍按已结算实际金额；旧日志仍逐次按调用时刻计价。
不把这些只读统计宣称为并发一致性快照，也不改变旧 `%m-%d` 日志缺少年份的限制。
Docker/QQ 全栈入口不适合本轮 MUD 优先范围，暂不整合。

## 实验和验证

假设：UTC 10-30 16:00 对应北京时间 10-31 00:00；各来源用量与费用应同时选择 10-31，
provider_stats 的前一秒、次日零点应排除。临时 SQLite 和 JSONL 作为 raw fixture，
预期游戏 1000 输入、聊天 6000、DSH 3000，总费用 0.01057 元。
另以实例两日已结算记录、污染诊断日志、损坏账本验证日期一致及拒绝回退。
3 项旧模式 + 2 项实例新增测试先失败，再通过；无真实状态、账号或模型请求。
首次实例 fixture 错把 UTC 替换到约定返回北京时间的内部 `_now`，改正测试时钟，
保留对外查询传入 UTC 的边界检查，没有修改预留写入协议来迁就测试。

本次无游戏命令/语义改动，不启动真实游戏实验，不将历史 look 样本当作本次验收。
验证脚本与逐文件原始日志保存在 `../stage0-compatibility/`，最终结果见本阶段汇报。

全量执行 217 个文件：macOS 沙箱内通过 211 个，4 个本机 socket 权限失败项在
允许临时 socket 后全部通过（含 core 178/178）；2 个依赖 `/proc` 的 watchdog 文件在
已有 Python 3.12 Linux 镜像中通过。容器禁用网络，源码只读，运行数据置于临时目录。
这是跨环境补验后覆盖 217/217，不是单次单平台全绿；所有测试阶段均未改写已跟踪文件。
明细见 `compatibility-results-{full,sockets,linux}.json` 与 `compatibility-summary.json`。
独立只读代码审查未发现本轮新增可操作问题；审查记录为
`../stage0-compatibility/compatibility-review.md`。阶段待用户审核，尚未 commit 或 push。

2026-11-05 后续补记：原版 aqi-learning-gate 已由用户补齐，已加载并用于下一子阶段。
上述缺失状态保留为本阶段交付时的历史记录，不代表当前仍缺失；兼容改动仍未获commit批准。
