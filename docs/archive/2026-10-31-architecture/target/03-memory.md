# 目标架构：memory

> 设计文档，非实现。每个函数列出签名、作用、调用、被调用。

## `aqi/memory/api.py`

唯一记忆门面；所有读写都走这里。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `write` | `(ns, text, *, world, visibility, source, refs, importance, meta) -> int` | 校验 ns/隐私；按 text 去重 | memory_api._conn, memory_api._validate | behavior.record, hygiene.repair, intentions._upsert, intentions.add, learn.learn_action, learn.learn_supply, memory_tools.write_entries, reflect.promote, reflect.summarize_day | fn |
| `read` | `(id: int) -> Entry | None` | 单条 | memory_api._conn | — | fn |
| `search` | `(query, *, ns, world, visibility, k=5) -> list[Hit]` | 混合检索：关键词+向量+激活 | memory_api._conn, memory_api._embed | behavior.lookup, mcp.serve, memory_tools.build_index, memory_tools.read_entries, recall.recall | fn |
| `recent` | `(ns, n, world) -> list[Entry]` | 按 created 排 | memory_api._conn | — | fn |
| `invalidate` | `(id, reason) -> bool` | 唯一作废入口 | memory_api._conn | hygiene.repair, memory_tools.forget | fn |
| `related` | `(id, k=2) -> list[Hit]` | 向量近邻 | memory_api._conn | recall.recall | fn |
| `stats` | `() -> dict` | ns×status 计数 | memory_api._conn | — | fn |
| `_validate` | `(ns, visibility, world) -> None` | private 不得进 mud/group | errors.PolicyRejected | memory_api.write | fn |
| `_embed` | `(text: str) -> list[float] | None` | 调本地嵌入；失败返回 None | — | memory_api.search, reflect.consolidate | fn |
| `_conn` | `() -> sqlite3.Connection` | docs 表 schema/WAL | — | hygiene.audit, intentions._rows, memory_api.invalidate, memory_api.read, memory_api.recent, memory_api.related, memory_api.search, memory_api.stats, memory_api.write, recall.select_with_llm, reflect.cold_out, reflect.consolidate, reflect.promote | fn |

## `aqi/memory/tools.py`

索引 + read/write/forget 工具；airi 式按需记忆。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `build_index` | `(world, n=12) -> list[IndexEntry]` | facts/notes/self 按重要度×新近 | memory_api.search | view.build_view | fn |
| `render_index` | `(entries) -> str` | 每行 `name: desc` | — | providers.MemoryProvider.build | fn |
| `read_entries` | `(names, world, visibility) -> list[ReadResult]` | 名字→条目；不存在明确返回 | memory_api.search | — | fn |
| `write_entries` | `(drafts, world, visibility) -> list[WriteResult]` | 一条事实一条；同名更新 | memory_api.write | — | fn |
| `forget` | `(name, world, visibility) -> bool` | 只删自己的 | memory_api.invalidate | — | fn |
| `slug` | `(text: str) -> str` | 名字归一化 | — | — | fn |

## `aqi/memory/recall.py`

按处境召回；无 LLM 的检索与可选精选分开。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `recall` | `(query, k=5, world, visibility) -> list[Hit]` | 包 search + related | memory_api.related, memory_api.search | recall.context_pack, view.build_view | fn |
| `context_pack` | `(query, k=10, budget_chars=800) -> Pack` | 按预算打包 | recall.recall | providers.MemoryProvider.build | fn |
| `select_with_llm` | `(pack, situation, k=4) -> list[Pick]` | 同处境 10 分钟内复用缓存 | memory_api._conn | — | fn |

## `aqi/memory/reflect.py`

夜间整理唯一入口：降冷/蒸馏/晋升/合并。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `nightly` | `(now) -> ReflectReport` | 串行跑四步；每步独立错误上报 | reflect.cold_out, reflect.consolidate, reflect.promote, reflect.summarize_day | — | fn |
| `summarize_day` | `(world, day) -> list[str]` | 一天事件→3-6 条第一人称事实 | memory_api.write | reflect.nightly | fn |
| `promote` | `(world, k=8) -> list[str]` | 热事件晋升长期事实 | memory_api._conn, memory_api.write | reflect.nightly | fn |
| `cold_out` | `(days=14) -> int` | 低热旧事件降 importance | memory_api._conn | reflect.nightly | fn |
| `consolidate` | `() -> Report` | 去重/修 embedding/清坏行 | memory_api._conn, memory_api._embed | reflect.nightly | fn |

## `aqi/memory/hygiene.py`

只读审计 + 可控修复；默认 dry-run。

| 函数 | 签名 | 作用 | 调用 | 被调用 | 类型 |
|---|---|---|---|---|---|
| `audit` | `() -> dict` | 冲突/缺证据/数字串/重复计数 | memory_api._conn | — | fn |
| `repair` | `(report: dict, apply: bool = False) -> dict` | 只修明确项；apply=false 只报告 | memory_api.invalidate, memory_api.write | — | fn |
