# mud/aqi/body/state.py

> `aqi.body.state` · 48 行 · 状态 live · 最后提交 2026-10-28 16:33

状态契约：字段类型固定，None 非法。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 10 | `stamp` | `(st, now)` | 唯一的“事实时间”契约：每个字段只标最近一次成功观测。 | — | mud/aqi2/tests/test_freshness_stamp.py:7 test_stamp_per_field, mud/aqi2/tests/test_freshness_stamp.py:17 test_stamp_failure_keeps_observed_at, mud/aqi2/persist.py:29 _merge_last_state, mud/aqi/body/body.py:116 Body.snapshot | prod |
| 33 | `validate` | `(st)` | 把不合规的字段修正成合法默认值，并返回副本。 | — | mud/aqi/game/observer.py:9 Observer.observe, mud/aqi/body/body.py:116 Body.snapshot, mud/tests/test_core.py:1935 test_state_validate | prod |

## import
