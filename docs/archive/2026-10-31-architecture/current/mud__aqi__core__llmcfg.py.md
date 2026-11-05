# mud/aqi/core/llmcfg.py

> `aqi.core.llmcfg` · 62 行 · 状态 entry · 最后提交 2026-10-30 03:45

模型调用的唯一入口：配置、重试、计费都在这里。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 10 | `creds` | `()` | 懒加载配置；AstrBot 还没起来时返回 None，调用方自行降级。 | — | mud/aqi/social/research.py:7 search, mud/pilot_run.py:15 _key, mud/aqi/core/llmcfg.py:37 chat, mud/aqi/mind/understand.py:217 parse | prod |
| 25 | `log_usage` | `(module, usage, side)` | 记账一行。side=game（MUD 身体）/ chat（QQ 侧），决定它占哪份预算。 | — | mud/aqi/core/llmcfg.py:37 chat, mud/aqi2/tests/test_budget_side.py:70 test_usage_row_is_tagged_with_side | internal |
| 37 | `chat` | `(messages, temp, max_tokens, module, model, timeout, retries, side)` | 统一调用。返回文本；失败抛最后一次异常。 | mud/aqi/core/llmcfg.py:10 creds, mud/aqi/core/llmcfg.py:25 log_usage | mud/aqi/core/llmcfg.py:57 ask_system, mud/aqi/mind/mind.py:205 decide | prod |
| 57 | `ask_system` | `(system, user)` | — | mud/aqi/core/llmcfg.py:37 chat | mud/archive/plan.py:12 decompose, mud/aqi/mind/objectives.py:16 _llm, mud/probe_worlds.py:15 main, mud/brain.py:40 llm, mud/reflect3.py:44 llm, mud/aqi/social/chat_summary.py:39 _update, mud/aqi/social/group_memory.py:38 refresh, mud/spontaneous.py:40 compose | prod |

## import

- `json`   (L4)
- `time`   (L4)
- `urllib.request`   (L4)