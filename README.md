# 阿栖

一个在《北大侠客行》里活着、同时在 QQ 群里说话的 AI。

> 接手/排查先看 [`TAKEOVER.md`](TAKEOVER.md) 与 [`mud/REQUIREMENTS_LEDGER.md`](mud/REQUIREMENTS_LEDGER.md)。  
> 本文件是运行手册；当前运行态的准确快照在 TAKEOVER，不在历史文档的 ✅ 里。

## 事实来源

**代码是唯一的事实。** 本文件只记运行方式，不解释实现；实现看代码和 `mud/tests/test_core.py`。

## 跑起来

```bash
bash /opt/qqbot/boot_all.sh          # 全量拉起（手机重启后用）
bash /opt/qqbot/ops.sh status        # 体检
bash /opt/qqbot/ops.sh restart       # 重启 MUD 会话
```

顺序不可乱：Xvfb → QQ/NapCat → 嵌入 :8765 → AstrBot → MUD 会话 → 保活/守护/面板。
`brain.py` 导入期读 AstrBot 配置，AstrBot 必须先起。
改 `session.py` 前先停 `daemon` 和 `keepalive`。

## 端口与日志

| 东西 | 位置 |
|---|---|
| AstrBot | :6185 / :6199，日志 `/tmp/astrbot.log` |
| 嵌入服务 | :8765，日志 `/tmp/emb_server.log` |
| 面板 | :8770 |
| MUD 会话 | 输出 `/tmp/mud_session.log`，输入 `/tmp/mud_in.txt` |
| 内核 | `/tmp/brain.log`，用量 `/tmp/token_usage.jsonl` |

## 记忆

`data/store.db`（SQLite）：facts / events / skills / self / actions / notes，混合检索（关键词+向量+激活）。

## 改代码前

```bash
cd /opt/qqbot/mud && python3 tests/test_core.py    # 必须全绿
python3 audit.py                                    # 死代码 / 孤儿文件 / 漂移
python3 smoke.py                                    # 能力体检
```

提交用 `cd /opt/qqbot && bash ops.sh snapshot "说明"`（会自动跑测试）。

## 群聊时机

接话时机由第三方插件 **AngelHeart**（`/opt/astrbot/data/plugins/astrbot_plugin_angel_heart`）负责：
两态参与（离场/在场）+ 秘书巡检 + 边界替换 + 精力。配置在
`/opt/astrbot/data/config/astrbot_plugin_angel_heart_config.json`，秘书模型填 `analyzer_model`。

- 我们自己的 `persona_live.group_live` 已停用（避免两套抢话），只保留人格注入和命令
- linxi 的概率唤醒已关，避免重复回复
- 重装/更新：`bash /opt/qqbot/install_plugins.sh`

## MCP：身体接口

`mud/mcp_server.py` 把她的 MUD 身体暴露成 MCP 工具（stdio JSON-RPC）：

- `mud_perceive(full)` — 处境
- `mud_act(cmd)` — 动作与原始回显
- `mud_recent(n)` — 最近的经历

这样任何 DSH/agent 都能驱动她，参照 qq-bridge 的"一个 agent 两个世界"路线。

## 统一 agent（迁移中）

目标：一个 agent 同时拥有两个世界，参照 qq-bridge。

| 阶段 | 内容 | 状态 |
|---|---|---|
| 1 | `mud/mcp_server.py`：身体（perceive/act/recent） | 完成 |
| 2 | `mud/mcp_qq.py`：QQ（status/recent/send，白名单+限速） | 完成 |
| 3 | 把两个 MCP 注册进 DSH，起一个常驻 agent，人格与记忆放在 `core.store` | 待做 |
| 4 | 退役 `brain.py` 与 AstrBot 双管线 | 待做 |

阶段 3 的代价：常驻 agent 每轮带全套上下文，成本高于现在的分管线，需要先做预算与裁剪。

## 阶段 3 试点：让外部 DSH agent 驱动她

```bash
KEY=$(python3 -c "import json;c=json.load(open('/opt/astrbot/data/cmd_config.json',encoding='utf-8-sig'));print({x['id']:x for x in c['provider_sources']}['deepseek_source']['key'][0])")
DEEPSEEK_API_KEY="$KEY" dsh headless --patch /opt/qqbot/mud/dsh_mud_mcp.yml \
  "用 aqi-mud 的 mud_perceive 看一眼阿栖在哪、缺什么"
```

`mud/dsh_mud_mcp.yml` 只挂 MUD MCP（不含 QQ），是受控试点。
已验证：外部 agent 能调用 `mud_perceive` / `mud_act`，读到房间、出口、数值并正确复述。

### 双世界试点（MUD + QQ）

`mud/dsh_both_mcp.yml` 同时挂 `aqi-mud` 和 `aqi-qq`。实测任务：

> 读群 + 看她处境 + 判断该不该说话（不发消息）

产出判断：「此刻不该说话，群里在围观她；她水只剩 80/300、极度疲倦，先喝水备粮再进镇找活」。

用量：试点会话约 14k 输入 / 765 输出，**约 ¥0.011 一次**（空闲价）。
记账：`python3 mud/pilot_usage.py` 后运行 `python3 mud/budget.py`（试点单独一栏）。

## 代码结构（2026-10-27 重构）

```
mud/
├── aqi/core/     存储(store)、插件注册(registry)、认知回路(loop)、模型入口(llmcfg)
├── aqi/body/     身体：canon 归一化 / capture 切段 / parse 解析 / state 契约 / effects 判效 / body 接口
├── aqi/memory/   记忆：knowledge / memories / selfmodel / actions / memory_os / consolidate
├── aqi/mind/     心智：drives / policy / chain / route / wm / attention / objectives / plan / status / mind / worldmap
├── aqi/social/   社交：people / affect / anomaly / notable
├── plugins/      可插拔行为（钩子由 core.registry 调度）
├── tests/        回归测试（入口只测 aqi.*）
└── *.py          入口与工具（brain / 守护脚本用 / MCP / 评测），不放业务逻辑
```

原则：**入口薄、域内聚、跨域只走 aqi 包路径**；新增能力先建插件，再考虑改内核。

## 运行态与技能

- `aqi/core/runtime.py`：world / state / map / affect / objectives 的**原子读写**（tmp+rename+文件锁）
- 技能已并入 `store.skills`；旧的 `skills.json` 已归档到 `mud/archive/`
- 状态写入统一走 runtime，避免 brain / 插件 / 试点并发写坏文件

## AngelHeart 补丁

第三方群聊插件更新会覆盖本地修复。重装后运行：

```bash
python3 /opt/qqbot/patches/apply_angel_heart_fixes.py
```

包含：秘书调用 45s 超时、秘书锁 90s 自愈、工作账本 90s 超时；配置快照在 `patches/angel_heart_config.json`。
