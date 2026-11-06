# N.E.K.O：插件市场与记忆工程研究档案

> 研究日期：2026-11-06。钉住 `Project-N-E-K-O/N.E.K.O@6a76e75`（2026-11-06）。
> 结论先行：**它是“上位参照系”，不是阿栖的“上位替代”。** 可拆插件契约、记忆证据链、outbox、作用域记忆；不搬整套运行时。
> 本文只记录可核验的来源与结论；上游改动后以源码为准。

## 1. 它是什么

N.E.K.O（Networked Emotional Kknowledging Organism）是 Apache-2.0 的桌面陪伴 Agent：实时语音/视觉、Live2D/VRM、长期记忆、主动聊天、游戏陪玩、插件市场、Steam 分发。仓库 3.2k stars、369 个依赖、Python 3.11；核心非测试 Python 约 39.6 万行、825 个文件（`find` 统计，不含 tests）。

它的身体是**桌面 + 语音 + 头像 + Steam**，不是 MUD/QQ 文本。阿栖的身体是《北大侠客行》加 QQ 群；换宿主不是升级，是把“同一个她活在两个世界”拆掉重造。

## 2. 运行时架构

三个 FastAPI/Uvicorn 服务，用 ZeroMQ 连接（`docs/architecture/three-servers.md`）：

| 服务 | 端口 | 职责 |
|---|---|---|
| Main Server | 48911 | 浏览器页、REST/WS、每个角色的 `LLMSessionManager`、实时/文本模型、TTS、角色运行时 |
| Memory Server | 48912 | 每角色持久记忆：`recent.json`、`time_indexed.db`、`facts.json`、`reflections.json`、`persona.json`、`pinned_facts.json`、`outbox.ndjson` |
| Agent Server | 48915 / 48916 | 任务评估与路由、computer/browser/OpenClaw/用户插件通道、内嵌插件服务 |

ZeroMQ：Main→Agent 的会话事件、可靠 `analyze_request` 队列、Agent→Main 的 ACK/结果。Agent→Main 没有 HTTP 回退。

关键判断：这套三服务 + ZMQ 对“单机、单用户、单角色”的阿栖是过度设计；对 N.E.K.O 的多角色、桌面 UI、语音会话是合理的。

## 3. 插件市场：值得看的是一条链，不是一个页面

### 3.1 包与身份

`.neko-plugin` / `.neko-bundle` 都是 ZIP：

```text
manifest.toml        # schema_version / package_type / id / version
metadata.toml        # payload hash + source
sign.toml            # 可选 ed25519；unsigned 不视为 invalid
payload/plugins/<id>/plugin.toml
payload/profiles/    # 可移植配置层
```

Python 依赖必须 vendor 到插件自己的 `vendor/`，不能装进共享解释器；`requirements.txt` 不支持。规则见 `plugin/neko_plugin_cli/docs/package-format.md:85-212`。

### 3.2 安装事务

`POST /plugin-cli/install-plan` 把一次安装判成 `install / upgrade / reinstall / downgrade / override_builtin / blocked`，返回确认 token；`install` 会重建 plan 再落盘。另有：

- 原子替换、失败回滚（`plugin/server/application/plugins/installation_transactions/`）；
- ownership 与卸载清理（`ownership.py`、`uninstall.py`）；
- manual takeover 快照（`manual_takeover.py`）；
- 来源切换与来源追踪（`source_switch.py`、`install_source/`）。

这套“先出计划、再确认、再事务替换”的流程，比“下载 zip 解压”成熟一个量级。

### 3.3 信任链

市场服务端不在仓库里，仓库只有客户端 bridge（`plugin/server/routes/market_bridge.py`，默认 `https://market.project-neko.cn`）。市场条目暴露：

- `package_sha256`、`payload_hash`；
- `verification_status` / `verification_summary`（示例：标准 GitHub Actions 发布证据已通过校验）；
- `status`（审核状态）、版本、下载量。

这是**来源与构建可信**，不是**行为安全**。`sign.toml` 是可选的，unsigned 包仍可安装；真正的执行安全不能靠市场校验。

### 3.4 运行时隔离

每个插件是独立 `multiprocessing.Process`（POSIX fork / Windows spawn），4 路 ZMQ 通道，有生命周期、entry watchdog、`PluginStore`、只读 bus、UI manifest。见 `plugin/core/host.py:1880-1930`。

但它是**同 UID 的 Python 进程**：全库没有 seccomp/bwrap/landlock/rlimit（`grep` 未检出）。插件代码可读写用户目录；进程隔离只防崩溃/阻塞，不防恶意。市场审核也不是沙箱。

### 3.5 模型接口

`@plugin_entry`（管理器/跨插件调用）与 `@llm_tool`（模型可见，JSON Schema）是分开的。`@llm_tool` 在启动时注册成保留前缀 `__llm_tool__{name}` 的动态入口，主服务通过 HTTP callback 调回插件，复用 entry 的 run isolation、取消、超时和结果封装。见 `plugin/sdk/plugin/llm_tool.py:1-33` 与 `docs/zh-CN/plugins/tool-calling.md`。

这个拆分值得抄：**“人能调的入口”和“模型能调的工具有不同的契约”**，不要在 `capabilities` 里混成一锅。

