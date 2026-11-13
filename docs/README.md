# 文档地图

文档按**还承不承担真相源职责**分三类。加文档前先回答：它是“现在必须为真”，是“某次决定”，还是“当时的快照”。

| 类型 | 放哪 | 规则 |
|---|---|---|
| **活文档** | `README.md`、`AGENTS.md`、`CONTRIBUTING.md`、`DEV.md`、`docs/rules/`、`docs/deploy/`、`docs/reference/`、`docs/requirements.md`、`docs/decisions/` | 必须描述当前的不变量；代码改变边界时，同一个 PR 里更新 |
| **决策** | `docs/decisions/` | 只追加，不改旧条目；一条一个文件 |
| **快照** | `docs/archive/YYYY-MM-DD-*/` | 冻结；由目录 README 写明日期与“不再维护”；成员不修内容，只做迁移时的链接修正 |

现状（哪块在跑、多少测试、第几行坏了）一律看代码、`git log`、`python3 mud/svc.py status`，不写进文档。

## 活文档

| 文件 | 写什么 | 什么时候改 |
|---|---|---|
| [`README.md`](../README.md) | 门面、快速开始、代数与路线、目录 | 入口或路线变化时 |
| [`AGENTS.md`](../AGENTS.md) | 改代码前的硬规则（学习门槛、真相源、禁止项） | 规则本身变化时 |
| [`CONTRIBUTING.md`](../CONTRIBUTING.md) | 协作：角色、开工简报、分支、提交、测试、评审、AI 披露 | 流程变化时 |
| [`DEV.md`](../DEV.md) | 一宿主一实例、跨设备边界、外部依赖、凭据 | 实例模型或依赖变化时 |
| [`docs/rules/`](rules/) | 规则全文：01 接手 / 02 工程实践 / 03 硬需求 | 规则变化时；`AGENTS.md`/`CONTRIBUTING.md` 是执行摘要 |
| [`docs/deploy/docker.md`](deploy/docker.md) | 容器全栈 | 镜像、compose、入口变化时 |
| [`docs/deploy/manual-deploy.md`](deploy/manual-deploy.md) | 不用 Docker 的 Linux/WSL2 部署 | 依赖版本、启动顺序变化时 |
| [`docs/reference/`](reference/) | 外部参考：索引、机制映射、项目 dossier | 新增/复核参考时；pin 是“读过的版本” |
| [`docs/requirements.md`](requirements.md) | 用户原话与明确否决过的做法 | 用户提出新需求或明确否决时追加 |
| [`docs/decisions/`](decisions/) | ADR：路线、边界、真相源、被否决方案 | 做出这类决定时追加 |
| [`skills/README.md`](../skills/README.md) | 项目内 skill 与安装方式 | skill 增删时 |
| [`scripts/README.md`](../scripts/README.md) | 运维脚本清单与入口 | 脚本增删或改名时 |

## 决策

| ADR | 内容 | 状态 |
|---|---|---|
| [`ADR-001`](decisions/ADR-001-cli-first.md) | 代数与路线：CLI 身体不是第二套内核；`v2/` 冻结 | 已采纳 2026-11-03 |
| [`ADR-002`](decisions/ADR-002-single-generation.md) | 只留一套实现，目录即边界；多代并存目录已删除 | 已采纳 2026-11-12 |
| [`ADR-003`](decisions/ADR-003-merge-aqi2-into-aqi.md) | `aqi2` 并入 `aqi`，单目录；边界改由模块职责承担 | 已采纳 2026-11-13 |

## 快照（只读）

| 文件 | 记什么 |
|---|---|
| [`archive/2026-10-28-takeover.md`](archive/2026-10-28-takeover.md) | 10-28 接手报告：代码地图、运行地图、冲突清单、风险排序 |
| [`archive/2026-10-28-notes/`](archive/2026-10-28-notes/) | 10-28/29 的研究、审计、路线与需求对照（20 篇 + 目录说明） |
| [`archive/2026-10-31-architecture/`](archive/2026-10-31-architecture/) | 10-31 架构审计（只留总览与目标设计；逐文件表已删，见该目录 README） |
| [`archive/2026-11-03-ledger.md`](archive/2026-11-03-ledger.md) | 10-28→11-03 的追加式需求台账（冻结，不再追加） |
| [`archive/2026-11-04-audit.md`](archive/2026-11-04-audit.md) | 11-04 只读审计：拓扑、真相源、乱点、测试 |
| [`archive/2026-11-06-life-stages/`](archive/2026-11-06-life-stages/) | 阶段0至1f-2b-2h的新角色隔离、预算、可靠经历与动作反思交付记录（冻结快照） |

## 新文档怎么加

1. 先问：这是不是“不变量”？不是就写在对话或 commit message 里，不落文件。
2. 是的话，归到上面的活文档或决策里，**不要新建第三套平行说明**。
3. 加完在 `docs/README.md` 登记一行；`python3 tools/check_docs.py` 会检查可达性与链接。
4. 快照一律进 `docs/archive/YYYY-MM-DD-<topic>/`，由目录 README 写日期、来源、“不再维护”。
