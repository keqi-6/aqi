# mud/aqi/core/loop.py

> `aqi.core.loop` · 17 行 · 状态 live · 最后提交 2026-10-27 12:01

认知回路：阶段化的决策管线。参考 CoALA 的 propose→evaluate→select→execute→learn，

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 7 | `run` | `(reg, ctx, state, world, upto)` | 按顺序调度阶段插件；world 是共享黑板，每段往里写自己产出的部分。 | — | mud/brain.py:197 _refresh | prod |

## import
