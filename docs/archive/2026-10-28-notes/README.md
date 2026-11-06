# 2026-10-28 研究与审计笔记（冻结）

> 这些是 2026-10-28/29 写的研究、审计、路线与需求对照，**不再维护**，只作追溯。
> 现状以代码、`git log`、`mud/svc.py status` 为准；路线与边界已由 [`ADR-001`](../../decisions/ADR-001-cli-first.md) 收敛。
> 文中的“当前”“进度”“✅”都是当时的判断，不要当现状引用。

## 契约与路线

| 文件 | 记什么 |
|---|---|
| [`ARCH.md`](ARCH.md) | 机制契约：分层与职责、主循环、意图→行为→记忆、关键不变量 |
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | 工程架构（CLI 适配版）、重构顺序、进度、验收口径 |
| [`REBUILD.md`](REBUILD.md) | 重建章程：raw 优先、不强制、逐块重构 |
| [`ROADMAP.md`](ROADMAP.md) | 从“很多机制”到“一个活着的人”的路线图 |
| [`REQUIREMENTS.md`](REQUIREMENTS.md) | 10-28 的需求对照表（最新需求见 [`docs/requirements.md`](../../requirements.md)） |

## 研究

| 文件 | 记什么 |
|---|---|
| [`MIND_RESEARCH.md`](MIND_RESEARCH.md) | 心智该怎么构成：研究笔记与改造蓝图 |
| [`PERSON.md`](PERSON.md) | 一个完整的人：研究结论与可执行规格 |
| [`GAME_PSYCH.md`](GAME_PSYCH.md) | 玩家行为心理学 × 游戏机制 |
| [`WORLD_RESEARCH.md`](WORLD_RESEARCH.md) | 世界区分：研究参考与实现方向 |
| [`GAME_SOURCE.md`](GAME_SOURCE.md) | 北大侠客行源码对照 |

## 审计与回顾

| 文件 | 记什么 |
|---|---|
| [`BEHAVIOR_AUDIT_2026-10-28.md`](BEHAVIOR_AUDIT_2026-10-28.md) | 行为逻辑彻查：僵硬/不贴合人类与玩家之处 |
| [`MIND_AUDIT.md`](MIND_AUDIT.md) | 心智改造前审查 |
| [`QQ_MIND_AUDIT_2026-10-28.md`](QQ_MIND_AUDIT_2026-10-28.md) | QQ / 心智相关代码彻查 |
| [`QQ_REVIEW_2026-10-28.md`](QQ_REVIEW_2026-10-28.md) | QQ 对话审查 |
| [`WORLD_AUDIT.md`](WORLD_AUDIT.md) | 世界模型审查 |
| [`RETRO.md`](RETRO.md) | 回顾：做过什么、用上了什么、哪些重复 |
| [`SERVICES.md`](SERVICES.md) | 运行模式与服务 |

## 实现说明

| 文件 | 记什么 |
|---|---|
| [`CLI_CAPTURE.md`](CLI_CAPTURE.md) | CLI 观测能力清单 |
| [`CLI_SERVICE.md`](CLI_SERVICE.md) | DSH ↔ MUD CLI |
| [`BEHAVIOR_POLICY.md`](BEHAVIOR_POLICY.md) | 行为影响策略 |
