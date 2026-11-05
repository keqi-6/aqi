# mud/spontaneous.py

> `spontaneous` · 114 行 · 状态 entry · 最后提交 2026-10-29 12:21

主动开口：不是定时播报，是"想说话了才说"（对齐 BEA 的 SpontaneousPresence）。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 27 | `send` | `(text)` | — | — | mud/spontaneous.py:64 main | prod |
| 33 | `_voice` | `()` | — | mud/aqi/mind/card.py:211 examples, mud/aqi/mind/card.py:207 register | mud/spontaneous.py:40 compose | internal |
| 40 | `compose` | `()` | — | mud/aqi/mind/selfstate.py:235 tick, mud/aqi/social/qq_mind.py:32 latest_group, mud/aqi/mind/selfstate.py:356 brief, mud/spontaneous.py:33 _voice, mud/aqi/core/llmcfg.py:57 ask_system | mud/spontaneous.py:64 main | internal |
| 64 | `main` | `()` | — | mud/aqi/core/runtime.py:50 load, mud/aqi/social/affect.py:32 current, mud/spontaneous.py:40 compose, mud/aqi/social/output.py:10 prepare, mud/aqi/social/qq_policy.py:27 allow, mud/spontaneous.py:27 send, mud/aqi/social/qq_policy.py:41 record, mud/aqi/core/driver.py:77 held | — | prod |

## import

- `os`   (L2)
- `sys`   (L2)
- `aqi.core.paths` MUD  (L4)
- `time`   (L5)
- `json`   (L9)
- `time`   (L9)
- `urllib.request`   (L9)
- `aqi.core` llmcfg  (L12)
- `aqi.core` runtime  (L65)
- `aqi.social` output  (L88)
- `aqi.mind` card  (L35)
- `aqi.mind` selfstate  (L48)
- `aqi.social` qq_mind  (L49)
- `aqi.social` affect  (L74)
- `aqi.social` affect  (L75)
- `aqi.social` qq_policy  (L93)
- `aqi.core` driver  (L101)
- `bus`   (L107)