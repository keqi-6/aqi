# mud/aqi/game/result.py

> `aqi.game.result` · 166 行 · 状态 live · 最后提交 2026-10-30 07:02

动作结果契约：CLI raw → 明确成功/失败；唯一真相源。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 39 | `ActionResult.failed` | `(self)` | — | — | — | hook |
| 43 | `error_of` | `(raw)` | — | — | mud/aqi/game/reflexes.py:47 plan | prod |
| 47 | `status_word` | `(result)` | 逐动作结果的唯一措辞：成功 / 没成 / 结果未知。 | — | mud/aqi/mind/mind.py:188 _did_text, mud/aqi/mind/selfstate.py:212 _did_line | prod |
| 60 | `_head` | `(cmd)` | — | — | mud/aqi/game/result.py:119 judge | prod |
| 72 | `_rose` | `(changed, field)` | — | — | mud/aqi/game/result.py:119 judge | internal |
| 80 | `_consumed` | `(changed)` | 背包数量确实少了：吃掉了东西的直接证据（数量快照出现不算）。 | — | mud/aqi/game/result.py:119 judge | internal |
| 92 | `_num` | `(d, k)` | 同时兼容顶层字段（CLI）与 hp_num（Body.snapshot）。 | — | mud/aqi/game/result.py:99 _changed | prod |
| 99 | `_changed` | `(before, after)` | — | mud/aqi/game/result.py:92 _num | mud/aqi/game/result.py:119 judge | internal |
| 119 | `judge` | `(cmd, before, after, raw)` | — | mud/aqi/game/result.py:60 _head, mud/aqi/game/result.py:99 _changed, mud/aqi/game/result.py:72 _rose, mud/aqi/game/result.py:80 _consumed | mud/aqi2/tests/test_action_learning.py:9 test_contract, mud/aqi2/tests/test_effect_counts.py:14 test_eat_count_change_is_ok, mud/aqi2/tests/test_judge_direction.py:21 test_fill_succeeds_from_protocol_not_body_decay, mud/aqi2/tests/test_layers.py:28 test_result, mud/aqi2/tests/test_judge_direction.py:28 test_fill_success_is_raw_not_body_water_rise, mud/aqi2/app.py:8 one_turn, mud/aqi2/tests/test_judge_direction.py:36 test_drink_requires_water_up, mud/aqi2/tests/test_judge_direction.py:44 test_eat_requires_food_up | prod |

## import

- `re`   (L9)
- `dataclasses` dataclass  (L10)
- `dataclasses` field  (L10)