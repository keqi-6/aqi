# mud/aqi/body/body.py

> `aqi.body.body` · 189 行 · 状态 live · 最后提交 2026-10-30 04:50

她的身体：MUD 世界的接口层。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 22 | `_mark` | `()` | — | — | mud/aqi/body/body.py:74 Body._act_locked | prod |
| 26 | `_since` | `(pos)` | — | — | mud/aqi/body/body.py:33 _wait_prompt | internal |
| 33 | `_wait_prompt` | `(pos, timeout)` | — | mud/aqi/body/body.py:26 _since | mud/aqi/body/body.py:74 Body._act_locked | internal |
| 50 | `Body.__init__` | `(self)` | — | — | — | ? |
| 62 | `Body.act` | `(self, cmd, timeout, settle)` | 唯一收口：归一化 + 身体互斥（同一时刻只有一个驱动者）。 | mud/aqi/body/body.py:74 Body._act_locked | mud/aqi/body/body.py:96 Body.look, mud/aqi/body/body.py:100 Body.hp, mud/aqi/body/body.py:112 Body.inventory | prod |
| 74 | `Body._act_locked` | `(self, cmd, timeout, settle)` | — | mud/aqi/body/canon.py:17 canon, mud/aqi/body/body.py:22 _mark, mud/aqi/body/body.py:33 _wait_prompt, mud/aqi/body/capture.py:11 clean | mud/aqi/body/body.py:62 Body.act | internal |
| 96 | `Body.look` | `(self)` | — | mud/aqi/body/body.py:62 Body.act, mud/aqi/body/parse.py:12 look | mud/aqi/body/body.py:116 Body.snapshot | prod |
| 100 | `Body.hp` | `(self)` | — | mud/aqi/body/body.py:62 Body.act, mud/aqi/body/parse.py:84 hp | mud/aqi/body/body.py:116 Body.snapshot | prod |
| 112 | `Body.inventory` | `(self)` | — | mud/aqi/body/body.py:62 Body.act, mud/aqi/body/parse.py:197 inventory | mud/aqi/body/body.py:116 Body.snapshot | prod |
| 116 | `Body.snapshot` | `(self, full)` | 当前状态：raw 全保留，parsed 是视图，changes 是和上一次的差异。 | mud/aqi/body/body.py:96 Body.look, mud/aqi/body/body.py:100 Body.hp, mud/aqi/body/body.py:112 Body.inventory, mud/aqi/body/parse.py:145 inventory_counts, mud/aqi/body/parse.py:121 wealth, mud/aqi/body/state.py:10 stamp, mud/aqi/body/state.py:33 validate, mud/aqi/body/effects.py:5 diff | — | prod |

## import

- `os`   (L5)
- `sys`   (L5)
- `aqi.core.paths` MUD  (L7)
- `fcntl`   (L8)
- `os`   (L8)
- `re`   (L8)
- `time`   (L8)
- `aqi.body` capture  (L10)
- `aqi.body` parse  (L11)
- `aqi.body` effects  (L12)
- `aqi.body` canon  (L13)
- `aqi.body` state  (L14)
- `aqi.transport.mud` MudCLI  (L15)
- `aqi.core.paths` rt  (L19)