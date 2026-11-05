# mud/aqi/body/effects.py

> `aqi.body.effects` · 37 行 · 状态 entry · 最后提交 2026-10-27 11:22

效果判定：只比较"前一次观测"和"这一次观测"的差异。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 5 | `diff` | `(before, after)` | 返回真正发生变化的字段。 | mud/aqi/mind/plan.py:19 set | mud/aqi/mind/predict.py:14 surprise, mud/aqi/body/effects.py:25 verdict, mud/aqi/body/body.py:116 Body.snapshot | prod |
| 25 | `verdict` | `(before, after, output)` | 成功 = 有任何字段变化；报错关键词 = 失败；其余算中性。 | mud/aqi/body/effects.py:5 diff | — | prod |

## import

- `json`   (L3)