### 3.6 适配器

Adapter 把外部协议（MCP、NoneBot 等）桥进插件调用，管线是 `Normalizer → PolicyEngine → RouteEngine → PluginInvoker → Serializer`（`docs/zh-CN/plugins/advanced.md:1-30`）。它是“外部协议 → 插件入口”的网关，不是让外部协议驱动主循环。

### 3.7 市场数据

2026-11-06 查询 `market.project-neko.cn/api/v1/plugins`：**134 个插件**。QQ 相关 6 个；`qq_auto_reply` 172 次下载，`qqbetter_auto_reply` 0。QQ 自动回复插件已于 2026-09-28 移出主仓（#2996，见 `docs/design/visit-infrastructure.md:382`），主仓没有 QQ 身体。

## 4. 记忆工程：第二块值得抄的

`docs/architecture/memory-system.md` 把记忆分成三层域（formative / social / experiential）× 五层（recent → summary → fact → reflection → model）。对阿栖真正有用的是四个机制：

1. **证据分**：reinforcement / disputation 两套计数，各自按半衰期衰减；净分决定 `pending → confirmed → promoted/denied/archived`。见 `memory/evidence.py:125-180`。阿栖现在只有单边 `conf`（`mud/aqi/memory/facade.py` 的 `adjust_conf`），没有“被否认会掉、久不确认会衰减”。
2. **Outbox**：每角色 append-only `outbox.ndjson`，pending/done 按 `op_id` 配对；重启扫描未完成项重放，handler 必须幂等。见 `memory/outbox.py:15-40`。阿栖的 JSON 状态 + 夜间整理正缺崩溃恢复层。
3. **作用域主体**：`participant('qq', uid)` / `group_participant('qq', gid, uid)`，记忆按人/群隔离（`memory/scopes.py` 与 `docs/design/visit-infrastructure.md`）。对应阿栖的群记忆与 QQ 关系。
4. **带预算的上下文渲染 + 混合召回**：pinned facts 600 token、persona/reflection 预算、recent 原文；召回是 BM25 + 可选本地 ONNX 向量，RRF 融合，热路径不加 LLM rerank。

另有一个小机制：主动聊天用 BM25 反重复语料，主题词 IDF 高、常用词 IDF 低，避免“老虎又来了”（`memory/anti_repeat.py`）。

## 5. 与阿栖的匹配

| 维度 | N.E.K.O | 阿栖 | 判断 |
|---|---|---|---|
| 身体 | 桌面/语音/Live2D/Steam | MUD 文本 + QQ 群 | 不可换 |
| 认知 | 会话 turn + 主动触发 + agent 路由 | 单 tick + 注意力瓶颈 | 不同范式 |
| 记忆对象 | 主人/关系/人设 | 世界事实/技能/教训/关系 | 只借证据层 |
| 扩展 | 134 插件市场 | 10 个进程内 hook | 借契约，不必建市场 |
| 运行时 | 3 服务 + ZMQ + 369 依赖 | 单进程 + stdlib | 不搬 |

**可移植**：证据分/衰减、outbox、作用域记忆、entry/tool 分离、安装事务（若做插件生态）、反重复 BM25。

**不可移植**：三服务 + ZMQ、全权限插件进程、中心化市场/账号/遥测、369 依赖、Python 3.11 精确 pin、Live2D/语音栈。

**接入成 N.E.K.O 插件**：技术上可行（adapter/plugin + `@llm_tool`），但会把阿栖的单写者、单身体拆成两套生命周期，撞上 03 §2.2 与 02 的“禁止第二身体”。不做。

## 6. 如果将来做插件生态

只抄契约，不建市场服务：

1. `manifest` 固定 id/version/type，`metadata` 带 payload hash；
2. 安装先 plan，再确认 token，再事务替换；有 ownership/卸载/回滚；
3. 第三方代码进程隔离；如果做不到 OS 级隔离，就不开放第三方执行；
4. 入口与模型工具分开；
5. 发布证据（CI + hash）比“签名可选”更重要。

## 7. 复现与证据

```bash
git clone --filter=blob:none https://github.com/Project-N-E-K-O/N.E.K.O.git
cd N.E.K.O && git checkout 6a76e75
```

优先读：

- `docs/architecture/three-servers.md`、`docs/architecture/memory-system.md`、`docs/architecture/agent-system.md`
- `plugin/neko_plugin_cli/docs/package-format.md`
- `plugin/core/host.py`、`plugin/sdk/plugin/llm_tool.py`
- `plugin/server/routes/market_bridge.py`、`plugin/server/application/plugins/installation_transactions/`
- `memory/evidence.py`、`memory/outbox.py`、`memory/anti_repeat.py`

市场数据是 2026-11-06 的快照；会变。

## 8. 未决问题

- 市场审核的实际深度（人工 review？自动扫描？）仓库内看不到。
- 插件进程的资源上限（CPU/内存/文件描述符）没有统一限制；只有 entry 超时。
- 记忆证据分的阈值/半衰期在 `config/memory_settings.py`，是调参，不是架构不变量。
- 许可证是 Apache-2.0；若移植代码，保留 NOTICE 与版权头，但优先按阿栖的层重写。
