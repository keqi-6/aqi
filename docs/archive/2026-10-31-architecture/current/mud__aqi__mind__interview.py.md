# mud/aqi/mind/interview.py

> `aqi.mind.interview` · 47 行 · 状态 entry · 最后提交 2026-10-28 05:18

访谈式自检：像 Generative Agents 的 interview，问她“现在/刚才/答应过什么”。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 7 | `snapshot` | `(world)` | — | mud/aqi/mind/selfstate.py:440 now, mud/aqi/mind/selfstate.py:419 recent_game | mud/aqi/mind/interview.py:25 facts, mud/behavior_metrics.py:18 compute, mud/tests/test_core.py:1491 test_interview | prod |
| 21 | `questions` | `()` | — | — | — | internal |
| 25 | `facts` | `(world)` | — | mud/aqi/mind/interview.py:7 snapshot | mud/aqi/mind/interview.py:34 check | prod |
| 34 | `check` | `(answer, world)` | 粗查：回答覆盖了哪些当前事实。不做对错判决，只给覆盖表。 | mud/aqi/mind/interview.py:25 facts | mud/tests/test_core.py:1491 test_interview | prod |

## import

- `sys`   (L4)
- `time`   (L4)
- `aqi.mind` selfstate  (L8)
- `json`   (L44)