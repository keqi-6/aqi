# mud/archive/knowledge_file.bak.py

> `archive.knowledge_file.bak` · 188 行 · 状态 legacy · 最后提交 2026-10-27 08:38

知识层 v2：每条知识有来源、置信度、状态，并能被现实检验推翻。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 13 | `_base_conf` | `(source)` | — | — | mud/archive/knowledge_file.bak.py:82 _load, mud/archive/knowledge_file.bak.py:105 add | dead |
| 20 | `_tok` | `(s)` | 中文按二元组切，英文按词切——否则"装水"匹配不到"装水机制"。 | mud/aqi/mind/plan.py:19 set | mud/archive/knowledge_file.bak.py:155 search | prod |
| 37 | `_activation` | `(r)` | — | — | mud/archive/knowledge_file.bak.py:52 _eff_conf | prod |
| 52 | `_eff_conf` | `(r)` | 有效置信度 = 置信度 × 激活度（ACT-R 式：越常用越牢，久不用会淡）。 | mud/archive/knowledge_file.bak.py:37 _activation | mud/archive/knowledge_file.bak.py:155 search | dead |
| 56 | `invalidate` | `(fact_id, reason, new_text, source)` | Graphiti 式：旧事实作废，可选地由新事实接替（顺应）。 | mud/archive/knowledge_file.bak.py:82 _load, mud/archive/knowledge_file.bak.py:100 _save, mud/archive/knowledge_file.bak.py:105 add | mud/archive/knowledge_file.bak.py:122 revise | prod |
| 82 | `_load` | `()` | — | mud/archive/knowledge_file.bak.py:13 _base_conf | mud/archive/knowledge_file.bak.py:56 invalidate, mud/archive/knowledge_file.bak.py:105 add, mud/archive/knowledge_file.bak.py:126 contradict, mud/archive/knowledge_file.bak.py:140 confirm, mud/archive/knowledge_file.bak.py:155 search | prod |
| 100 | `_save` | `(items)` | — | — | mud/archive/knowledge_file.bak.py:56 invalidate, mud/archive/knowledge_file.bak.py:105 add, mud/archive/knowledge_file.bak.py:126 contradict, mud/archive/knowledge_file.bak.py:140 confirm | prod |
| 105 | `add` | `(topic, text, source, conf)` | — | mud/archive/knowledge_file.bak.py:82 _load, mud/archive/knowledge_file.bak.py:100 _save, mud/archive/knowledge_file.bak.py:13 _base_conf | mud/archive/knowledge_file.bak.py:56 invalidate, mud/archive/knowledge_file.bak.py:169 harvest | prod |
| 122 | `revise` | `(old_id, new_text, source, reason)` | 现实推翻了旧知识：旧条失效，新条接替（Graphiti 式）。 | mud/archive/knowledge_file.bak.py:56 invalidate | — | dead |
| 126 | `contradict` | `(keyword, evidence)` | 某条知识被现实打脸：掉置信度，太低就标记可疑。 | mud/archive/knowledge_file.bak.py:82 _load, mud/archive/knowledge_file.bak.py:100 _save | — | prod |
| 140 | `confirm` | `(keyword)` | — | mud/archive/knowledge_file.bak.py:82 _load, mud/archive/knowledge_file.bak.py:100 _save | — | prod |
| 155 | `search` | `(query, k, min_conf)` | — | mud/archive/knowledge_file.bak.py:20 _tok, mud/archive/knowledge_file.bak.py:82 _load, mud/archive/knowledge_file.bak.py:52 _eff_conf | — | prod |
| 169 | `harvest` | `(screen, room)` | — | mud/archive/knowledge_file.bak.py:105 add | — | dead |

## import

- `json`   (L7)
- `os`   (L7)
- `re`   (L7)
- `time`   (L7)
- `hashlib`   (L7)
- `math`   (L47)
- `sys`   (L179)