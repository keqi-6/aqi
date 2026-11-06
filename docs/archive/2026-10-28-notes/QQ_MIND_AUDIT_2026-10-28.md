# QQ / 心智相关代码彻查（2026-10-28）

## 范围

逐段读过：
- `astrbot_plugin_persona_live/main.py` 全 663 行
- `aqi/core/worlds.py`、`aqi/mind/selfstate.py`、`aqi/mind/understand.py`、`aqi/mind/context.py`、`aqi/mind/mind.py`、`aqi/mind/inner.py`
- `bus.py`、`aqi/core/store.py`、`aqi/memory/memories.py`
- `aqi/social/chat_memory.py`、`chat_summary.py`、`people.py`、`qq_mind.py`、`group_memory.py`、`commitments.py`、`surface.py`
- `linxi` 的分段/私聊/策略相关段

## 真相源现状

| 数据 | 写入 | 读取 | 问题 |
|---|---|---|---|
| `bus.jsonl` | brain/QQ/automations | selfstate/persona/reflect | 事件流，但字段不统一 |
| `store.events` | brain/QQ/growth | 检索/反思 | 耐久情景记忆 |
| `world.log` | brain | 自省/指标 | 只是最近动作视图，不是第二真相源 |
| `selfstate.json` | inner/QQ 每次 | persona/QQ | 单一全局快照，群/私聊互相覆盖 |
| `state.json` | reflect3 | persona 心境/性格 | 旧总结，不能当当前事实 |
| `chat_summary`/`people` | QQ/reflect | persona | 按人摘要，已并入 people |
| `group_memory`/`qq_mind` | inner/reflect/QQ | persona | 群前情 vs 当前话题，职责仍有重叠 |

## 已确认并修复

1. **`record_msg` 死代码**
   - 有一段从 `inject` 复制的 `parts.append`，但 `parts` 未定义；
   - 异常被逐个吞掉，里面的群记忆/按人摘要/工作空间注入从未生效；
   - 已删除，保留 `inject` 里的正确实现。

2. **旧反思当现在**
   - `state.json.recent` 被注入为【近况】；
   - 已移除该路径，旧经历只标【较早的经历（可能过时）】。

3. **当前状态缺动作/任务/容器**
   - `selfstate` 增加任务提示、刚做、葫芦状态；
   - QQ 注入【状态锚点】+【游戏里刚发生】。

4. **世界边界只有正则**
   - `surface` 只记录/事后检测；
   - 已加 `worlds.boundary_check` 语义裁判、结构化动作能力；
   - 区分自述游戏经历与要求群友做游戏动作。

5. **私聊读群摘要**
   - `selfstate.tick` 默认群号；
   - 已改为群号 / `private:<QQ>` 分会话键。

6. **群聊气泡数**
   - `max_segments` 只在均分模式生效；
   - 已加群聊硬上限 2，私聊 `private_max_segments=0`。

7. **承诺误收**
   - `动身/回来再聊` 被当承诺；
   - 已加 concrete 和寒暄过滤。

8. **`ask` 动作世界歧义**
   - 普通聊天“问”被当成 MUD 的 `ask ... about`；
   - 已区分：只有 `ask X about Y` 才算 MUD 动作。

## 仍存在的结构问题（未改）

1. **三条事件流**：`bus` / `store.events` / `world.log` 仍各写一份。
2. **`selfstate` 是全局单文件**：群聊/私聊/内心最后写入者覆盖；会话键只是临时缓解。
3. **`group_memory` / `qq_mind` 职责重叠**：一个长期前情，一个当前话题，但都进 persona。
4. **`state.json` 仍是旧反思**：身份/心境可用，但不能进入当前事实。
5. **世界裁判每次回复多一次 LLM 调用**：有缓存，但延迟/成本需观察。
6. **真实对话未复测**：以上修复都还没有新一轮群聊/私聊验证。

## 结论

这轮只做审查和已确认的死代码/边界修复，不继续扩张实现。下一步必须先用真实对话验证：
- 群 2 条 / 私聊不限
- 位置/任务/葫芦一致
- 不再问群友游戏水源/路
- 不再“问过又说没问”
- 承诺列表干净

验证通过后再决定是否合并三条事件流。

## 修复后真实样本（06:16）

用户问「现在能够到票号了吗？还是说还在反复找水源？」

阿栖回：
> 还在园子里转着找
> 票号没去，不能空着葫芦上路

当时实际：
- 位置：岩桂花园
- 任务：到票号取钱
- 葫芦：空
- 水：139/300

判断：位置、任务、葫芦状态一致；没有再向群友问游戏水源；2 条气泡。

## 追加真实样本（06:17–06:19）

- 06:17:10 她说“园子里倒有井”；实际 `water_here=None`，地图无井 → 已修水源码。
- 06:17:56 追问后她说“没记住，就一眼看着像”，承认不确定。
- 06:19:16 私聊回 3 条气泡；私聊 `private_max_segments=0`，不受群聊 2 条限制。

## 追加样本（06:21）

用户让她别再反复走已知路。她回：
> 嗯，往没走过的那边走
> 总在熟路上打转，转十圈也是白转

2 段文本；没有状态错误，也没有世界边界问题。私聊分段实际是否拆成两个气泡，仍需下一条新消息确认。

## 追加根因（06:24）

- 她的 location 是岩桂花园，但 `last_state.npcs` 是尚武堂的 `shelf/Wu shi`。
- `observe` 在字段缺失时无条件回填上一个房间的 exits/items/npcs。
- 已修：房间相关字段只在同一房间回填；换房间后不再带旧 NPC/物品。背包仍跨房间保留。

## 修复后样本（06:27）

用户让她多转转、回来说见闻。她回：
> 行，转了回来跟你说
> 就是这园子大，转一圈费脚

实际：岩桂花园，NPC 为空，水 0。没有旧 NPC/水源虚构；2 段文本。
