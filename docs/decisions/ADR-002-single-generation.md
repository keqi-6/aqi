# ADR-002：只留一套实现，目录即边界

- **状态**：已采纳
- **日期**：2026-11-12
- **来源**：用户 2026-11-12 原话「暂时先不启动服务，进行冷修复，把代码里面显而易见的混乱进行归整」「最终我们需要的是一个绝对干净的目录，而不是当前多版本、多模块混杂的局面」。执行摘要见 `README.md` 的路线表与目录表。
- **取代**：[ADR-001](ADR-001-cli-first.md) 第 2 条（`v2/` 冻结保留）——冻结不足以止血，目录还在就会再被当成选项。
- **部分被取代**：[ADR-003](ADR-003-merge-aqi2-into-aqi.md)（2026-11-13）取消了本 ADR 的**目录不变量**（下方第 30–39 行）：`mud/aqi2/` 已并入 `mud/aqi/`，能力边界改由模块职责承担。本 ADR 的四条约束（一代一套 / 不长得判断层 / 历史进 git / 删代码连带删测试）仍然有效，第 2 条的范围从“目录”收窄为“`cli_*` 模块”。

## 背景

ADR-001 定了「`aqi2` 是 CLI 身体，不是第二套内核」，但只把 `v2/` 冻结、没有删除。结果是同一份能力在仓库里同时存在多代实现：

| 位置 | 是什么 | 谁在用 |
|---|---|---|
| `mud/aqi/` | 能力库（在用） | 生产主链 |
| `mud/aqi2/` 的 8 个模块 | CLI 身体：连接 / 回放 / 观察 | 生产主链 |
| `mud/aqi2/` 的另外 18 个模块 | 第二套 `app/body/mind/loop/persist/context/ask/...` | **没人用**，只被自己的测试测 |
| `v2/` | 独立重写 | 没人用 |
| `legacy/`、`mud/legacy/`、`mud/archive/` | 三代历史与一次性迁移脚本 | 没人用（一处死常量已随本次删除） |

代价不是“多几个文件”：任何一次讨论都要重新确认“以哪套为准”，2026-10-31 的目标架构文档写过同样的删除清单（§9）却从未执行，10-27、10-28、11-06 各做过一次清理，之后 566 个提交里又长出 26 个清理类提交。**清理没有机制，就会周期性重来。**

## 选项

- **A**：全删重写。已由 ADR-001 否决（成本过高，且会把可用资产一起重做）。
- **B**：冻结保留，只标注“不要用”。这是现状，一年内已被证明会反复被当成选项、反复误工。
- **C**：只留一条活链；已被否决的生成物与生产不可达层直接删除，并在规则里写死“不许再并存”。

## 决定

选 **C**。目录不变量：

```
mud/aqi/        能力库：core / body / transport / world / memory / mind / game / social
mud/aqi2/       只做“怎么和世界说话”：cli_service / transport / cli / cli_body / cli_brain / catalog / observe
mud/            宿主与入口：brain、daemon、svc、keepalive、budget、consolidate…
mud/plugins/    游戏侧插件（只扩展行为，不拥有世界事实）
plugins/        AstrBot 插件；patches/ 第三方补丁
scripts/ tools/ configs/ docker/ docs/ skills/
```

四条约束（后续评审以此为准）：

1. **一代一套。** 同一份能力只允许一处实现。第二套 `body/mind/memory/loop/persist` 不得以“实验”“原型”“下一代”名义留在仓库里；要验证就在分支/临时目录，合回来前删掉旧的那套。
2. **`aqi2` 不得长出判断层。** 它只连接、发送、framing、raw → Observation。`app/loop/mind/persist/context/ask` 这类模块出现即违规，评审直接驳回。
3. **历史进 git，不进工作树。** 退役实现由 `git log`/`git show` 提供；工作树里不保留 `legacy/`、`archive/`、`v2/` 这类并行目录。要留证据就写进 commit message 或 ADR。
4. **删代码要连带删它的测试。** 只测死代码的测试是噪声，会让“测试全绿”失去意义。

## 后果

- 本次删除 60 个跟踪文件 / 5193 行：`v2/`(8)、`legacy/`(11)、`mud/legacy/`(7)、`mud/archive/`(15)、`mud/core/`(1)、`aqi2` 18 个不可达模块（1360 行）及其 15 个只测它们的测试。
- 能力无损失，有实验与静态证据：`v2/parse.py` 的“Frame 保留 raw”已由 `mud/aqi2/observe/model.py` 的 `Observation.raw` 承接；`aqi2/persist._merge_last_state` 从不运行，`inventory_counts` 的真实路径在 `mud/aqi/game/observer.py`，生产 `mud/world.json` 里 `last_state.inventory_counts` 有实值。
- 数据无损失：`mud/archive/*.jsonl` 的内容早已迁入 `data/store.db`（facts 68→263、events 213→1378、notes 182→283）。
- 代价：测试从 225 文件降到 210 文件；覆盖广度不变（删掉的 210 个仍是原先那批生产模块），但“测试数量”这个数字变小了——这是对的，数字不该由死代码撑。
- 回滚：`git revert` 单次提交即可；本 ADR 与删除在同一分支上，回滚同时复原目录与文档。
