# legacy/newbie.py

> `legacy.newbie` · 27 行 · 状态 legacy · 最后提交 2026-10-27 05:16

新手村出谷：完全按 d/newbie_lxsz/weiminggu.c 的源码逻辑写死。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 8 | `_out` | `(send_wait, cmd)` | — | — | legacy/newbie.py:11 try_escape | dead |
| 11 | `try_escape` | `(send_wait, on_log)` | — | legacy/newbie.py:8 _out | — | dead |

## import

- `re`   (L4)
- `time`   (L4)