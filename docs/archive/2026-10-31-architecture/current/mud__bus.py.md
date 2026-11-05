# mud/bus.py

> `bus` · 74 行 · 状态 live · 最后提交 2026-10-30 04:50

感知总线：QQ 与 MUD 的事件汇入同一条流（对齐 projectBEA 的 one bus）。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 11 | `conversation_key` | `(group_id, private, peer_id)` | 具体会话实例；缺 group/peer 时标 unknown，不冒充具体会话。 | — | mud/bus.py:18 qq_tags, plugins/astrbot_plugin_persona_live/main.py:128 PersonaLive.inject, plugins/astrbot_plugin_persona_live/main.py:433 PersonaLive.record_msg, plugins/astrbot_plugin_persona_live/main.py:580 PersonaLive.fix_period, plugins/astrbot_plugin_persona_live/main.py:764 PersonaLive.capture_intent | prod |
| 18 | `qq_tags` | `(group_id, private, addressed, peer_id)` | QQ 事件的协议标签：频道类型 + 具体会话 key；不从文本猜。 | mud/bus.py:11 conversation_key | mud/aqi2/tests/test_conversation_key.py:7 test_group_key_has_group_id_and_author, mud/aqi2/tests/test_event_tags.py:7 test_qq_tags_group_and_private, mud/aqi2/tests/test_private_refs.py:9 test_push_assigns_id_and_private_refs, mud/aqi2/tests/test_conversation_key.py:16 test_private_key_has_peer_id, mud/aqi2/tests/test_conversation_key.py:25 test_missing_peer_is_unknown_not_a_concrete_peer, mud/aqi2/tests/test_event_tags.py:26 test_push_preserves_tags, mud/bus.py:34 qq_out_tags, plugins/astrbot_plugin_persona_live/main.py:433 PersonaLive.record_msg | prod |
| 34 | `qq_out_tags` | `(group_id, private, peer_id)` | 出站事件的标签：target 与入站同一套命名，便于路由。 | mud/bus.py:18 qq_tags | mud/aqi2/tests/test_event_tags.py:19 test_qq_out_tags_target, mud/aqi2/tests/test_conversation_key.py:31 test_out_tags_keep_target_and_add_key, plugins/astrbot_plugin_persona_live/main.py:545 PersonaLive._send_group_segments, plugins/astrbot_plugin_persona_live/main.py:764 PersonaLive.capture_intent | prod |
| 45 | `private_refs` | `(seconds)` | 窗口内私聊事件的 id 集合；用于拒绝 private→public 引用。 | mud/bus.py:62 recent | mud/aqi2/tests/test_private_refs.py:9 test_push_assigns_id_and_private_refs, plugins/astrbot_plugin_persona_live/main.py:580 PersonaLive.fix_period | prod |
| 51 | `push` | `(source, kind, text, who)` | 所有经历的统一入口。fields 可带 type/refs/salience/confidence/world 等结构化信息。 | — | mud/aqi/game/events.py:3 publish_action, mud/aqi2/tests/test_private_refs.py:9 test_push_assigns_id_and_private_refs, mud/aqi/game/progress.py:4 record_progress, mud/aqi2/tests/test_event_tags.py:26 test_push_preserves_tags, mud/aqi/mind/growth.py:19 note, mud/aqi/mind/automations.py:48 push, mud/aqi/game/turn.py:20 take, mud/spontaneous.py:64 main | prod |
| 62 | `recent` | `(seconds, source, n)` | — | — | mud/aqi/social/style.py:4 recent_own, mud/aqi/social/ambient.py:6 pick, mud/aqi/social/appraisal.py:6 check_group, mud/aqi/social/qq_delivery.py:13 reconcile, mud/aqi/mind/automations.py:21 check, mud/aqi/social/group_memory.py:24 recent_lines, mud/aqi/social/qq_mind.py:32 latest_group, mud/bus.py:45 private_refs | prod |
| 73 | `unread_qq` | `(seconds)` | — | mud/bus.py:62 recent | — | dead |

## import

- `os`   (L2)
- `sys`   (L2)
- `aqi.core.paths` MUD  (L4)
- `json`   (L5)
- `os`   (L5)
- `time`   (L5)
- `threading`   (L5)
- `uuid`   (L5)
- `aqi.core.paths` rt  (L7)