# 外部参考项目

研究、对照与借鉴用的第三方仓库。**源码不入库**；这里只钉来源、commit 与“读什么”。引用一律写 `Learned from: <repo>@<commit>, <path>:<line>`，不能只写“参考了某项目”。

> 档案规则、许可证与复核方式见 [reference/README.md](README.md)。
> 机制到落点的映射见 [reference/ideas.md](ideas.md)；逐项目 dossier 见 [reference/projects.md](projects.md)。
> 状态：**精读** = 读过源码；**概念** = 只借概念；**候选** = 只登记，未达学习门槛；**参考** = 登记但未精读；**依赖** = 部署依赖，不是行为参考。

## 核心参考（已读源码）

| 项目 | 上游 | Pin | 许可证 | 读什么 | 状态 |
|---|---|---|---|---|---|
| ProjectBEA | [emqnuele/projectBEA](https://github.com/emqnuele/projectBEA) | `2cdae07` | MIT | 单上下文窗口、注意力只排序不过滤、跨平台会话 key、人物卡隐私边界 | 精读 |
| airi | [moeru-ai/airi](https://github.com/moeru-ai/airi) | `927d1fa` | MIT | 记忆索引 + 按需 read/write/forget、recipe 决策、输出分类只发 speech | 精读 |
| Generative Agents | [joonspk-research/generative_agents](https://github.com/joonspk-research/generative_agents) | `fe05a71` | Apache-2.0 | 注意力带宽、recency×importance×relevance 检索、反思触发、计划/执行 | 精读（台账） |
| Voyager | [MineDojo/Voyager](https://github.com/MineDojo/Voyager) | `55e45a8` | MIT | 动作→critic→重试、技能库、每步新鲜观测 | 精读（台账） |
| N.E.K.O | [Project-N-E-K-O/N.E.K.O](https://github.com/Project-N-E-K-O/N.E.K.O) | `6a76e75` | Apache-2.0 | 插件市场链路、进程隔离、记忆证据分/outbox、作用域记忆 | 精读 |

## 已登记、待精读（有 dossier，但未到源码级门槛）

| 项目 | 上游 | Pin | 许可证 | 读什么 | 状态 |
|---|---|---|---|---|---|
| Agentopia | [Neph0s/Agentopia](https://github.com/Neph0s/Agentopia) | `da264aa` | 未声明 | 长期生活模拟：需求/情绪/经济、周循环 Plan→Contact→Activity→Review、life reward | 概念 |
| Letta（V1 归档） | [letta-ai/letta](https://github.com/letta-ai/letta)（`archive` 分支） | `56ba9c2` | Apache-2.0 | MemGPT 分层记忆、core/archival 记忆、摘要压缩 | 概念 |
| Letta（当前源码） | [letta-ai/letta-code](https://github.com/letta-ai/letta-code) | `67f3bbc` | Apache-2.0 | 当前 TS 服务端/agent harness；读记忆相关模块前先确认是不是 V1 语义 | 参考 |
| LlamaTale | [neph1/LlamaTale](https://github.com/neph1/LlamaTale) | `f5e91d6` | LGPL-3.0 | LLM 文字冒险：Game Master 指令、NPC 记忆与 sentiment、世界状态 | 概念 |
| Claw-Adventure | [Fankouzu/Claw-Adventure](https://github.com/Fankouzu/Claw-Adventure) | `a261bb2` | BSD-3-Clause | AI 专用 MUD：Evennia typeclasses、agent 注册/claim、skill 包 | 概念 |
| mud-mcp | [Nexlen/mud-mcp](https://github.com/Nexlen/mud-mcp) | `81e155a` | MIT | MUD 的 MCP 工具/资源/prompt 建模；命令、房间、状态 | 概念 |
| superagent | [deepseek-ai/dsh-superagent-prototype](https://github.com/deepseek-ai/dsh-superagent-prototype) | `6337fc8` | MIT | outbox、passes、session、skill 编排（仅研究原型） | 概念 |
| MemoryOS | [BAI-LAB/MemoryOS](https://github.com/BAI-LAB/MemoryOS) | `587ed77` | Apache-2.0 | 短期/中期/长期记忆分层、updater、retriever | 概念 |

## 生态与候选（未达学习门槛）

| 项目 | 上游 | Pin / 版本 | 许可证 | 用途 | 状态 |
|---|---|---|---|---|---|
| AstrBot | [AstrBotDevs/AstrBot](https://github.com/AstrBotDevs/AstrBot) | `4.29.3`（部署版本） | AGPL-3.0 | QQ 宿主、插件生命周期、MCP client 重连语义 | 概念 |
| LangBot | [langbot-app/LangBot](https://github.com/langbot-app/LangBot) | `main`，未钉（台账引用 `31bcd67`，本次未复核） | Apache-2.0 | 多平台 IM bot、session idle TTL | 候选 |
| NapCatQQ | [NapNeko/NapCatQQ](https://github.com/NapNeko/NapCatQQ) | `4.18.x`（部署版本） | 自定义 | QQ 协议端；部署依赖，不是行为参考 | 依赖 |
| qq-bridge | [Derpyu520/qq-bridge](https://github.com/Derpyu520/qq-bridge) | `b80fa51` | PolyForm-NC-1.0.0 | OneBot v11 ↔ DSH 桥接；读“消息→agent→回复”的边界 | 候选 |
| dafeiyu-config-pack | [zexuanw958-svg/dafeiyu-config-pack](https://github.com/zexuanw958-svg/dafeiyu-config-pack) | `8c01b03` | MIT | AstrBot 人格/表情/语音/长期记忆/主动聊天的整合配置 | 候选 |
| livingmemory | [lxfight-s-Astrbot-Plugins/astrbot_plugin_livingmemory](https://github.com/lxfight-s-Astrbot-Plugins/astrbot_plugin_livingmemory) | `1c6a471` | AGPL-3.0 | 动态生命周期长期记忆插件 | 候选 |
| proactive_chat | [Pancakes-Labs/astrbot_plugin_proactive_chat](https://github.com/Pancakes-Labs/astrbot_plugin_proactive_chat) | `f839270` | AGPL-3.0 | 群/私聊主动消息、免打扰、情绪 | 候选 |
| group_chat_plus | [Him666233/astrbot_plugin_group_chat_plus](https://github.com/Him666233/astrbot_plugin_group_chat_plus) | `aa97e0e` | AGPL-3.0 | 群聊“读空气”增强 | 候选 |
| angel_heart | [kawayiYokami/astrbot_plugin_angel_heart](https://github.com/kawayiYokami/astrbot_plugin_angel_heart) | `77ee3aa` | AGPL-3.0 | 4 状态机 + 轻重双模型核的群聊时机判断 | 候选 |
| 北大侠客行 LIB | [ly19811105/pkuxkx-utf8](https://github.com/ly19811105/pkuxkx-utf8) | `0eaf237` | 未声明 | 游戏机制/命令回显的一手源码（FluffOS v2019） | 候选（README） |
| pkuxkx 机器人 | [Grisword/pkuxkx-1](https://github.com/Grisword/pkuxkx-1) | `main`，未钉 | GPL-3.0 | TinTin++ 机器人：路线/别名写法，只作对照 | 候选 |
| pkuxkx-mud-agent | [daymade/pkuxkx-mud-agent](https://github.com/daymade/pkuxkx-mud-agent) | `main`，未钉 | MIT | 同游戏的 CLI 客户端/日志/状态跟踪 | 候选 |
| Cradle | [BAAI-Agents/Cradle](https://github.com/BAAI-Agents/Cradle) | `main`，未钉 | MIT | 通用计算机控制（GCC）框架 | 候选 |
| SillyTavern | [SillyTavern/SillyTavern](https://github.com/SillyTavern/SillyTavern) | `release`，未钉 | AGPL-3.0 | 角色卡/世界书/lorebook 的前端范式 | 候选 |
| Open-LLM-VTuber | [Open-LLM-VTuber/Open-LLM-VTuber](https://github.com/Open-LLM-VTuber/Open-LLM-VTuber) | `main`，未钉 | 自定义 | 语音 + Live2D 陪伴；看“打断/语音态”边界 | 候选 |
| Neuro | [kimjammer/Neuro](https://github.com/kimjammer/Neuro) | `master`，未钉 | MIT | Neuro-Sama 风格 agent 的最小实现 | 候选 |
| Concordia | [google-deepmind/concordia](https://github.com/google-deepmind/concordia) | `main`，未钉 | Apache-2.0 | 生成式社会模拟、agent 社会规则 | 候选 |
| Agent Memory Techniques | [NirDiamant/Agent_Memory_Techniques](https://github.com/NirDiamant/Agent_Memory_Techniques) | `main`，未钉 | 未核 | 记忆技术合集，用来补检索/巩固的备选 | 候选 |

游戏一手源码、QQ 宿主生态与历史候选的细节见 [ecosystem.md](ecosystem.md)。

## 方法与 skill

| 方法 | 上游 | Pin | 许可证 | 用途 |
|---|---|---|---|---|
| superpowers | [obra/superpowers](https://github.com/obra/superpowers) | `2ce8aa1` | MIT | 头脑风暴、计划、TDD、评审、完成前验证 |
| spec-kit | [github/spec-kit](https://github.com/github/spec-kit) | `222a973` | MIT | SDD：constitution → spec → plan → tasks → implement |
| code-archaeologist | [udaybandaru/code-archaeologist](https://github.com/udaybandaru/code-archaeologist) | `fc4bf4c` | MIT | 改代码前查 revert/热点/god object |
| codebase-analysis | [Ycsyyds/codebase-analysis-skill](https://github.com/Ycsyyds/codebase-analysis-skill) | `7ab93d6` | MIT | 逐函数/逐数据流的 `file:line` 审计 |
| aqi-learning-gate | 本仓库 `skills/aqi-learning-gate` | 随仓库 | 本项目 | 阿栖内任何改动前的三档分析门槛 |

详见 [reference/skills.md](skills.md)。

## 维护备注

- **Letta pin 修正（2026-11-06）**：旧表 `8816d3a` 现在只剩 README/政策文件，源码已迁 `letta-ai/letta-code`。读 V1 Python 记忆用 `archive@56ba9c2`；读当前实现用 `letta-code@67f3bbc`。
- **Agentopia 来源补齐（2026-11-06）**：旧表写“原始仓库地址未记录”；已核实为 `Neph0s/Agentopia@da264aa`，本地 tar 的 README 与该 commit 字节一致。
- **N.E.K.O（2026-11-06）**：结论是“参照，不作为运行时替代”；完整档案见 [reference/neko.md](neko.md)。
