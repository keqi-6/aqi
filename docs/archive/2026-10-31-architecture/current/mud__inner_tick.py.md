# mud/inner_tick.py

> `inner_tick` · 33 行 · 状态 entry · 最后提交 2026-10-29 03:13

内心循环：每 60 秒更新一次想法，不调模型。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|

## import

- `os`   (L3)
- `sys`   (L3)
- `time`   (L3)
- `aqi.mind` inner  (L5)
- `aqi.core` runtime  (L6)
- `aqi.social` qq_mind  (L7)
- `aqi.mind` selfstate  (L8)
- `aqi.social` appraisal  (L9)
- `aqi.mind` intentions  (L10)
- `aqi.social` practices  (L21)
- `aqi.social` commitments  (L27)