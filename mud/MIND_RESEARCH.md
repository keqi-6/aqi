# 阿栖的心智该怎么构成：研究笔记与改造蓝图

> 目的：先回答“真实的人由什么构成、工程上怎么落地”，再决定阿栖下一步改什么。
> 不是再加一层模块，而是把已有的东西放回正确的位置。

## 一、先看成熟架构怎么解释“一个人”

### 1. LIDA：认知循环 + 全局工作空间 + 多种记忆

LIDA 把认知看成不断循环的“认知周期”：感知 → 理解 → 注意（codelets 竞争）→ 全局工作空间广播 → 行动选择 → 学习。它明确区分工作记忆、情景记忆、语义记忆、程序记忆，并认为**意识内容是全局工作空间里被广播的那一小部分**，不是整个心智。

对阿栖的启示：
- 注意力不是“一个焦点变量”，而是**多个无意识处理器竞争，胜出内容被广播**。
- 广播出去的内容，所有模块都能用；没被广播的仍在后台处理。
- 情绪、动机、记忆都参与竞争，不是单独一层。

来源：
- Madl, Baars, Franklin, *The Timing of the Cognitive Cycle*, PLOS ONE, 2011: https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0014803
- LIDA 综述（IEEE）：https://ieeexplore.ieee.org/abstract/document/6587077

### 2. Soar：工作记忆 + 程序/语义/情景记忆 + 僵局分解

Soar 的核心是：产生式规则匹配工作记忆，提出/评估/选择 operator；没有可选项时产生 **impasse**，自动建立子目标来分解问题。学习包括：
- 事实进语义记忆
- 经历进情景记忆
- 成功路径 chunking 成新产生式
- 强化学习调整规则权重

对阿栖的启示：
- “想不出来”不是失败，应该触发**子目标/换策略**，而不是空转。
- 经验要能编译成可复用的程序性知识（chunking / recipes）。
- 工作记忆是决策中心，不是把所有模块拼进 prompt。

来源：
- CoALA 对 Soar 的整理：https://arxiv.org/abs/2309.02427

### 3. ACT-R / CLARION：显性与隐性、双过程

ACT-R 用 buffers 连接模块，declarative chunks 有激活值，production 选择受 subsymbolic 激活影响。CLARION 明确区分：
- **隐性层**：快速、自动、难以言说（习惯、直觉）
- **显性层**：慢、可解释、可规划（ deliberation）

对阿栖的启示：
- 不是所有事都调用 LLM。熟练动作应该走快速路径；只有新情况、冲突、风险高时才进入慢思考。
- 习惯不是“权重 +0.3”，而是**独立于显性决策的快路径**。
- 显性层要能解释“为什么”，隐性层不必。

来源：
- CLARION 章节：https://www.cambridge.org/core/books/abs/cognition-and-multiagent-interaction/clarion-cognitive-architecture-extending-cognitive-modeling-to-social-simulation/0873DF19A72639841BF5D9B5DEE64453
- CoALA 对 ACT-R/Soar 的比较：https://arxiv.org/abs/2309.02427

### 4. Generative Agents：记忆流、检索、反思、计划

Stanford 的 Generative Agents 把“像人”拆成：
- **memory stream**：完整记录经历（自然语言）
- **retrieval**：相关性 × 新近性 × 重要性
- **reflection**：把情景压缩成更高层认识
- **planning**：高层计划递归展开为动作，并能反应/重规划

消融实验显示：观察、计划、反思三者都关键；最常见错误是**检索不到相关记忆、记忆被添油加醋、语言过于正式**。

对阿栖的启示：
- 记忆不是“存了就行”，要能按 relevance/recency/importance 检索。
- 反思要把情景变成“关于自己和他人”的高层认识，而不只是摘要。
- 计划要能被新观察打断并重规划。
- 错误模式要专门评估：检索失败、编造、语气。

来源：Park et al., *Generative Agents*, UIST 2023: https://arxiv.org/abs/2304.03442

### 5. CoALA：语言智能体的统一坐标系

CoALA 用三个维度组织智能体：
- **记忆**：工作记忆 + 长期记忆（ episodic / semantic / procedural ）
- **动作空间**：内部动作（检索、推理、学习）+ 外部动作（环境操作）
- **决策过程**：规划 → 执行 → 观察 → 再规划

对阿栖的启示：
- 现在的 store 命名空间、bus、workspace 其实已经接近，但**没有统一坐标**：什么算工作记忆、什么算长期记忆、什么算内部动作，边界模糊。
- 应该用 CoALA 的坐标重新标注每个模块，而不是继续增加新模块。

