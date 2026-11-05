# mud/aqi/social/affect.py

> `aqi.social.affect` · 79 行 · 状态 entry · 最后提交 2026-10-30 04:50

情绪：Panksepp 式的基本情绪系统 + 旧的效价/唤醒（兼容）。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 19 | `_load` | `()` | — | mud/aqi/core/runtime.py:50 load | mud/aqi/social/affect.py:32 current | prod |
| 28 | `_save` | `(d)` | — | mud/aqi/core/runtime.py:63 save | mud/aqi/social/affect.py:41 apply, mud/aqi/social/affect.py:50 feel | prod |
| 32 | `current` | `()` | — | mud/aqi/social/affect.py:19 _load | mud/plugins/affect_react/main.py:7 on_action, mud/aqi/social/affect.py:41 apply, mud/aqi/social/affect.py:50 feel, mud/aqi/social/affect.py:59 dominant, mud/aqi/social/affect.py:64 tone, mud/spontaneous.py:64 main, mud/aqi/social/qq_context.py:78 practice_view, mud/aqi/mind/utility.py:88 considerations | prod |
| 41 | `apply` | `(dv, da, why)` | 兼容旧接口：只动效价/唤醒。 | mud/aqi/social/affect.py:32 current, mud/aqi/social/affect.py:28 _save | mud/plugins/anomaly_watch/main.py:3 on_tick, mud/plugins/affect_react/main.py:7 on_action, mud/aqi/mind/growth.py:19 note, mud/aqi/mind/appraise.py:46 apply, plugins/astrbot_plugin_persona_live/main.py:128 PersonaLive.inject | prod |
| 50 | `feel` | `(system, delta, why)` | 给某种基本情绪一个冲量。 | mud/aqi/social/affect.py:32 current, mud/aqi/social/affect.py:28 _save | mud/aqi/social/appraisal.py:6 check_group, mud/aqi/mind/growth.py:19 note, mud/aqi/mind/appraise.py:46 apply, mud/aqi/game/context_learning.py:4 learn_context, mud/aqi/social/commitments.py:160 expire_open, mud/tests/test_core.py:231 test_affect_systems, mud/aqi/game/learning.py:278 learn_appraisal, plugins/astrbot_plugin_persona_live/main.py:128 PersonaLive.inject | prod |
| 59 | `dominant` | `()` | — | mud/aqi/social/affect.py:32 current | mud/aqi/mind/context.py:6 _b_affect, mud/aqi/social/affect.py:64 tone | prod |
| 64 | `tone` | `()` | — | mud/aqi/social/affect.py:32 current, mud/aqi/social/affect.py:59 dominant | mud/aqi/mind/context.py:6 _b_affect, mud/aqi/game/context.py:4 build, mud/aqi/mind/selfstate.py:124 build_view, mud/tests/test_core.py:231 test_affect_systems, mud/aqi/mind/selfstate.py:235 tick, plugins/astrbot_plugin_persona_live/main.py:128 PersonaLive.inject | prod |

## import

- `os`   (L4)
- `sys`   (L4)
- `os`   (L6)
- `sys`   (L6)
- `aqi.core.paths` MUD  (L8)
- `time`   (L9)
- `aqi.core` runtime  (L10)
- `aqi.core.paths` rt  (L12)