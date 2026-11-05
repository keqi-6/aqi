# mud/archive/memories_file.bak.py

> `archive.memories_file.bak` · 64 行 · 状态 legacy · 最后提交 2026-10-27 08:38

记忆流：按 时近 / 重要 / 相关 三因子召回（Generative Agents 的检索公式）。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 7 | `_tok` | `(s)` | — | mud/aqi/mind/plan.py:19 set | mud/archive/memories_file.bak.py:28 recall | prod |
| 10 | `remember` | `(text, importance, kind)` | — | — | — | prod |
| 21 | `_activation` | `(ts_list)` | — | — | mud/archive/memories_file.bak.py:28 recall | prod |
| 28 | `recall` | `(query, k, half_life)` | — | mud/archive/memories_file.bak.py:7 _tok, mud/archive/memories_file.bak.py:21 _activation, mud/archive/memories_file.bak.py:46 _touch | — | prod |
| 46 | `_touch` | `(texts)` | 被想起一次 = 一次激活（ACT-R）。 | — | mud/archive/memories_file.bak.py:28 recall | dead |

## import

- `json`   (L2)
- `os`   (L2)
- `re`   (L2)
- `time`   (L2)
- `math`   (L22)
- `sys`   (L62)