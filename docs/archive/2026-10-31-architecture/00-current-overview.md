# 阿栖当前架构（只读审计，2026-10-31）

> 本目录是**对现状的逆向文档**，不是目标设计。所有结论来自 `/opt/qqbot` 当前代码与运行态，未修改项目文件。
> 逐文件逐函数表见 [`INDEX.md`](current/INDEX.md)；函数总表见 [`functions_status.tsv`](current/functions_status.tsv)；模块证据见 [`module_evidence.tsv`](current/module_evidence.tsv)。

## 0. 规模与方法

| 项 | 数值 |
|---|---|
| Python 文件 | 467（生产 259，测试 208） |
| 生产 / 测试代码 | 23,586 行 / 13,547 行 |
| 函数与方法 | 2,425（非 dunder 2,394） |
| 调用点 | 17,922；解析出项目内调用边 3,315 条，其余为库调用/动态调用 |
| Git 提交 | 682（2026-10-26 17:35 → 10-30 09:47 UTC） |
| 模块 import 边 | 637；强连通环 1 个（`mind/info ↔ mind/navigation`） |

方法：`ast` 全量解析（函数、签名、调用、import、异常、环境变量）+ 从 93 个生产入口做可达性 + `git log`/`git blame` + `world.json`/`store.db`/`bus.jsonl`/日志时间戳。

**边界**：函数表里的“调用/被调用”是静态解析；库调用与 `obj.method()` 动态调用不强行归因，标为未解析。逐文件表里的 `状态` 是静态可达性标签，不等同于语义正确。

## 1. 分层与真实职责

| 层 | 目录 | 文件 | 行数 | orphan/unreachable |
|---|---|---|---|---|
| 心智 | `mud/aqi/mind/` | 56 | 5,688 | 3 |
| 宿主/根 | `mud/`（brain、bus、daemon、svc…） | 32 | 2,793 | 2 |
| 社交/QQ | `mud/aqi/social/` | 36 | 2,419 | 3 |
| aqi2（CLI 重建） | `mud/aqi2/` | 29 | 2,345 | 14 |
| AstrBot 插件 | `plugins/` | 5 | 2,034 | 1 |
| 游戏回合 | `mud/aqi/game/` | 16 | 1,773 | 3 |
| 记忆 | `mud/aqi/memory/` | 16 | 1,663 | 1 |
| 内核 | `mud/aqi/core/` | 17 | 1,229 | 1 |
| legacy/archive | `legacy/`、`mud/legacy/`、`mud/archive/` | 18 | 1,130 | 0 |
| 根脚本 | `*.py`（healthcheck、panel、qr…） | 8 | 829 | 5 |
| 世界 | `mud/aqi/world/` | 4 | 746 | 2 |
| 身体 | `mud/aqi/body/` | 9 | 662 | 2 |
| 游戏插件 | `mud/plugins/` | 10 | 143 | 0 |
| 传输 | `mud/aqi/transport/` | 2 | 132 | 1 |

## 2. 入口与主链

### 2.1 启动顺序（`boot_all.sh`）

`Xvfb → QQ/NapCat（:3000 HTTP, :6199 WS） → 嵌入服务（:8765） → AstrBot（:6185/:6199） → MUD CLI 服务（`aqi2/cli_service.py`） → daemon → keepalive → watchdog → spont → panel`。

### 2.2 MUD 回合

```
daemon.sh (10/20min, wake 可提前)
  → aqi2/cli_brain.py:run
     → driver.acquire()（lease + token）
     → aqi2/cli.py:alive（真发 look）
     → brain.BODY = CLIBody()
     → brain.main(steps)
        → _observe_ctx（Observer → body.snapshot → worldmap.bind_room）
        → _refresh（core.loop 五阶段 → refresh.context/quest/social）
        → _decide（workspace.tick → reflexes → habits → context.build → turn.take）
             → mind.decide（63 字段 → 一次 LLM）
             → action_runner.run_commands（逐命令 send/observe/judge）
        → _record（turn_status → learning.* → selfstate.tick → _save_world）
        → 回合末 memory judge
```

### 2.3 QQ 回合

```
AstrBot 收到消息
  → PersonaLive.record_msg（bus.push、qq_mind、people.touch、wake.request）
  → PersonaLive.inject（拼 ~27 个 parts：selfstate、关系、记忆、群摘要、P3 屏幕…）
  → AstrBot 的 provider 生成正文
  → PersonaLive.fix_period（去句号、humanize、reconcile、output.prepare、qq_delivery.prepare、可选中段 owner）
  → AstrBot 发送
接话时机：第三方 AngelHeart（`group_live` 是空实现）。
```

