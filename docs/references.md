# 外部参考项目

研究、对照与借鉴用的第三方仓库。**源码不入库**（许可证不同、体积大、上游会更新）；这里只钉住来源与 commit，换机器按表重新 clone 到任意目录即可复现。

规则要求“至少读两个成熟项目的实际源码 + 架构，钉 commit”（`AGENTS.md` §0）。本表就是那些 commit 的索引；具体抄/改/拒写在每次的小 M0 简报里，不在本文重复。

| 项目 | 上游 | commit | 用途 |
|---|---|---|---|
| Claw-Adventure | [Fankouzu/Claw-Adventure](https://github.com/Fankouzu/Claw-Adventure) | `a261bb2` | 为 AI agent 设计的 MUD：agent 探索/交互，人类旁观 |
| LlamaTale | [neph1/LlamaTale](https://github.com/neph1/LlamaTale) | `f5e91d6` | LLM 文字冒险：世界状态、Game Master 指令、叙事与角色 |
| Agentopia | 本地快照（`agentopia.tar.gz`，原始仓库地址未记录） | — | 长期多智能体社会模拟（life simulation） |
| airi | [moeru-ai/airi](https://github.com/moeru-ai/airi) | `927d1fa` | 自托管 AI 虚拟角色（前端/语音/实时交互） |
| genagents | [joonspk-research/generative_agents](https://github.com/joonspk-research/generative_agents) | `fe05a71` | Generative Agents：记忆流、反思、计划 |
| letta | [letta-ai/letta](https://github.com/letta-ai/letta) | `8816d3a` | 有状态 agent 与分层记忆 |
| mud-mcp | [Nexlen/mud-mcp](https://github.com/Nexlen/mud-mcp) | `81e155a` | MUD 的 MCP 接入：命令、房间、状态 |
| superagent | [deepseek-ai/dsh-superagent-prototype](https://github.com/deepseek-ai/dsh-superagent-prototype) | `6337fc8` | DSH superagent 研究原型（仅参考） |
| voyager | [MineDojo/Voyager](https://github.com/MineDojo/Voyager) | `55e45a8` | LLM 具身智能体：探索、技能库、自我验证 |

## 使用约束

- 引用时写 `Learned from: <repo>@<commit>, <path>:<line>`，不能只写“参考了某项目”。
- 读源码与架构，不把概念当实现；不把上游代码整段复制进本仓库。
- 上游许可证各自独立；需要复制代码时先看许可证并在 PR 里说明。
- 运行态、凭据、私人聊天不进这些参考目录，也不因“研究”被带进仓库。
