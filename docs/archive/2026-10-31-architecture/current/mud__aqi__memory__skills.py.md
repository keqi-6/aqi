# mud/aqi/memory/skills.py

> `aqi.memory.skills` · 111 行 · 状态 entry · 最后提交 2026-10-30 04:50

程序性记忆：命令 → 效果与成败，存进 unified store 的 skills 命名空间。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 16 | `_all` | `()` | — | — | mud/aqi/mind/experience.py:7 brief, mud/aqi2/tests/test_skills_memory.py:25 _texts, mud/aqi/mind/context.py:42 _b_skills, mud/aqi/mind/drives.py:16 compute, mud/aqi/memory/skills.py:62 retrieve, mud/aqi/memory/selfmodel.py:59 report, mud/aqi/memory/skills.py:85 best, mud/reflect3.py:65 gather | prod |
| 29 | `record` | `(action, effect, ok)` | — | mud/aqi/memory/facade.py:79 update, mud/aqi/memory/facade.py:74 put | mud/brain.py:136 Skills.record, mud/tests/test_core.py:1897 test_skills_store | prod |
| 47 | `_tok` | `(s)` | — | mud/aqi/mind/plan.py:19 set | mud/aqi/memory/skills.py:62 retrieve | prod |
| 50 | `embed_all` | `()` | 给技能补向量（本地嵌入），用于跨语言/同义检索。 | mud/aqi/core/store.py:83 embed, mud/aqi/core/store.py:97 set_embedding | mud/aqi/memory/memory_os.py:131 run | prod |
| 62 | `retrieve` | `(desc, k)` | 混合检索：关键词 + 向量（本地嵌入），过滤掉失败多于成功的。 | mud/aqi/mind/plan.py:19 set, mud/aqi/core/store.py:115 query, mud/aqi/core/store.py:195 get, mud/aqi/memory/skills.py:47 _tok, mud/aqi/memory/action_words.py:16 expand, mud/aqi/memory/skills.py:16 _all | — | dead |
| 85 | `best` | `(effect)` | — | mud/aqi/memory/skills.py:16 _all | — | prod |
| 94 | `import_legacy` | `()` | 把旧的 skills.json 一次性导进来（幂等）。 | mud/aqi/memory/facade.py:74 put | — | internal |

## import

- `os`   (L2)
- `sys`   (L2)
- `os`   (L4)
- `sys`   (L4)
- `aqi.core.paths` MUD  (L6)
- `json`   (L7)
- `os`   (L7)
- `re`   (L7)
- `sqlite3`   (L7)
- `time`   (L7)
- `aqi.core` store  (L8)
- `aqi.memory` facade  (L9)
- `aqi.memory.action_words` expand  (L10)
- `aqi.core.paths` rt  (L13)