### 2.4 其他宿主

- `inner_tick.py`：每 60s 更新 inner/selfstate/appraisal/intentions/commitments。
- `spontaneous.py`（`spont.sh`，20min）：直接 POST NapCat `:3000` 私聊，绕过 AstrBot。
- `watchdog.sh`：healthcheck + watchdog + inner 守护。
- `mcp_server.py` / `mcp_qq.py`：对外 MCP 身体/QQ 工具。

## 3. 真相源（现状）

| 事实 | 写入者 | 介质 | 备注 |
|---|---|---|---|
| 事件流 | `bus.push` | `bus.jsonl` | append-only；`bus.recent` 全文件扫描 |
| 记忆 | `store.put` / `facade` | `data/store.db` | facts/events/self/notes/skills/recipes/lessons/belief/intentions/plans/actions |
| 身体/世界/回合进程 | `brain._save_world` | `world.json` | 96 键，含大量派生/调试值 |
| 会话摘要 | `selfstate.tick` | `selfstate.json` | 与 `world.self_brief` 并存 |
| 情绪 | `affect` | `affect.json` | |
| 人物 | `people` | `people.json` | QQ 人 + MUD NPC 混存 |
| 群心智 | `qq_mind` | `qq_mind.json` | 正则话题/问题/气氛 |
| 注意力 | `workspace` | `workspace.json` | 每 tick 全量重算 |
| 计划 | `plan` / store `plans` | `world.plan` + DB | 两套 |

## 4. 函数级状态（静态）

| 状态 | 数量 | 说明 |
|---|---|---|
| `prod` | 840 | 被其他生产模块引用 |
| `internal` | 318 | 只在自身 live 模块内调用 |
| `test-only` | 42 | 只有测试引用 |
| `dead` | 81（人工确认 30） | 无静态引用；其余为框架钩子/HTTP handler/legacy |
| `hook` | 29 | 装饰器/宿主回调 |
| `test` | 1,084 | 测试函数 |

已确认死函数示例：`skills.retrieve`、`map.record_gate`、`utility.rank`、`habits_runner.fast/slow`、`aqi2/app.one_turn`、`qq_policy.interject_factor`、`chat_summary.refresh_all`、`group_style.refresh_phrases`、`info.known_food/known_bed`。
完整列表见 `functions_status.tsv` 与 `01-target-overview.md` 的清理清单。

## 5. 结构性缺陷（与重构直接相关）

1. **两套生成入口**：MUD 由 `mind.decide`；QQ 正文由 AstrBot provider。共享 store，不是同一次推理。
2. **上下文靠 `parts.append`**：`inject` 26 个 `except`、27 次 append；MUD 是 63 字段 dict；`mind/context.select` 的显著性只覆盖 18 块。
3. **`world.json` 96 键**：41 个键只写不读；派生值、缓存、UI 块、回合诊断混在一起。
4. **读路径写状态**：`inject → person_view → chat_summary.add`（写 buffer、起线程调 LLM）；`workspace_view → workspace.offer`（改 MUD 注意力）。
5. **平行实现**：aqi vs aqi2；`store.query` vs `skills.retrieve`；`workspace` vs `attention`；`needs` vs `drives` vs `homeostasis` vs `utility`；`selfstate` vs `world.self_brief`；`world.plan` vs store `plans`。
6. **静默失败**：830 个 `except Exception`，368 个 `except: pass`，181 个函数至少一处。
7. **验证假象**：`/tmp/selftest.log` 停在 10-27 14:06（40/40）；之后 568 个提交无全量测试记录。
8. **仓库历史隐私**：`e714276^` 的 `data/store.db` 有 1,604 条 docs；`people.json` 39 人；`bus.jsonl` 1,149 行。虽已从工作树删除，仍在 git 历史；远端私有（404）。

## 6. 阅读顺序

1. 本文件：分层/主链/真相源。
2. [`current/INDEX.md`](current/INDEX.md)：259 个生产文件，逐文件逐函数表（签名、作用、调用、被调用、状态）。
3. [`00-dependencies.md`](current/00-dependencies.md)：import 边与唯一环。
4. [`functions_status.tsv`](current/functions_status.tsv)：2,394 行函数总表。
5. [`module_evidence.tsv`](current/module_evidence.tsv)：259 个模块的最后提交/最后运行证据/写入产物。

> 注意：当前架构文档描述的是“代码现在是什么”，包括坏掉和没接线的部分；它不是应然设计。
