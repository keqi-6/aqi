---
name: aqi-learning-gate
description: "Use before ANY code change in the 阿栖 project (/opt/qqbot) — editing, fixing, refactoring, adding a module, changing behavior, or touching data formats. Enforces three-tier analysis: source code, at least two mature reference implementations from actual source, and controlled in-game/chat experiments; plus history, primary docs, and a proven method/skill before implementation. Triggers: any proposed edit in this repo, 'fix this', 'add this', 'refactor this', 'just a small change'."
user-invocable: true
---

# 阿栖学习门槛（Learning Gate）

## 铁律

**没有学习简报，不许改代码。** 这不是“先看一眼”，而是和测试、编译同级的硬门槛。

如果你已经打开编辑器准备改，先停下：你还没完成本 skill。

## 触发范围

`/opt/qqbot` 内任何会改变行为的操作：

- 修改/新增/删除 Python、shell、配置、数据 schema；
- 修 bug、重构、调 prompt、改阈值、改插件；
- “很小的改动”“只是加个字段”同样适用。

纯错别字/格式调整可以只写一行说明，但仍要读目标文件。

## 三档分析 + 历史 + 两判断

在写第一行实现前，必须交出三档分析；历史/方法/ADR/验证仍是硬门槛：

| 档/源 | 必须做到 | 不合格 |
|---|---|---|
| 1. 源码分析 | 读完相关模块、调用方、测试、状态文件；游戏机制再读游戏源码/一手资料；给出 `file:line` | 只 grep 一次、只看函数名、只读 README |
| 2. 优秀参考项目分析 | 至少 2 个成熟项目的**实际源码**，钉 commit；写清它怎么解决 | 只读 README/博客、只搜不读、拿概念当实现 |
| 3. 实验分析 | 真实游戏/群聊的受控实验：假设、命令、raw、分类、反例、样本量、状态前后 | 只跑一次、只看成功样本、凭源码推断实际反馈 |
| 历史 | 查当前/旧会话原话 + `git log` / `git show`；确认是否做过、回退过、静默丢过 | 不看 revert、不看旧需求 |

**三档不一致时以实验为准**，并记录源码/服务器差异；实验不能替代历史/方法/ADR/验证。

两个判断：

- **方法/skill**：先查已装 skill；有公认方法就用（SDD/spec-kit、superpowers、codebase-analysis、code-archaeologist），缺什么再装。不要自己临时发明流程。
- **迁移判断**：逐条写“抄什么 / 改什么 / 拒绝什么 / 为什么”。不能只说“参考了”。

## 学习简报模板（写在对话里，不新增文档）

```text
## Learning brief: <任务>（R#/M#）

### 1. 源码分析
- 文件/函数/调用方/测试/真相源：path:line
- 游戏源码/一手资料：
- 现状与缺口：

### 2. 历史
- 旧会话原话（时间/条号）：
- 相关 commit / revert / 静默丢失：

### 3. 优秀参考项目（≥2，钉 commit）
| 项目@commit | 具体文件:行 | 它怎么解决 | 抄/改/拒 |
|---|---|---|---|
| ... | ... | ... | ... |

### 4. 一手资料
- 官方文档/规范/论文/游戏源码：

### 5. 实验分析
- 假设：
- 命令/样本：
- raw（含噪声）：
- 分类/反例/状态前后：
- 结论：已证实 / 未证实 / 需要更多样本

### 6. 方法
- 加载/安装的 skill：
- 为什么是这套方法：

### 7. 决定（ADR）
- 背景：
- 选项 A/B：
- 选择与理由：
- 后果/风险：

### 8. 验证
- 单测：
- 真实样本：
- 回滚条件：
```

## 实现门槛

只有同时满足以下条件，才允许第一次 `edit` / `write`：

- [ ] 简报的 1–8 节都有内容，且路径/行号/commit 可核验；
- [ ] 至少 2 个外部项目的源码被实际读过（不是只看搜索摘要）；
- [ ] 游戏机制有真实实验记录：raw、反例、状态前后，不是只看源码；
- [ ] 方法/skill 已加载或已安装；
- [ ] 有可执行的验证方案（测试 + 真实样本）；
- [ ] 如果与旧实现冲突，写清“为什么退役/复用/改造”。

## 常见借口（全部不成立）

| 借口 | 现实 |
|---|---|
| “这个改动很简单” | 简单改动也会静默丢能力；先读调用方和测试 |
| “我知道怎么做” | 你知道的是通用模式，不是这个项目的真相源 |
| “先写再补学习” | 顺序反了；补学习会变成给已写代码找理由 |
| “时间不够” | 回退和修 bug 更贵；至少做最小简报 |
| “只是修个 bug” | 先找根因；不读历史就会重复上次的错误 |
| “README 看过了” | README 不是实现；读源码/测试/状态 |
| “以前做过类似” | 查 git；以前可能已被 revert |
| “找不到标杆” | 说明检索范围，换关键词/换领域；找不到也要写“找不到”，不能跳过 |

## 红旗（出现任意一条就停）

- 还没写简报，已经开始改文件；
- 引用来源只有 README、博客、搜索摘要；
- 说不出两个具体项目的具体文件；
- 决定理由是“我觉得/通常/应该”；
- 没有测试/真实样本计划；
- 没有游戏实验就断言“机制就是这样”；
- 只挑成功样本，不记录失败/未知/不在场/限速/状态变化；
- 没有检查 `git log` 里的 revert；
- 打算新建模块，但没证明现有模块不能改。

## 方法选择（按任务）

- **非平凡功能/重构**：先 SDD（constitution → spec → plan → tasks → implement），用 spec-kit 的产物链（参考副本 `/opt/skills-src/spec-kit@222a973`）；再用 superpowers 的 `writing-plans` / TDD / `verification-before-completion`。
- **读现有代码**：`codebase-analysis`（强制 `file:line` 证据）。
- **查历史/回退/热点**：`code-archaeologist`。
- **外部标杆**：优先读源码 + 测试；记录 commit；不把“项目存在”当“方法可用”。
- **游戏机制/命令反馈**：先读游戏源码，再做真机受控实验矩阵（成功/失败/未知/不在场/限速/重复/状态变化/多 NPC），最后才设计；不能按个例打补丁。
- **需要新 skill**：先搜索、看 stars/维护/许可证/实际 SKILL.md；安装后先在小任务验证，不直接用于关键路径。

## 记录

- 简报写在对话里；不要为此新建维护型文档。
- commit message 带 `R#/M#` 和 `Learned from: repo@commit, path:line`。
- 如果学习后决定“不做”，也要留下简报和理由；这比硬写更有价值。
