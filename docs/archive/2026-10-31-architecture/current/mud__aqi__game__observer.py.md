# mud/aqi/game/observer.py

> `aqi.game.observer` · 45 行 · 状态 live · 最后提交 2026-10-30 07:44

观察：CLI raw → 结构化状态；只在这一处决定字段回填规则。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 6 | `Observer.__init__` | `(self, body)` | — | — | — | ? |
| 9 | `Observer.observe` | `(self, full)` | — | mud/aqi/core/runtime.py:50 load, mud/aqi/body/state.py:33 validate, mud/aqi/mind/worldmap.py:95 bind_room | — | prod |

## import

- `aqi.core` runtime  (L2)
- `aqi.body` state  (L3)
- `aqi.mind` worldmap  (L40)