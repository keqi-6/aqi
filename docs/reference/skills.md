# 方法与 skill 档案

> 目的：让协作者知道阿栖的“学习门槛/审计/计划/验证”用的是哪套方法、钉在哪个版本、什么时候该加载。
> 规则：先查已装 skill；有公认方法就用；缺什么再装；不从野路子现编流程。

## 1. 项目内强制门槛

| skill | 位置 | 何时用 | 产物 |
|---|---|---|---|
| `aqi-learning-gate` | `skills/aqi-learning-gate`（随仓库） | `/opt/qqbot` 内任何行为改动前 | 对话里的学习简报（三档 + 历史 + 方法 + ADR + 验证） |

它要求：源码 `file:line`、≥2 个成熟项目实际源码（钉 commit）、真实实验 raw/反例/样本量、历史（含 revert）、方法/skill、抄/改/拒、验证方案。没有简报不动代码。

## 2. 外部方法（钉 commit）

| 方法 | 上游 | Pin | 许可证 | 用途 | 安装/位置 |
|---|---|---|---|---|---|
| superpowers | [obra/superpowers](https://github.com/obra/superpowers) | `2ce8aa1`（2026-10-21） | MIT | 头脑风暴、写计划、TDD、系统调试、评审、完成前验证 | `/opt/skills-src/superpowers`；安装为 `~/.dsh/skills/sp-*` |
| spec-kit | [github/spec-kit](https://github.com/github/spec-kit) | `222a973`（2026-10-27） | MIT | SDD：constitution → spec → plan → tasks → implement | `/opt/skills-src/spec-kit`（参考副本） |
| code-archaeologist | [udaybandaru/code-archaeologist](https://github.com/udaybandaru/code-archaeologist) | `fc4bf4c`（2026-01-19） | MIT | 改代码前查 revert/热点/god object/模式 | `/opt/skills-src/code-archaeologist`；`~/.dsh/skills/code-archaeologist` |
| codebase-analysis | [Ycsyyds/codebase-analysis-skill](https://github.com/Ycsyyds/codebase-analysis-skill) | `7ab93d6`（2026-03-27） | MIT | 逐函数/逐数据流/逐算法的 `file:line` 审计 | `/opt/skills-src/codebase-analysis-skill`；`~/.dsh/skills/codebase-analysis` |

## 3. superpowers 的 15 个 skill

已装到 `~/.dsh/skills/`，前缀 `sp-`：

| skill | 何时用 |
|---|---|
| `sp-using-superpowers` | 会话开始、方法选择 |
| `sp-brainstorming` | 新功能/大 M0/重新规划前 |
| `sp-writing-plans` | 多步骤任务先写可执行计划 |
| `sp-executing-plans` | 按计划实现 |
| `sp-test-driven-development` | 实现前先写失败测试 |
| `sp-systematic-debugging` | bug/测试失败/异常行为 |
| `sp-verification-before-completion` | 声称完成/提交/合并前 |
| `sp-requesting-code-review` | 大改/合并前 |
| `sp-receiving-code-review` | 收到评审意见后 |
| `sp-subagent-driven-development` | 用子 agent 执行独立任务 |
| `sp-dispatching-parallel-agents` | 2+ 独立任务并行 |
| `sp-using-git-worktrees` | 需要隔离工作区 |
| `sp-finishing-a-development-branch` | 分支收尾/合并 |
| `sp-writing-skills` | 创建/修改 skill |
| `sp-diagnosing-superpowers` | 诊断一次执行为什么失败 |

## 4. 怎么选

| 任务 | 方法 |
|---|---|
| 非平凡功能/重构 | spec-kit 的 SDD 产物链 → superpowers 的 `writing-plans` → TDD → `verification-before-completion` |
| 读现有代码/写审计 | `codebase-analysis`（强制 `file:line`） |
| 改代码前查历史 | `code-archaeologist` + `git log/show` |
| 外部标杆 | 先读源码 + 测试，钉 commit；只读 README 不算 |
| 游戏机制/命令 | 先读 `pkuxkx-utf8` 源码，再做真机受控实验矩阵 |
| 需要新 skill | 先搜 stars/维护/许可证/实际 SKILL.md；装后先小任务验证 |

## 5. 边界

- 不把 skill 当“自动正确”：它们产出的是流程和检查表，结论仍要落到代码/raw/实验。
- 不一次加载全部 skill；按任务选，加载后按它的步骤走。
- 不从野路子现编流程；找不到合适 skill 时，写明“找不到”，用最小可验证方法。
- 更新 pin 时，先在 `~/.dsh/skills` 的小任务上验证，再用于关键路径；更新记录写日期与 commit。
- 本档案只记方法来源与用法，不记“现在装了什么版本、跑了几次”；运行态看 `ls ~/.dsh/skills` 与 `/opt/skills-src` 的 git log。
