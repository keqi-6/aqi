# 生态、候选与历史仓库池

> 本文件收三类东西：**游戏一手源码**、**QQ 宿主生态**、**从历史会话里捞出的候选**。
> 除标注“精读/概念”的以外，都只是候选：没有读过源码，不能作为学习门槛的参考来源。
> 索引与状态定义见 [../references.md](references.md)、[README.md](README.md)。

## 1. 游戏一手源码（机制以它为准）

### 北大侠客行 LIB（pkuxkx-utf8）

- **上游**：[ly19811105/pkuxkx-utf8](https://github.com/ly19811105/pkuxkx-utf8) @ `0eaf237`（2021-04-09），**未声明许可证**。
- **是什么**：北大侠客行 MUD 的 LIB（FluffOS v2019 驱动）；5555 是 GBK，6666 是 UTF-8，8888 是 WebSocket。
- **怎么用**：读命令回显、房间/出口、物品、NPC、任务、状态字段的**真实实现**，不靠猜；只读，不复制进本仓库。
- **和 `GAME_SOURCE.md` 的关系**：仓库里已归档到 `docs/archive/2026-10-28-notes/GAME_SOURCE.md`（快照），记的是我们核实过的机制结论；本仓库只记“源码在哪、哪个 pin”。

### pkuxkx 机器人（TinTin++）

- [Grisword/pkuxkx-1](https://github.com/Grisword/pkuxkx-1) @ `main`（未钉），GPL-3.0，13 stars。
- 用途：看人类玩家写的路线/别名/触发器的**写法**，只作对照；不抄代码。
- 注意：机器人的路线是“玩家知识”，不是服务器事实；不能直接变成阿栖的世界模型。

### 同游戏 CLI agent

- [daymade/pkuxkx-mud-agent](https://github.com/daymade/pkuxkx-mud-agent) @ `main`（未钉），MIT，0 stars。
- 用途：同游戏的 Telnet 客户端、日志、状态跟踪；功能很薄（AI 层标注为 planned），只作“别人怎么接同一个游戏”的对照。

### 更远的 MUD 祖本

- [anicolao/diku](https://github.com/anicolao/diku)（0 stars，未声明许可证）：DikuMUD 祖本之一；只在需要理解“房间/出口/对象/心跳”从哪来时读，不作为阿栖参考。

## 2. QQ 宿主生态

### AstrBot（当前宿主）

- [AstrBotDevs/AstrBot](https://github.com/AstrBotDevs/AstrBot)，AGPL-3.0，46k stars；部署版本 `4.29.3`。
- **用途**：阿栖的 QQ 宿主；读它的插件生命周期、事件总线、MCP client 重连（`astrbot/core/agent/mcp_client.py:674-725`，台账 §124 已引用）。
- **边界**：AGPL；我们只写宿主插件/复制部署，不把 AstrBot 代码搬进本仓库。

### LangBot

- [langbot-app/LangBot](https://github.com/langbot-app/LangBot) @ `main`，未钉；Apache-2.0，18.7k stars。
- **用途**：多平台 IM bot 的另一种宿主；台账 P4-B 引用过 `31bcd67` 的 `sessionmgr.py`（`idle_ttl_seconds`），但本次未能复核该 commit，暂不当作已钉来源。
- **边界**：候选；不替换 AstrBot，只读它的 session 生命周期。

### NapCatQQ

- [NapNeko/NapCatQQ](https://github.com/NapNeko/NapCatQQ)，自定义许可证，12.3k stars；部署 `4.18.x`。
- **用途**：QQ 协议端；属于依赖，不是行为参考。版本必须与 LinuxQQ 配对。

### MaiBot

- [Mai-with-u/MaiBot](https://github.com/Mai-with-u/MaiBot)，GPL-3.0，6.8k stars。
- **用途**：另一个“数字生命”路线；候选，未精读；只读，不复制。

### qq-bridge

- [Derpyu520/qq-bridge](https://github.com/Derpyu520/qq-bridge) @ `b80fa51`，**PolyForm-Noncommercial-1.0.0**，3.5k stars。
- **用途**：OneBot v11 ↔ DSH 的本地桥；读“QQ 消息 → agent → 回复”的边界、队列、媒体归一化。
- **边界**：非商业许可证；只读，不复制。它不是阿栖的替代，DSH 会话也不当阿栖的心智（v2 已否决）。

### dafeiyu-config-pack

- [zexuanw958-svg/dafeiyu-config-pack](https://github.com/zexuanw958-svg/dafeiyu-config-pack) @ `8c01b03`，MIT，145 stars。
- **用途**：把 AstrBot 配成“人格 + 表情包 + 语音 + 长期记忆 + 主动聊天”的整合包；看**配置面**与插件组合，不看实现。
- **边界**：候选；配置可以借鉴，插件实现各有许可证。

### AstrBot 插件（AGPL，全部只读）

| 插件 | Pin | 用途 | 状态 |
|---|---|---|---|
| livingmemory | `1c6a471` | 动态生命周期的长期记忆 | 候选 |
| proactive_chat | `f839270` | 群/私聊主动消息、免打扰、情绪 | 候选 |
| group_chat_plus | `aa97e0e` | 群聊“读空气”增强 | 候选 |
| angel_heart | `77ee3aa` | 4 状态机 + 轻重双模型核的发言时机 | 候选 |

这些插件与阿栖的 `qq_decide/qq_policy/group_style` 有功能重叠；先读，不急着合并。AGPL 代码不复制。

## 3. 陪伴/社会模拟候选（未精读）

| 项目 | 上游 | 许可证 | 为什么登记 |
|---|---|---|---|
| SillyTavern | [SillyTavern/SillyTavern](https://github.com/SillyTavern/SillyTavern) | AGPL-3.0 | 角色卡/世界书/lorebook 的前端范式；N.E.K.O 自比对象之一 |
| Open-LLM-VTuber | [Open-LLM-VTuber/Open-LLM-VTuber](https://github.com/Open-LLM-VTuber/Open-LLM-VTuber) | 自定义 | 语音 + Live2D；看语音打断/陪伴态 |
| Neuro | [kimjammer/Neuro](https://github.com/kimjammer/Neuro) | MIT | Neuro-Sama 风格的最小 agent |
| Concordia | [google-deepmind/concordia](https://github.com/google-deepmind/concordia) | Apache-2.0 | 生成式社会模拟；agent 社会规则/场景 |
| Cradle | [BAAI-Agents/Cradle](https://github.com/BAAI-Agents/Cradle) | MIT | 通用计算机控制（GCC）框架 |
| Agent Memory Techniques | [NirDiamant/Agent_Memory_Techniques](https://github.com/NirDiamant/Agent_Memory_Techniques) | 未核 | 记忆技术合集，用来补检索/巩固的备选 |

这些都没有达到“读过源码、能引用”的门槛；只作为下一步研究的候选池。

## 4. 从历史会话捞出的仓库

2026-11-06 对 155 个会话记录做了一次只读扫描，只提取公开的 `github.com/<owner>/<repo>` URL，不复制会话正文。得到 788 个仓库地址；去掉本仓库、个人笔记、工具链噪声后，和本项目相关的候选如下：

| 仓库 | 相关性 | 处理 |
|---|---|---|
| `ly19811105/pkuxkx-utf8` | 同游戏 LIB，机制一手源码 | 已收，候选 |
| `Grisword/pkuxkx-1` | 同游戏 TinTin++ 机器人 | 已收，候选 |
| `daymade/pkuxkx-mud-agent` | 同游戏 CLI agent | 已收，候选 |
| `AstrBotDevs/AstrBot` | 当前 QQ 宿主 | 已收，概念 |
| `langbot-app/LangBot` | 另一种 IM bot 宿主 | 已收，候选 |
| `NapNeko/NapCatQQ` | QQ 协议端 | 已收，依赖 |
| `Derpyu520/qq-bridge` | QQ ↔ DSH 桥 | 已收，候选（非商业） |
| `zexuanw958-svg/dafeiyu-config-pack` | AstrBot 人格/记忆/主动聊天配置 | 已收，候选 |
| `lxfight-s-Astrbot-Plugins/astrbot_plugin_livingmemory` | 长期记忆插件 | 已收，候选 |
| `Pancakes-Labs/astrbot_plugin_proactive_chat` | 主动聊天插件 | 已收，候选 |
| `Him666233/astrbot_plugin_group_chat_plus` | 群聊读空气 | 已收，候选 |
| `kawayiYokami/astrbot_plugin_angel_heart` | 群聊时机状态机 | 已收，候选 |
| `emqnuele/projectBEA` | 单心智跨平台 | 已收，精读 |
| `BAI-LAB/MemoryOS` | 分层记忆 | 已收，概念 |
| `SillyTavern/SillyTavern` | 角色卡前端 | 已收，候选 |
| `Open-LLM-VTuber/Open-LLM-VTuber` | 语音 + Live2D | 已收，候选 |
| `kimjammer/Neuro` | 直播 agent | 已收，候选 |
| `google-deepmind/concordia` | 社会模拟 | 已收，候选 |
| `BAAI-Agents/Cradle` | GCC 框架 | 已收，候选 |

**不再追的**：

- 扫描中出现的 404/已改名仓库、与身体/心智无关的音乐或个人工具仓库：不登记具体名字，避免把噪声或私人仓库带进档案。
- 各类 `astrbot_plugin_*` 的 fork/镜像：只保留上游主仓，避免把 fork 当来源。

**扫描方法**：只提取 URL；不读会话正文，不导出私聊，不记录个人仓库。后续要新增候选，按 [README.md](README.md) 的规则先钉 pin、再读源码。
