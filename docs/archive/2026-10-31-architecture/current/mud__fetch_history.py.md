# mud/fetch_history.py

> `fetch_history` · 46 行 · 状态 entry · 最后提交 2026-10-29 03:13

拉取指定群今天之前的聊天记录（按 message_seq 向前翻页）。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 12 | `call` | `(seq, count)` | — | — | mud/fetch_history.py:20 fetch_days | prod |
| 20 | `fetch_days` | `(days)` | — | mud/aqi/mind/plan.py:19 set, mud/fetch_history.py:12 call | — | internal |

## import

- `json`   (L2)
- `os`   (L2)
- `sys`   (L2)
- `time`   (L2)
- `urllib.request`   (L2)
- `datetime` datetime  (L3)
- `zoneinfo` ZoneInfo  (L4)