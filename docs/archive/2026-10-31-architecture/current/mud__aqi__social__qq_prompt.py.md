# mud/aqi/social/qq_prompt.py

> `aqi.social.qq_prompt` · 22 行 · 状态 live · 最后提交 2026-10-29 14:42

P3a：把 QQ Surface 的一屏渲染成给 LLM 的文本块。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 10 | `screen_block` | `(snapshot, target, channel, limit)` | — | — | mud/aqi2/tests/test_qq_prompt.py:15 test_block_has_channel_screen_and_now, mud/aqi2/tests/test_qq_decide.py:19 test_prompt_mentions_skip_and_persona_uses_it, mud/aqi2/tests/test_qq_prompt.py:26 test_from_me_is_labelled_me, mud/aqi2/tests/test_qq_prompt.py:34 test_none_snapshot_still_has_now, plugins/astrbot_plugin_persona_live/main.py:128 PersonaLive.inject | prod |

## import

- `__future__` annotations  (L5)
- `typing` Any  (L7)
- `typing` Optional  (L7)