来源：Sumers et al., *Cognitive Architectures for Language Agents*: https://arxiv.org/abs/2309.02427

### 6. MemGPT：分层记忆与中断

MemGPT 借用操作系统虚拟内存：
- main context（工作记忆）
- recall storage（可检索的近期历史）
- archival storage（长期归档）
- 通过“中断”在对话/任务/记忆管理之间切换控制流

对阿栖的启示：
- 工作记忆应是有容量上限的“主上下文”，而不是无限拼 prompt。
- 记忆管理（写入、压缩、换入换出）是**内部动作**，不是后台黑箱。
- 中断要有明确优先级，不能靠每轮重新决策。

来源：Packer et al., *MemGPT*: https://arxiv.org/abs/2310.08560

### 7. 预测加工、内感受与自我

预测加工观点：大脑不断预测感官/身体信号，预测误差驱动更新；情绪可理解为对内感受（身体状态）的预测与解释；自我是层级的身体自我、核心自我、自传体自我。

对阿栖的启示：
- 情绪不是“事件→分数”，而是**身体状态 + 预测 + 归因**。
- “我是谁”不是一张静态卡，而是当前身体状态、近期经历、长期叙事的层级整合。
- 当预测和现实冲突时，应该产生“意外/警觉/好奇”，并更新信念。

来源：
- Seth, *Interoceptive inference, emotion, and the embodied self*: https://www.sciencedirect.com/science/article/pii/S1364661313002118
- Damasio 的自我层级（身体自我/核心自我/自传体自我）可作为设计参照。

## 二、真实的人不是什么

1. **不是单一焦点**：人有多条并行处理流；焦点只是全局工作空间里被广播的内容。
2. **不是单一记忆库**：情景、语义、程序、情绪、自我、社会记忆并存，检索方式不同。
3. **不是每件事都深思**：大量行为由习惯/直觉完成；只有冲突/新奇/高风险才进入慢思考。
4. **不是每轮都从零决定**：意图、承诺、计划、习惯会保持，除非有理由重新考虑。
5. **不是“存下来就能想起”**：检索受相关性、新近性、重要性、情绪、当前目标影响；会遗忘、会重构。
6. **不是“当前状态快照”**：自我是连续建构的，包含“我刚才做了什么/我答应过什么/我一贯是什么样的人”。
7. **不是“聊天和游戏两个机器人”**：同一套身体、记忆、情绪、自我，只是两个界面/两个通道。

## 三、阿栖现状与差距

| 层 | 现在有什么 | 缺什么 |
|---|---|---|
| 感知 | body/parse、worldmap、bus | 事件不是统一结构；游戏/QQ 事件字段不一致 |
| 工作记忆 | context 选择、workspace 多通道 | 没有容量上限/广播机制；context 是拼块，不是工作空间 |
| 情景记忆 | events、bus、world.log | 没有统一时间线；检索主要靠文本相似 |
| 语义记忆 | facts、belief、knowledge | 置信度有，但缺冲突检测/来源监控 |
| 程序记忆 | skills、recipes、habits | 习惯不是快路径；配方验证/复用弱 |
| 情绪 | affect、appraise | 缺内感受/预测误差；情绪对注意力的影响弱 |
| 自我 | selfstate、selfmodel、narrative、card | 是快照/文本，不是连续自我模型；缺“我刚才/我答应/我一贯” |
| 社会 | people、qq_mind、ToM、practices | 他者信念/意图/关系未统一进工作空间 |
| 注意 | workspace 多通道 | 缺 codelet 竞争、显著性、广播、习惯化 |
| 决策 | utility、intentions、plan、behavior | 快慢双过程不明确；impasse 没有子目标 |
| 学习 | 夜间反思、hygiene、consolidate | 反思→语义/自我→检索的闭环弱 |
| 评估 | behavior_metrics | 缺“采访式”评估、检索失败/编造/语气指标 |

## 四、建议的目标结构：AQI-MIND

### 0. 身体与接口
游戏/QQ 适配器只做“感知/动作”，不拥有状态。

### 1. 经验事件流（唯一时间线）
所有发生的事写成结构化事件：

```
{id, ts, source: mud|qq|inner, type: percept|action|thought|social|reward|error,
 content, percepts, action, outcome, affect, confidence, salience, refs}
```

- 这是“她经历了什么”的唯一真相。
- 游戏动作、QQ 消息、内心想法、任务变化、奖励、死亡都进同一条流。
- 现有 `bus` 是雏形，但需要结构化字段和统一读写 API。

