# mud/aqi/mind/workspace.py

> `aqi.mind.workspace` · 159 行 · 状态 live · 最后提交 2026-10-28 16:50

多通道注意力：游戏 / QQ / 内心各自有焦点，全局只广播，不跨通道抢占。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 15 | `_blank` | `()` | — | — | mud/aqi/mind/workspace.py:18 _migrate | prod |
| 18 | `_migrate` | `(d)` | 旧格式 {focus:{kind...}} → 对应通道。 | mud/aqi/mind/workspace.py:15 _blank | mud/aqi/mind/workspace.py:31 _load | internal |
| 31 | `_load` | `()` | — | mud/aqi/mind/workspace.py:18 _migrate, mud/aqi/core/runtime.py:50 load | mud/aqi/mind/workspace.py:67 offer, mud/aqi/mind/workspace.py:85 broadcast, mud/aqi/mind/workspace.py:89 focus, mud/aqi/mind/workspace.py:122 tick, mud/aqi/mind/workspace.py:146 release | prod |
| 34 | `_prune` | `(ch, now)` | — | — | mud/aqi/mind/workspace.py:52 _offer, mud/aqi/mind/workspace.py:74 _broadcast, mud/aqi/mind/workspace.py:89 focus | internal |
| 46 | `_score` | `(it)` | — | — | mud/aqi/mind/workspace.py:52 _offer, mud/aqi/mind/workspace.py:74 _broadcast, mud/aqi/mind/workspace.py:122 tick | prod |
| 49 | `_channel` | `(d, name)` | — | — | mud/aqi/mind/workspace.py:52 _offer, mud/aqi/mind/workspace.py:122 tick | internal |
| 52 | `_offer` | `(d, name, text, score, source, ttl, why)` | — | mud/aqi/mind/workspace.py:34 _prune, mud/aqi/mind/workspace.py:49 _channel, mud/aqi/mind/workspace.py:46 _score, mud/aqi/mind/workspace.py:74 _broadcast | mud/aqi/mind/workspace.py:67 offer | internal |
| 67 | `offer` | `(kind, text, score, source, ttl, why)` | 只投递到某个通道，不抢别的通道的焦点。 | mud/aqi/mind/workspace.py:31 _load, mud/aqi/mind/workspace.py:52 _offer, mud/aqi/core/runtime.py:63 save | mud/aqi/game/events.py:3 publish_action, mud/aqi/social/qq_context.py:57 workspace_view, mud/tests/test_core.py:754 test_workspace | prod |
| 74 | `_broadcast` | `(d, now)` | — | mud/aqi/mind/workspace.py:34 _prune, mud/aqi/mind/workspace.py:46 _score | mud/aqi/mind/workspace.py:52 _offer, mud/aqi/mind/workspace.py:85 broadcast, mud/aqi/mind/workspace.py:122 tick, mud/aqi/mind/workspace.py:146 release | internal |
| 85 | `broadcast` | `()` | — | mud/aqi/mind/workspace.py:31 _load, mud/aqi/mind/workspace.py:74 _broadcast | mud/aqi/mind/workspace.py:89 focus, mud/aqi/mind/workspace.py:153 brief, mud/aqi/mind/context.py:158 _b_broadcast, mud/aqi/mind/selfstate.py:356 brief, mud/tests/test_core.py:754 test_workspace | prod |
| 89 | `focus` | `(name)` | — | mud/aqi/mind/workspace.py:31 _load, mud/aqi/mind/workspace.py:34 _prune, mud/aqi/mind/workspace.py:85 broadcast | mud/aqi/mind/workspace.py:153 brief, mud/tests/test_core.py:754 test_workspace | prod |
| 96 | `_mud_candidates` | `(state, world, now, qq)` | — | mud/aqi/mind/attention.py:43 candidates, mud/aqi/mind/intentions.py:172 current, mud/aqi/mind/plan.py:44 active, mud/aqi/mind/info.py:18 gaps | mud/aqi/mind/workspace.py:122 tick | internal |
| 122 | `tick` | `(state, world, qq)` | 每个决策周期：只刷新本进程所属通道（默认 mud），并重算广播。 | mud/aqi/mind/workspace.py:31 _load, mud/aqi/mind/workspace.py:96 _mud_candidates, mud/aqi/mind/workspace.py:49 _channel, mud/aqi/mind/workspace.py:46 _score, mud/aqi/mind/workspace.py:74 _broadcast, mud/aqi/core/runtime.py:63 save | mud/brain.py:215 _decide | prod |
| 146 | `release` | `(name)` | — | mud/aqi/mind/workspace.py:31 _load, mud/aqi/mind/workspace.py:74 _broadcast, mud/aqi/core/runtime.py:63 save | plugins/astrbot_plugin_persona_live/main.py:764 PersonaLive.capture_intent | prod |
| 153 | `brief` | `(name)` | — | mud/aqi/mind/workspace.py:89 focus, mud/aqi/mind/workspace.py:85 broadcast | mud/aqi/social/qq_context.py:57 workspace_view | prod |

## import

- `sys`   (L6)
- `time`   (L6)
- `aqi.core` runtime  (L8)
- `aqi.mind` attention  (L97)
- `aqi.mind` intentions  (L97)
- `aqi.mind` plan  (L97)
- `aqi.mind` info  (L97)