# 世界区分：研究参考与实现方向

## 一、心理学：人怎么知道“这是哪个世界”

### 1. 情境模型（Situation Model / Event Indexing）

人理解一段经历，会建立“情境模型”：空间、时间、因果、人物、意图。事件按这些维度索引；换空间/时间/人物时，模型切换。

对阿栖：
- 游戏和 QQ 必须是**两个情境模型**，共享同一个自我和记忆，但不能共享空间/行动能力。
- “我现在在哪、刚才在哪、谁在场、我能做什么”要作为结构字段，不是散落在 prompt 里。

### 2. 来源监控（Source Monitoring）

人记得“这是我亲眼见的、听说的、还是我想的”，并据此判断可信度。来源混淆会导致把听说当亲历。

对阿栖：
- 每条记忆/事件带 `source`：experienced / heard / inferred / memory。
- 群里听来的游戏信息只能当线索，不能当自己走过的地图。

### 3. 具身可供性（Embodied Affordances）

行动不是抽象的：有什么身体、在什么环境，决定能做什么。QQ 里没有身体，不能走路、喝水、问 NPC。

对阿栖：
- 世界模型要提供 `available_actions`，而不是只有一句“不能问路”。

## 二、工程：成熟项目怎么做

### Concordia（DeepMind）

- 用 **Game Master** 模拟环境：agent 用自然语言描述想做什么，GM 检查物理/社会/数字空间是否可行，再给结果。
- 核心不是“禁止句”，而是**动作落地前有裁判**。

参考：Vezhnevets et al., *Generative agent-based modeling ... Concordia*: https://arxiv.org/abs/2312.03664

对阿栖的启示：
- QQ 侧也需要一个 **world referee**：一句话是“在 QQ 说”，还是“要求做游戏动作”？
- 如果是后者，不应直接发出去，而应改成“我自己去游戏里做/问 NPC”。

### Project Sid / PIANO（Altera）

- 多智能体在 Minecraft 中实时互动；PIANO 负责并行信息聚合与多输出流的一致性。
- 说明：多通道输出可以并行，但必须有统一的内部状态与协调。

参考：https://arxiv.org/abs/2411.00114

对阿栖的启示：
- 游戏和 QQ 并行没问题，但共享同一份“我是谁/我在哪/我知道什么”。

### Generative Agents（Stanford）

- memory stream + retrieval(relevance/recency/importance) + reflection + planning。
- 常见错误：检索失败、记忆添油加醋、语气过于正式。

参考：https://arxiv.org/abs/2304.03442

对阿栖的启示：
- 世界区分也要进入检索：QQ 侧默认检索 QQ/共享记忆，游戏事实只能作为“他在游戏里”转述。
- 反思不能把技术/群聊写进自我经历。

### CoALA / MemGPT

- 工作记忆、情景/语义/程序记忆、内部/外部动作要分层。
- 上下文是有限资源，世界模型应作为稳定系统段，不挤占工作记忆。

参考：https://arxiv.org/abs/2309.02427 / https://arxiv.org/abs/2310.08560

## 三、实现方向

### 1. 结构化世界模型（已有雏形）

`aqi/core/worlds.py` 增加：

- `WORLDS`：每个世界的身体、可说、可做、不可做
- `can(action, surface)`
- `describe(surface, body)`

### 2. 世界裁判（referee）

不是正则，而是语义判断：

```
输入：一句话 + 当前界面
输出：{world: mud|qq|none, speech_act, needs_game_action, reason}
```

- 如果 `surface=qq` 且 `needs_game_action=true`：
  - 这句话在要求群友做游戏里的事，或把游戏动作说成群聊动作
  - 不直接发；改成“我自己去游戏里找/问 NPC”
- 如果 `surface=mud` 且想在游戏里做 QQ 动作：同样不允许。

### 3. 当前自我带“界面”

`selfstate` 增加：

- `surface`: qq / mud
- `body`: 在 MUD 的位置
- `available`: 当前界面可做的动作
- `sources`: 这段内容的来源

### 4. 记忆来源标签

- 游戏事件：`world=mud, source=experienced`
- 群聊：`world=qq, source=heard`
- 反思：`source=inferred`，不能覆盖亲历事实

### 5. 验收

- QQ 里问“你那边水源在哪” → 裁判判定为游戏动作，改写
- QQ 里说“我在长廊” → 与 selfstate 一致
- MUD 里不会出现“回复群友”作为动作
- 记忆检索不把群聊当亲历

## 四、不该做

- 不再靠“问水源/问路”的正则清单当唯一机制。
- 不把世界规则写成一大段 prompt 就认为她会懂。
- 不新建第三个“世界模块”；扩展 `worlds.py`，让 referee 成为动作落地前的一层。
