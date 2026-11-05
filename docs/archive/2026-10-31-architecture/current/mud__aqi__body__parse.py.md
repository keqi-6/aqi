# mud/aqi/body/parse.py

> `aqi.body.parse` · 206 行 · 状态 entry · 最后提交 2026-10-30 04:00

解析层：只从"一次捕获"里读，缺什么就返回 None。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 9 | `_lines` | `(raw)` | — | — | — | prod |
| 12 | `look` | `(raw)` | 房间/出口/描述物品/实体区 NPC；聊天行和描述里的物品不算 NPC。 | — | mud/aqi2/tests/test_parser_unify.py:16 test_look_same_and_no_chat_player, mud/aqi2/transport.py:15 room_in, mud/tests/test_core.py:23 test_room_star, mud/cli_probe.py:15 main, mud/aqi2/observe/parsers.py:29 look, mud/tests/test_core.py:28 test_parse_look, mud/aqi2/tests/test_freshness_stamp.py:24 test_snapshot_stamps_body_and_scene, mud/tests/test_core.py:35 test_parse_exits_only_one | prod |
| 84 | `hp` | `(raw)` | hp 框里的数值与状态文字。 | mud/aqi/body/parse.py:86 num | mud/aqi2/tests/test_parser_unify.py:25 test_hp_same_fields, mud/cli_probe.py:15 main, mud/aqi2/observe/parsers.py:32 hp, mud/aqi2/tests/test_freshness_stamp.py:24 test_snapshot_stamps_body_and_scene, mud/tests/test_core.py:78 test_parse_hp, mud/aqi/body/body.py:100 Body.hp | prod |
| 86 | `num` | `(pat)` | — | — | mud/aqi/body/parse.py:84 hp | prod |
| 110 | `cash_value` | `(text)` | 现金字符串 → 铜板值；1 白银=100 铜板，1 黄金=10000 铜板。 | — | mud/aqi2/tests/test_trade.py:8 test_cash_value, mud/aqi/game/learning.py:109 learn_trade | prod |
| 121 | `wealth` | `(raw)` | 从 i 的[财宝]框取现金，不把 score 的存款混进来。 | — | mud/aqi2/tests/test_llm_context_fidelity.py:94 test_cash_from_i_reaches_context, mud/aqi/body/body.py:116 Body.snapshot, mud/aqi/body/parse.py:156 inventory_detail | prod |
| 129 | `money_flags` | `(raw)` | 从回显里识别"没钱"这类状态。 | — | mud/aqi/game/context_learning.py:4 learn_context, mud/cli_probe.py:15 main, mud/tests/test_core.py:90 test_money_flags | prod |
| 136 | `shop` | `(raw)` | 解析商店货架：/ │烧刀子(Shaodaozi) │九十文铜板 │ | — | mud/aqi/game/context_learning.py:4 learn_context, mud/aqi2/observe/parsers.py:142 shop_list, mud/tests/test_core.py:1939 test_shop | prod |
| 145 | `inventory_counts` | `(raw)` | i 框里的物品数量；只在数量明确时返回。 | — | mud/aqi2/tests/test_effect_counts.py:8 test_inventory_counts, mud/aqi/body/body.py:116 Body.snapshot, mud/aqi/body/parse.py:156 inventory_detail | prod |
| 156 | `inventory_detail` | `(raw)` | 背包唯一实现：只取 [食物] 框；谣言/聊天/装备/地上物不算背包。 | mud/aqi/body/parse.py:145 inventory_counts, mud/aqi/body/parse.py:121 wealth | mud/aqi2/tests/test_inventory_parity.py:27 test_inventory_detail_fields, mud/aqi2/tests/test_inventory_counts.py:29 test_detail_carries_counts, mud/aqi2/observe/parsers.py:35 inventory, mud/aqi2/tests/test_inventory_counts.py:37 test_merge_keeps_counts_in_last_state, mud/aqi/body/parse.py:197 inventory | prod |
| 197 | `inventory` | `(raw)` | 背包物品英文名；与 inventory_detail 共用同一实现。 | mud/aqi/body/parse.py:156 inventory_detail | mud/aqi2/tests/test_inventory_parity.py:18 test_inventory_single_source, mud/cli_probe.py:15 main, mud/aqi2/tests/test_freshness_stamp.py:24 test_snapshot_stamps_body_and_scene, mud/aqi/body/body.py:112 Body.inventory | prod |

## import

- `re`   (L4)
- `aqi.body` capture  (L202)