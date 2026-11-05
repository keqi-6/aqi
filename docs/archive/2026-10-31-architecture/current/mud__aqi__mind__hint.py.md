# mud/aqi/mind/hint.py

> `aqi.mind.hint` · 22 行 · 状态 live · 最后提交 2026-10-28 04:06

从 jq 回显里只取任务指令，不把房间描述当任务。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 8 | `clean` | `(raw)` | — | — | mud/brain.py:144 read_jq, mud/tests/test_core.py:523 test_hint_clean | prod |

## import

- `re`   (L2)