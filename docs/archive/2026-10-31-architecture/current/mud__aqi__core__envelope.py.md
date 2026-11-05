# mud/aqi/core/envelope.py

> `aqi.core.envelope` · 99 行 · 状态 live · 最后提交 2026-10-28 16:42

出站 envelope：一个心智的每条输出都带目标/类型/可见性。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 26 | `_norm_target` | `(x)` | — | — | mud/aqi/core/envelope.py:40 parse | internal |
| 32 | `_as_list` | `(x)` | — | — | mud/aqi/core/envelope.py:40 parse | internal |
| 40 | `parse` | `(raw, default_target, default_visibility)` | JSON envelope 或纯文本 fallback；不靠语义猜 target。 | mud/aqi/core/envelope.py:26 _norm_target, mud/aqi/core/envelope.py:32 _as_list | mud/aqi2/tests/test_task_parse.py:7 test_status_line_not_task, mud/aqi2/tests/test_containers.py:9 test_unknown, mud/aqi2/tests/test_containers.py:13 test_full, mud/aqi2/tests/test_observe.py:13 test_look, mud/aqi2/tests/test_layers.py:16 test_body, mud/aqi2/tests/test_look_targets.py:17 test_look_npcs_exclude_chat_and_items, mud/aqi2/tests/test_parser_unify.py:16 test_look_same_and_no_chat_player, mud/aqi2/tests/test_task_parse.py:14 test_reward_and_next_task | prod |
| 72 | `validate` | `(env, allowed, private_refs)` | 返回错误列表；空列表=可路由。只做结构/隐私校验，不改写内容。 | mud/aqi/mind/plan.py:19 set | — | prod |

## import

- `json`   (L6)
- `re`   (L7)
- `dataclasses` dataclass  (L8)
- `dataclasses` field  (L8)