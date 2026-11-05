# mud/aqi/mind/place_sense.py

> `aqi.mind.place_sense` · 56 行 · 状态 live · 最后提交 2026-10-29 07:16

地点感知：房间属性由 LLM 读描述/回显判断，程序只存结论与证据。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 14 | `_sig` | `(room, raw)` | — | — | mud/aqi/mind/place_sense.py:19 sense | prod |
| 19 | `sense` | `(world, st, raw)` | 对当前房间做一次感知；同房间同回显不重复调用 LLM。 | mud/aqi/mind/place_sense.py:14 _sig, mud/aqi/mind/understand.py:217 parse, mud/aqi/world/places.py:196 denied, mud/aqi/world/places.py:93 learn | mud/aqi2/tests/test_place_sense.py:31 test_llm_water_true_writes_place_with_evidence, mud/aqi/game/refresh.py:5 context, mud/aqi2/tests/test_place_sense.py:50 test_llm_unknown_not_written, mud/aqi2/tests/test_place_sense.py:63 test_same_room_and_raw_not_perceived_twice, mud/aqi2/tests/test_place_sense.py:78 test_quote_must_appear_in_raw, mud/aqi2/tests/test_place_sense.py:92 test_denied_room_not_rewritten_by_llm | prod |

## import

- `hashlib`   (L7)
- `aqi.mind` understand  (L29)
- `aqi.world` places  (L49)