### 2. 多种记忆系统
- 工作记忆：当前广播内容 + 当前目标 + 当前身体状态，容量有限。
- 情景记忆：事件流 + 分段摘要。
- 语义记忆：事实/信念，带置信度、来源、时间。
- 程序记忆：技能/配方/习惯，带前置条件、成功率。
- 情绪记忆：情绪标签与事件关联。
- 自我/叙事：自我模型、章节、价值排序。
- 社会记忆：人物、关系、他者心智。
- 巩固：夜间把情景压成语义/自我；遗忘/衰减；检索 relevance×recency×importance×confidence。

### 3. 注意力 = 竞争 + 广播
- 每类来源产生 codelet（需求、目标、感知、记忆、社会、情绪）。
- 显著性 = 紧迫 + 目标相关 + 新奇 + 情绪 + 社交指向 − 习惯化 − 切换成本。
- 通道内竞争，通道间并行；全局工作空间容量 3–5 条，广播给所有模块。
- 急事可中断；普通聊天不阻塞游戏；游戏不阻塞聊天。
- 广播内容是“她此刻知道/在想的事”，不是“她此刻只能做的事”。

### 4. 评价与情绪
- 事件 → 评价（相关性、一致性、可控性、责任）→ 情绪 → 需求/注意力/记忆重要性。
- 加入内感受：身体状态（饿/渴/累/伤）参与情绪，而不是单独 drives。

### 5. 自我模型与元认知
- **当前自我**：我在哪、在做什么、和谁、感觉如何、有多确定。
- **承诺自我**：我答应过什么、做到哪。
- **叙事自我**：我一路怎么走、看重什么、成为什么样的人。
- 来源标签：亲身/听说/推断/记忆；冲突检测；“我不知道”门控。
- 回答近况时，先读当前自我 + 最近事件，再读旧记忆。

### 6. 决策：快慢双过程
- 快路径：习惯/程序记忆，匹配线索直接执行。
- 慢路径：新情况/冲突/高风险/无习惯时，进入 LLM  deliberation。
- 意图/承诺/计划保持；失败归因；impasse 建子目标；该放弃时放弃。

### 7. 社会认知
- 他者模型：他知道什么/想要什么/信什么/对阿栖的态度。
- 关系状态：温度、信任、熟悉、欠人情、边界。
- 群规范/角色/自我呈现；群上下文收敛成一份主上下文。

### 8. 学习与巩固
- 结果 → 技能/配方/习惯。
- 反思 → 语义/自我/叙事。
- 夜间巩固 + 遗忘 + 去重。
- 评估：场景回放、采访式提问、检索失败/编造/语气指标。

## 五、落地顺序（不要再平行加层）

### P0：统一经验流
- 给 `bus` 加结构化事件 API；游戏/QQ/内心都写同一流。
- `selfstate` 从事件流生成“当前自我”，不再各自读 world/qq。
- `context` 从广播内容选，不从模块各拼。

### P0：工作空间广播
- workspace 从“通道焦点”升级为“竞争 + 广播 + 容量”。
- context 只读广播内容 + 当前身体/目标。

### P1：自我模型
- 把 selfstate 拆成 now / commitments / narrative 三层。
- 来源标签、置信度、冲突检测。

### P1：快慢双过程
- habits/procedures 先走快路径；只有 novelty/conflict/high stakes 调 LLM。
- impasse 建子目标。

### P2：记忆巩固
- 反思产出必须回写语义/自我，并被检索使用。
- 评估检索失败/编造/语气。

## 六、对阿栖最重要的三条

1. **一个经验流，不是两个世界各一套记忆。**
2. **注意力是广播，不是单焦点；聊天和游戏并行，不互相暂停。**
3. **自我是连续建构的：当前自我 + 承诺 + 叙事，三层都要能回答“我现在怎样/我答应过什么/我一贯是谁”。**

## 来源

- Park et al., Generative Agents, 2023: https://arxiv.org/abs/2304.03442
- Sumers et al., CoALA, 2024: https://arxiv.org/abs/2309.02427
- Packer et al., MemGPT, 2023: https://arxiv.org/abs/2310.08560
- Madl, Baars, Franklin, The Timing of the Cognitive Cycle, 2011: https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0014803
- CLARION chapter: https://www.cambridge.org/core/books/abs/cognition-and-multiagent-interaction/clarion-cognitive-architecture-extending-cognitive-modeling-to-social-simulation/0873DF19A72639841BF5D9B5DEE64453
- Seth, Interoceptive inference, emotion, and the embodied self: https://www.sciencedirect.com/science/article/pii/S1364661313002118
