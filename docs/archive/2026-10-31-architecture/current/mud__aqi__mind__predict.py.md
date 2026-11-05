# mud/aqi/mind/predict.py

> `aqi.mind.predict` · 67 行 · 状态 live · 最后提交 2026-10-27 11:48

预测误差（主动推理的简化版）：她对每一步有预期，落差就是"意外"。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 11 | `_verb` | `(cmd)` | — | — | mud/aqi/mind/predict.py:14 surprise | prod |
| 14 | `surprise` | `(cmd, before, after)` | 返回 0~1 的意外程度 + 一句说明。 | mud/aqi/body/effects.py:5 diff, mud/aqi/mind/predict.py:11 _verb | mud/aqi/mind/predict.py:59 update, mud/tests/test_core.py:240 test_predict | prod |
| 59 | `update` | `(world, cmd, before, after)` | 把这次意外记进 world，供驱动/记忆使用。 | mud/aqi/mind/predict.py:14 surprise | mud/aqi/game/context_learning.py:4 learn_context | prod |

## import

- `aqi.body` effects  (L5)