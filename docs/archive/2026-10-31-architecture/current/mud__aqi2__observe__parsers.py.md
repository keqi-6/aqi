# mud/aqi2/observe/parsers.py

> `aqi2.observe.parsers` · 210 行 · 状态 unreachable · 最后提交 2026-10-28 16:30

CLI raw → 结构化 Observation。只解析回显，不推断旧状态。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 7 | `dispatch` | `(cmd, raw)` | — | mud/aqi2/observe/parsers.py:29 look, mud/aqi2/observe/parsers.py:32 hp, mud/aqi2/observe/parsers.py:187 hpbrief, mud/aqi2/observe/parsers.py:35 inventory, mud/aqi2/observe/parsers.py:39 score, mud/aqi2/observe/parsers.py:67 task, mud/aqi2/observe/parsers.py:158 time, mud/aqi2/observe/parsers.py:103 skills | mud/aqi2/observe/model.py:21 parse | prod |
| 29 | `look` | `(raw)` | — | mud/aqi/body/parse.py:12 look | mud/aqi2/observe/parsers.py:7 dispatch | prod |
| 32 | `hp` | `(raw)` | — | mud/aqi/body/parse.py:84 hp | mud/aqi2/observe/parsers.py:7 dispatch | prod |
| 35 | `inventory` | `(raw)` | 命令分发层只转调共享原语，避免同一条 raw 两个答案。 | mud/aqi/body/parse.py:156 inventory_detail | mud/aqi2/observe/parsers.py:7 dispatch, mud/aqi2/tests/test_inventory_parity.py:18 test_inventory_single_source | prod |
| 39 | `score` | `(raw)` | score 是密集的“标签：值”表格；保留原字段，也做通用键值抽取。 | — | mud/aqi2/observe/parsers.py:7 dispatch | prod |
| 67 | `task` | `(raw)` | — | mud/aqi2/observe/parsers.py:87 _score | mud/aqi2/observe/parsers.py:7 dispatch | prod |
| 87 | `_score` | `(x)` | — | — | mud/aqi2/observe/parsers.py:67 task | prod |
| 103 | `skills` | `(raw)` | — | — | mud/aqi2/observe/parsers.py:7 dispatch | prod |
| 111 | `localmaps` | `(raw)` | 保留 ASCII 原文；能解析就附带 rooms/edges，失败也不丢 raw。 | mud/aqi/world/map.py:419 parse_localmap | mud/aqi2/observe/parsers.py:7 dispatch | dead |
| 124 | `help_page` | `(cmd, raw)` | — | mud/aqi/mind/plan.py:19 set | mud/aqi2/observe/parsers.py:7 dispatch | dead |
| 142 | `shop_list` | `(raw)` | — | mud/aqi/body/parse.py:136 shop | mud/aqi2/observe/parsers.py:7 dispatch | dead |
| 151 | `ask` | `(cmd, raw)` | — | — | mud/aqi2/observe/parsers.py:7 dispatch | prod |
| 158 | `time` | `(raw)` | — | — | mud/aqi2/observe/parsers.py:7 dispatch | prod |
| 167 | `item` | `(raw, target)` | — | — | mud/aqi2/observe/parsers.py:7 dispatch | prod |
| 187 | `hpbrief` | `(raw)` | #exp,potential,max_neili,neili,max_jingli,jingli | mud/aqi2/observe/parsers.py:196 n | mud/aqi2/observe/parsers.py:7 dispatch | dead |
| 196 | `n` | `(x)` | — | — | mud/aqi2/observe/parsers.py:187 hpbrief | prod |

## import

- `re`   (L2)
- `aqi.body` parse  (L3)
- `aqi.world.map` parse_localmap  (L115)
- `aqi.body.parse` shop  (L144)
- `aqi2.help` topics  (L130)