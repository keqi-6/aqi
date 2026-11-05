# mud/reflect3.py

> `reflect3` · 246 行 · 状态 entry · 最后提交 2026-10-30 07:58

把经历变成人格：读 world/bus/objectives → 写 state.json（traits 生长）。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 44 | `llm` | `(user, mx)` | — | mud/aqi/core/llmcfg.py:57 ask_system | mud/reflect3.py:156 main | prod |
| 47 | `_self_facts` | `(d)` | 兼容旧格式（纯字符串）与新格式（{text, importance}）。 | — | mud/reflect3.py:121 _persist_self, mud/reflect3.py:156 main | internal |
| 65 | `gather` | `()` | — | mud/aqi/core/store.py:115 query, mud/aqi/memory/skills.py:16 _all, mud/aqi/mind/card.py:61 load, mud/aqi/mind/objectives.py:20 load | mud/aqi2/tests/test_reflect_privacy.py:8 test_gather_excludes_private_qq, mud/reflect3.py:156 main | internal |
| 121 | `_persist_self` | `(d, state)` | 只写自我模型（trait/focal），不把自由叙事 recent 写成 state 事实。 | mud/reflect3.py:47 _self_facts, mud/aqi/core/store.py:57 put | mud/aqi2/tests/test_reflect3_memory.py:22 test_reflect3_does_not_persist_recent_as_state, mud/reflect3.py:156 main | internal |
| 137 | `chapter_ok` | `(chapter, evidence, material)` | chapter 只能引用材料里逐字出现的证据；地点也必须在材料里出现。 | mud/aqi/world/map.py:24 load | mud/aqi2/tests/test_reflect3_evidence.py:9 test_chapter_requires_exact_material_evidence, mud/aqi2/tests/test_reflect3_evidence.py:23 test_short_evidence_is_not_enough, mud/reflect3.py:156 main | internal |
| 156 | `main` | `()` | — | mud/aqi/core/runtime.py:50 load, mud/reflect3.py:65 gather, mud/reflect3.py:44 llm, mud/aqi/mind/card.py:131 set_traits, mud/aqi/mind/card.py:118 add, mud/reflect3.py:47 _self_facts, mud/aqi/mind/card.py:61 load, mud/reflect3.py:137 chapter_ok | — | prod |

## import

- `os`   (L3)
- `sys`   (L3)
- `aqi.core.paths` MUD  (L5)
- `os`   (L6)
- `time`   (L6)
- `json`   (L10)
- `sys`   (L10)
- `time`   (L10)
- `aqi.social` people  (L13)
- `aqi.mind` objectives  (L14)
- `aqi.core` llmcfg  (L15)
- `aqi.core` store  (L129)
- `aqi.core` runtime  (L157)
- `aqi.mind` card  (L167)
- `aqi.core` store  (L96)
- `aqi.memory` skills  (L103)
- `aqi.mind` card  (L110)
- `aqi.world` map  (L146)
- `aqi.memory` selfmodel  (L201)
- `aqi.mind` autonomy  (L210)
- `aqi.mind` intentions  (L213)
- `aqi.mind` card  (L218)
- `aqi.social` group_memory  (L237)
- `aqi.social` qq_mind  (L237)
- `aqi.mind` narrative  (L226)