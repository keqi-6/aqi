# mud/aqi/body/capture.py

> `aqi.body.capture` · 43 行 · 状态 entry · 最后提交 2026-10-29 02:33

捕获层：把会话日志切成"每条命令一段"。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 11 | `clean` | `(t)` | — | — | mud/aqi/body/capture.py:14 segments, mud/aqi/body/body.py:74 Body._act_locked | prod |
| 14 | `segments` | `(path, tail_chars)` | 返回 [(cmd, raw)]，按时间顺序。只读日志尾部，避免大文件全量扫描。 | mud/aqi/body/capture.py:11 clean | mud/aqi/body/capture.py:30 last, mud/aqi/body/capture.py:34 for_cmd, mud/smoke.py:18 check | prod |
| 30 | `last` | `(path)` | — | mud/aqi/body/capture.py:14 segments | — | prod |
| 34 | `for_cmd` | `(cmd, path, within)` | 最近一次该命令的输出段（用于拿"上一条 look 的结果"）。 | mud/aqi/body/capture.py:14 segments | — | prod |

## import

- `os`   (L5)
- `re`   (L5)