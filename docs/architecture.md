# 项目架构（2026-10-27 重整）

## 三层

```
内核 kernel         brain.py        只负责循环：观察→决策→行动→记账
核心 core/          store.py        统一记忆存储（SQLite，唯一真相）
                    bus.py          事件总线
                    registry.py     插件发现/加载/调度/隔离
插件 plugins/       每个能力一个目录：plugin.json + main.py
数据                data/store.db   所有"记得的东西"
```

## 统一存储（core.store）

一个 SQLite 表 `docs`，用 **命名空间** 区分种类：

| ns | 内容 | 对应旧文件 |
|---|---|---|
| `facts` | 知识（规则/价格/提示） | knowledge.jsonl |
| `events` | 情景记忆（做过什么） | memories.jsonl / notes.jsonl |
| `skills` | 程序性记忆（命令与成败） | skills.json |
| `notes` | 观察到的价格/货物/对话 | notes.jsonl |
| `self` | 自省笔记 / 性格 / 人格状态 | self.md / state.json |

每条记录带：`conf`（置信度）、`importance`（重要性）、`access`（访问时间列表）、`status`（active/suspect/invalid）、`supersedes`（被谁取代）。

查询排序（**混合检索**）：`0.35×关键词相关 + 0.35×向量相似 + 0.15×激活 + 0.15×重要性`

- 向量：本地嵌入服务（127.0.0.1:8765，potion-multilingual-128M，256 维）
- 老库自动补列（`ALTER TABLE ... ADD COLUMN embedding`）
- 补向量脚本：`embed_backfill.py`（分批、幂等）
- LivingMemory 的历史记忆已并入 `events`（232 条）

**规则：以后任何"要记住的东西"都必须进 core.store，不许再新建 JSONL。**

## 插件规范

`plugins/<name>/plugin.json`：

```json
{"name":"notable_facts","version":"1.0","kind":"perception","priority":50,
 "enabled":true,"hooks":["on_action"],"desc":"..."}
```

可用钩子：`on_start on_tick on_observe on_action on_chat recall tools on_stop`

- 内核按 `priority` 从小到大调度
- 单个插件抛异常只记录、不中断内核
- 插件之间只通过 `ctx` 与 `core.bus` 通信

## 迁移状态

| 模块 | 现状 |
|---|---|
| notable（信息抽取） | ✅ 已变成插件 `plugins/notable_facts` |
| knowledge / memories | ✅ 已改为 core.store 适配器（API 不变） |
| skills | 🔶 已迁入 store，代码仍读写 JSON |
| drives / policy / chain | ✅ 插件 `drives_policy` |
| worldmap | ✅ 插件 `worldmap_memory` |
| skills | ✅ 插件 `skills_memory`（同时镜像进 store） |
| affect | ✅ 插件 `affect_react` |
| anomaly | ✅ 插件 `anomaly_watch` |
| 人格（self.md / state.json） | ✅ 已镜像进 store 的 `self` 命名空间（note/trait/state） |
| mind（决策） | 仍在内核（它的输出是动作，暂不做插件） |

## 新增能力的方式

1. 在 `plugins/` 下建目录，写 `plugin.json` + `main.py`
2. 实现需要的钩子
3. 加测试到 `tests/`
4. **不改内核**

## 维护纪律

- 提交前 `tests/test_core.py` 必须全绿（`ops.sh snapshot` 已强制）
- 每轮跑 `smoke.py`，能力红灯要处理
- 新增存储 → core.store；新增能力 → 插件；关键约束 → 代码，不进提示词

## 知识从哪来（重要原则）

| 来源 | 谁提供 | 处理 |
|---|---|---|
| 游戏自己（`help <cmd>`、NPC 的话、货架） | 阿栖去问、去看 | 置信度最高，进 store 的 actions/facts |
| 她自己试出来的（成功/失败/状态变化） | 动作学习 | 中间，带 ok/fail 计数 |
| 我整理的游戏机制（源码/实测） | 开发 | 标注来源，可被她推翻 |
| 通用常识（钱、饥渴、买卖） | 开发 | 最少、只放人类共有部分 |

**不要替她理解世界**：命令行含义以 `help` 为准，我的整理只是参考，且允许出错、允许被现实推翻。
