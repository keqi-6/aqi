# mud/aqi/mind/narrative.py

> `aqi.mind.narrative` · 155 行 · 状态 live · 最后提交 2026-10-29 12:10

叙事身份：把经历编成“我是谁”——统一存 store（ns=self）。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 22 | `_rows` | `(kind)` | — | mud/aqi/core/store.py:29 _conn | mud/aqi/mind/narrative.py:35 load | prod |
| 31 | `_invalidate` | `()` | — | — | mud/aqi/mind/narrative.py:81 save, mud/aqi/mind/narrative.py:113 update | prod |
| 35 | `load` | `()` | — | mud/aqi/mind/narrative.py:22 _rows | mud/aqi2/tests/test_narrative_values.py:9 test_llm_values_win, mud/aqi2/tests/test_narrative_store.py:11 test_update_writes_chapter_and_values_to_store, mud/aqi2/tests/test_narrative_values.py:14 test_fallback_wordlist_when_values_none, mud/aqi2/tests/test_narrative_values.py:19 test_chapter_no_longer_word_filtered, mud/aqi2/tests/test_narrative_store.py:23 test_self_story_from_recent_chapters, mud/aqi/mind/narrative.py:81 save, mud/aqi/mind/narrative.py:113 update, mud/aqi/mind/narrative.py:133 brief | prod |
| 66 | `_put_once` | `(kind, text, meta)` | — | mud/aqi/core/store.py:29 _conn, mud/aqi/memory/facade.py:74 put | mud/aqi/mind/narrative.py:81 save, mud/aqi/mind/narrative.py:113 update | internal |
| 81 | `save` | `(d)` | — | mud/aqi/mind/narrative.py:66 _put_once, mud/aqi/mind/narrative.py:31 _invalidate, mud/aqi/mind/narrative.py:35 load | — | prod |
| 97 | `_values` | `(chapter, traits, insights)` | — | — | mud/aqi/mind/narrative.py:113 update | internal |
| 113 | `update` | `(chapter, traits, insights, values)` | values 由 LLM 给（reflect3）；没给时才退回词表兜底。 | mud/aqi/mind/narrative.py:66 _put_once, mud/aqi/mind/narrative.py:97 _values, mud/aqi/mind/narrative.py:31 _invalidate, mud/aqi/mind/narrative.py:35 load | mud/aqi2/tests/test_narrative_values.py:9 test_llm_values_win, mud/aqi2/tests/test_narrative_store.py:11 test_update_writes_chapter_and_values_to_store, mud/aqi2/tests/test_narrative_values.py:14 test_fallback_wordlist_when_values_none, mud/aqi2/tests/test_narrative_values.py:19 test_chapter_no_longer_word_filtered, mud/aqi2/tests/test_narrative_store.py:23 test_self_story_from_recent_chapters, mud/reflect3.py:156 main | prod |
| 133 | `brief` | `()` | — | mud/aqi/mind/narrative.py:35 load | mud/aqi2/tests/test_narrative_store.py:29 test_brief_contains_story_and_values, mud/aqi/mind/selfstate.py:356 brief | prod |
| 145 | `value_weight` | `(cons, world)` | — | mud/aqi/mind/plan.py:19 set, mud/aqi/mind/narrative.py:35 load | mud/aqi/mind/utility.py:88 considerations | prod |

## import

- `json`   (L9)
- `sys`   (L10)
- `time`   (L11)
- `aqi.core` store  (L14)
- `aqi.memory` facade  (L15)