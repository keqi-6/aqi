# mud/aqi/mind/attention.py

> `aqi.mind.attention` · 73 行 · 状态 live · 最后提交 2026-10-28 16:50

注意力：给每个候选项打分，排序而不丢弃（对齐 projectBEA 的 gate/rules）。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 6 | `is_addressed` | `(text, owner_names)` | — | — | mud/aqi/mind/attention.py:43 candidates | internal |
| 12 | `select_events` | `(events, current, k, now)` | 全来源事件竞争：按标签/新近打分取 top-k；私聊不跨上下文。 | — | mud/aqi2/tests/test_attention.py:12 test_private_excluded_from_mud, mud/aqi2/tests/test_attention.py:20 test_addressed_ranks_above_chatter, mud/aqi/social/qq_event.py:26 heard | prod |
| 43 | `candidates` | `(state, world, qq_msgs, intent, owner, objectives, hp_status)` | 返回 [(名字, 分数, 说明)]，按分数降序。 | mud/aqi/mind/attention.py:6 is_addressed | mud/aqi2/tests/test_attention.py:26 test_candidates_only_addressed_qq, mud/aqi/mind/workspace.py:96 _mud_candidates | prod |

## import

- `time`   (L2)