# mud/aqi/mind/survival.py

> `aqi.mind.survival` · 26 行 · 状态 orphan · 最后提交 2026-10-27 15:10

生存分层：不是硬接管，而是给候选加权。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 4 | `urgency` | `(state)` | — | mud/aqi/mind/survival.py:6 pct | mud/tests/test_core.py:1202 test_survival | test-only |
| 6 | `pct` | `(k)` | — | — | mud/aqi/mind/survival.py:4 urgency | prod |
| 18 | `is_survival` | `(cmd)` | — | — | mud/aqi/mind/survival.py:22 multiplier | dead |
| 22 | `multiplier` | `(level, cmd)` | 生存候选放大，其他活动压制；返回额外加分。 | mud/aqi/mind/survival.py:18 is_survival | mud/tests/test_core.py:1202 test_survival | test-only |

## import
