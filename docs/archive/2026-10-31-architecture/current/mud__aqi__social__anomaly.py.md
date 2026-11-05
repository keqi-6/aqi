# mud/aqi/social/anomaly.py

> `aqi.social.anomaly` · 47 行 · 状态 entry · 最后提交 2026-10-30 04:50

自我状态异常检测：她能不能注意到"我最近不对劲"。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 26 | `detect` | `(world, state)` | — | — | mud/plugins/anomaly_watch/main.py:3 on_tick | prod |
| 35 | `record` | `(notes)` | 写进她的本子（去重），返回新写入的条数。 | mud/aqi/memory/selfmodel.py:28 add | mud/plugins/anomaly_watch/main.py:3 on_tick | prod |

## import

- `os`   (L4)
- `sys`   (L4)
- `os`   (L6)
- `sys`   (L6)
- `aqi.core.paths` MUD  (L8)
- `json`   (L9)
- `aqi.memory` selfmodel  (L37)
- `aqi.core.paths` rt  (L45)