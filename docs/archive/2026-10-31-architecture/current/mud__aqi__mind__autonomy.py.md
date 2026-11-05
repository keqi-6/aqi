# mud/aqi/mind/autonomy.py

> `aqi.mind.autonomy` · 97 行 · 状态 live · 最后提交 2026-10-28 16:50

自主性：没人安排的时候，她自己能想到做的事。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 8 | `_grams` | `(t)` | — | — | mud/aqi/mind/autonomy.py:12 _similar | prod |
| 12 | `_similar` | `(a, b)` | — | mud/aqi/mind/autonomy.py:8 _grams | — | prod |
| 19 | `intents` | `()` | — | mud/aqi/mind/intentions.py:56 all | mud/aqi/game/progress.py:4 record_progress, mud/aqi/mind/autonomy.py:40 expire_intents, plugins/astrbot_plugin_persona_live/main.py:128 PersonaLive.inject | prod |
| 24 | `_cos_dup` | `(a, b)` | — | mud/aqi/core/store.py:83 embed | — | prod |
| 35 | `add_intent` | `(text, ttl_hours, source)` | — | mud/aqi/mind/intentions.py:150 add | mud/reflect3.py:156 main | prod |
| 40 | `expire_intents` | `()` | 意图的唯一真相源是 intentions；这里只做视图，不再落第二份。 | mud/aqi/mind/autonomy.py:19 intents | mud/aqi/mind/autonomy.py:50 opportunities | internal |
| 44 | `close_intent` | `(text)` | — | mud/aqi/mind/intentions.py:56 all, mud/aqi/mind/intentions.py:235 complete | mud/aqi/game/progress.py:4 record_progress | prod |
| 50 | `opportunities` | `(state, world)` | 眼前可以做的事（没有必须做的事）。 | mud/aqi/mind/autonomy.py:40 expire_intents, mud/aqi/mind/objectives.py:36 pending, mud/aqi/memory/actions.py:76 suggest | mud/aqi/game/refresh.py:5 context, mud/tests/test_core.py:247 test_autonomy | prod |

## import

- `time`   (L4)
- `aqi.core` runtime  (L5)
- `aqi.mind` intentions  (L20)
- `aqi.mind` intentions  (L36)
- `aqi.mind` intentions  (L45)
- `aqi.core` store  (L26)
- `aqi.mind` objectives  (L59)
- `aqi.mind` worldmap  (L75)
- `aqi.memory` actions  (L90)