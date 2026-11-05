# mud/aqi/body/canon.py

> `aqi.body.canon` · 40 行 · 状态 entry · 最后提交 2026-10-27 11:22

命令归一化：唯一的收口。任何要发给游戏的东西都必须过这里。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 17 | `canon` | `(cmd)` | — | — | mud/tests/test_core.py:17 test_canon, mud/aqi/body/body.py:74 Body._act_locked, mud/aqi/game/learning.py:246 learn_move | prod |

## import

- `re`   (L6)