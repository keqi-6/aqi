# 阿栖架构文档包（只读审计 + 目标设计）

> **已归档（2026-11-05）**：整包移入 `docs/archive/`，不再维护；现状以代码、`git log`、`mud/svc.py status` 为准。
> 包内 `01/02/03` 是生成时的规则副本，只为快照完整性与链接可达而保留；现行规则见 [`docs/rules/`](../../rules/)。
>
> 生成时间：2026-10-31。**没有修改 `/opt/qqbot` 任何文件。**
> 所有当前架构结论来自源码、`git log`/`git blame`、运行态 JSON/日志/`store.db` 时间戳。

## 先看哪一份

| 文档 | 内容 |
|---|---|
| [`00-current-overview.md`](00-current-overview.md) | 当前分层、入口、主链、真相源、结构性问题 |
| [`current/INDEX.md`](current/INDEX.md) | **259 个生产文件**，逐文件逐函数表：签名、作用、调用谁、被谁调用、状态 |
| [`current/00-dependencies.md`](current/00-dependencies.md) | 模块 import 边与唯一的环 |
| [`current/functions_status.tsv`](current/functions_status.tsv) | 2,394 个非 dunder 函数的状态/异常计数总表 |
| [`current/module_evidence.tsv`](current/module_evidence.tsv) | 259 个模块的最后提交、最后运行证据、写入产物 |
| [`01-target-overview.md`](01-target-overview.md) | 目标架构：原则、运行时拓扑、状态所有权、迁移批次、语言决策 |
| [`target/INDEX.md`](target/INDEX.md) | **目标 55 文件 / 291 函数**，逐文件逐函数表（签名、作用、调用、被调用） |

## 语言结论

保留 **Python 3.12**，不换语言。原因：AstrBot 插件宿主只加载 Python；MUD/GBK/LLM/SQLite 生态成熟；换语言会把 23,586 行可用领域代码全部重做。用强约束子集（dataclass/Protocol/显式依赖/无裸 except/import-linter/ruff/mypy）解决“脏”，而不是换语法。未来只把 `aqi/body` 抽成独立 daemon 时再考虑 Rust/Go。

## 当前架构一句话

能跑，但不是一个收口的系统：MUD 与 QQ 是两个生成入口；上下文靠 `parts.append` 与 96 键 `world.json`；`aqi2`、`utility`、`survival`、`habits_runner` 等模块从未接入主链；830 个 broad except 让失败表现为安静；最后一次有记录的全量测试停在 10-27，之后 568 个提交。

## 目标架构一句话

一个 `mind` 进程、一个 `EventLog`、一个 `SessionStore`、一个 `ContextRegistry`、一个生成入口；QQ/MUD 只是事件源与投递器；记忆有索引和 read/write/forget 工具；沉默是一等结果；派生值不落盘；每个文件/函数都有明确调用方。

## 精度边界

- 当前文档的“调用/被调用”是静态 AST 解析：解析出 3,315 条项目内调用边；库调用、`obj.method()` 动态调用、反射/插件注册不强行归因。
- 函数状态是静态可达性标签；`dead` 原始 81 个，排除框架钩子/HTTP handler/legacy 后，人工确认 30 个。
- 目标文档是设计，不是已实现代码；函数表用于评审与拆分任务，不代表仓库里已存在这些文件。
- 测试目录（208 文件）未逐文件生成文档；它们不在产品调用图里。
