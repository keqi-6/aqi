# 心智改造前审查（Pre-Implementation Audit）

> 规则：先审查已有实现，再决定复用/改造/退役；不新建平行层。
> 审查对象：MIND_RESEARCH.md 提出的 AQI-MIND 结构 vs 现有代码。

## 一、结论先行

1. **不缺新层，缺接线。** 事件流、工作空间、记忆、自我、习惯的零件大多已存在，但有的没被调用、有的各写一份。
2. **最大冗余：三条事件流**：`world.log`、`store.events`、`bus.jsonl` 各记一份经历，字段/读取方不同。
3. **最大空转：`habits.best()` 没有被 brain 调用**。习惯层建了，但日常动作仍每步走效用/LLM，没有真正的快路径。
4. **自我层四份**：`selfstate`（当前）、`selfmodel`（自我认识）、`narrative`（故事）、`card`（人设/价值）职责有重叠，但还没到必须合并；先明确所有权。
5. **注意力两套候选**：`attention.candidates` 与 `workspace._mud_candidates` 重复计算；应让 workspace 成为唯一广播口。

## 二、逐层映射

| 蓝图层 | 现有实现 | 谁写 | 谁读 | 判断 |
|---|---|---|---|---|
| 经验事件流 | `bus.py` + `world.log` + `store.events` | brain/qq/reflect | selfstate/QQ/reflect | **改造 bus 为结构化事件；world.log 只做滚动视图；events 做耐久情景记忆** |
| 工作记忆 | `aqi/mind/context.py` + `workspace.py` | brain/inner | mind/selfstate | **context 只读 workspace 广播 + 身体/目标；不再各模块拼块** |
| 情景记忆 | `aqi/memory/memories.py` (events) | brain/growth/qq | QQ/reflect | 复用，补统一时间线 |
| 语义记忆 | `aqi/memory/knowledge.py` (facts) + `belief.py` | brain/learn | context/utility | 复用，补冲突检测 |
| 程序记忆 | `skills.py` / `recipes.py` / `behavior.py` / `habits.py` | brain/plugins | stage/context | 复用；**接上 habits.best 快路径** |
| 情绪 | `aqi/social/affect.py` + `appraise.py` | brain/plugins | drives/utility/selfstate | 复用，补身体内感受 |
| 自我-当前 | `aqi/mind/selfstate.py` | inner/brain/QQ | QQ/persona | 保留，作为“当前自我”唯一视图 |
| 自我-认识 | `aqi/memory/selfmodel.py` | reflect3 | context | 保留，低频 |
| 自我-叙事 | `aqi/mind/narrative.py` | reflect3 | selfstate/utility | 保留，慢层 |
| 自我-人设 | `aqi/mind/card.py` | reflect3 | context/utility | 保留，稳定层 |
| 注意 | `workspace.py` + `attention.py` | brain | selfstate | **合并候选计算；workspace 只做竞争/广播** |
| 社会 | `people.py` / `qq_mind.py` / `chat_summary.py` / `group_memory.py` | QQ/inner/reflect | persona | 已收敛，补 ToM |
| 评估 | `behavior_metrics.py` / `audit.py` | 手动/CI | 人 | 扩场景回放与访谈 |

## 三、必须避免的旧混乱

- 不再让 `world.log`、`store.events`、`bus` 各写一套“发生了什么”。
- 不再让 `context` 和 `workspace` 各自算候选。
- 不再新建 `event_stream.py` / `attention_os.py` / `self.py`；先改现有文件。
- 不再用测试写真实 store/runtime。
- 不再让外部任务自动变成意图，或强制她执行任务。

## 四、改造顺序（每一步先审后改）

### Step 1：统一事件（只改 bus/store/brain）
- `bus.push` 增加可选结构化字段（source/type/refs/salience/confidence），旧调用保持兼容。
- brain 的动作、任务、奖励、死亡统一走 bus；`world.log` 降级为最近视图。
- `store.events` 由 bus 的耐久事件写入，不重复写两套文本。

### Step 2：广播驱动上下文
- `workspace` 的 `broadcast` 成为唯一“当前内容”。
- `context.select` 从 broadcast 取块，不再直接调 attention/各模块候选。
- `attention.candidates` 只产出 codelet，不直接进 mind。

### Step 3：接上快路径
- brain 在进入 LLM 前先问 `habits.best(state, world)`；命中且 `allow` 通过就执行，不调模型。
- 只有未命中/冲突/风险高才走慢思考。
- `habits.note_result` 已存在，补调用。

### Step 4：自我三层
- selfstate 只保留 now（位置/动作/情绪/当前任务）。
- selfmodel 保留“我是什么样的人”。
- narrative 保留“我一路怎么走”。
- 明确 persona 读 now + narrative，不读 selfmodel 全文。

### Step 5：评估
- 增加访谈式测试：问近况/问刚才做了什么/问答应过什么。
- 指标：检索失败、编造、前后矛盾、任务重复问、聊天打断游戏。

## 五、审查证据

- `grep habits`：`best()` 只在 `habits.py` 定义，brain/plugins 无调用。
- `grep bus.push`：brain 同时写 `bus`、`world.log`、`memories.remember`。
- `selfstate` 和 `context` 都能生成“此刻注意”，但来源不同。
- `attention.candidates` 被 `brain` 和 `workspace._mud_candidates` 同时调用。

## 六、决定

- 批准进入 Step 1/2/3，但每一步只改现有文件，先加测试再接线。
- 任何新文件必须先在本审查表里说明“为什么现有文件不能改”。
