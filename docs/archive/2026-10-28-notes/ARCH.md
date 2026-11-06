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
