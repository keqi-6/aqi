# 回顾：做过什么、用上了什么、哪些重复

## 1. 当前真实在用的

| 层 | 在用的 | 证据 |
|---|---|---|
| 感知 | body/parse、state、worldmap、affordance | 游戏回显、房间、动作 |
| 需求 | drives、needs、readiness、survival、satiety | 效用与整备 |
| 评价 | appraise、affect | 动作后的情绪/记忆重要性 |
| 目标 | intentions、commitments、objectives(新24h)、quest | 意图/承诺/任务 |
| 执行 | plan、behavior/recipes/ops、habits | 路线、配方、习惯 |
| 信息 | info、belief、npc_ask、understand | 缺口、置信、问话、语义 |
| 记忆 | store、memories、knowledge、index、hygiene | 事件/事实/索引/清理 |
| 社会 | people、qq_mind、chat_memory、chat_summary、commitments、mindreading、practices | QQ 记忆与做法 |
| 注意 | workspace、attention、selfstate、inner | 焦点 |

## 2. 已经变成"摆设"或重复的

- **objectives / intentions / commitments / tasks 四套目标**：职责重叠，旧 objectives 10 条污染注意力；本轮已把旧目标全部收掉，新目标只保留 24h，但根上应合并。
- **group_memory / qq_mind / ambient / chat_summary 四套群上下文**：各写各的，容易互相矛盾。
- **store 与 runtime JSON 双份**：`skills.json`/`intents.json` 已无写入方，已归档到 `archive/`。
- **recipes 只有 2 条、lessons 只有 1 条、behavior_seqs 4 条**：机制建了，但经验积累很少，说明"学到的东西没被用起来"。
- **tasks 运行时 0 条**：外部任务通道基本没被使用。
- **chat_summary.refresh_all 无人调用**：按人小结只靠攒 10 条触发。

## 3. 反复出现的问题（本次会话的教训）

1. **静默丢失**：understand/quest 的 LLM 解析在回退时丢了，代码仍在跑老正则；缓存还会把旧空结果一直返回。
2. **测试污染真实数据**：`tasks.json`、`recipes`、`objectives` 被测试写入过；必须用内存替身/临时数据。
3. **双真相源**：`supply_here`、autonomy intents、skills.json、objectives/intentions。
4. **死循环**：习惯无效果仍执行、假水源反复补水、100% 整备往返。
5. **任务脚本化**：按“洗澡/穿衣/比武”中文字面写分支，违背"语义标签 + 可供性"。
6. **记忆污染**：群聊/技术话/编造地点写进游戏事实。
7. **只加不回顾**：新模块叠旧模块，经验（lessons/recipes/skills）没被回灌到决策。

## 4. 接下来只做"合并与复用"，不加新层

### P0 合并目标系统
- 唯一目标源：`intentions`
- `commitments` 是带社交来源的 intention
- `objectives` 只作为 24h 的临时视图（或直接退役）
- `tasks` 只保留外部提示，不存步骤

### P0 合并群上下文
- 主上下文：`qq_mind`（话题/悬问/谁在说）
- 长期：`group_memory`（夜间）
- 原始：`ambient`（只给最近几条）
- 按人：`chat_summary`（并入 people.notes，不另立模块）

### P1 把经验用起来
- 决策前显式注入：最近教训、成功配方、技能成败
- 失败时优先查 lessons/recipes，而不是重新试探
- 配方只从"验证过"的序列生成

### P1 修测试与验证
- 每个新机制必须有：单测 + 一次真实游戏验证
- 测试禁用真实 store/runtime 写入
- 改动后跑 behavior_metrics 对比

## 5. 以后动手前的检查清单

1. 这件事现有哪个模块已经在做？能不能改它，而不是新建？
2. 真相源是谁？会不会出现第二份？
3. 语义靠规则还是理解？规则只用于格式。
4. 测试会不会写真实数据？
5. 实跑后要回看：有没有循环、假记忆、任务脚本化？


## 研究结论（2026-10）

- 人的结构不是单一焦点/单一记忆库，而是事件流 + 多种记忆 + 全局工作空间广播 + 自我模型 + 快慢双过程。
- 详见 `MIND_RESEARCH.md`。下一步不再平行加层，按 CoALA 坐标重排现有模块。
