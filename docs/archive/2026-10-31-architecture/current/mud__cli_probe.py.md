# mud/cli_probe.py

> `cli_probe` · 55 行 · 状态 entry · 最后提交 2026-10-28 08:45

CLI 观测能力探针：只读命令，保存原始回显与解析结果。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 15 | `main` | `()` | — | mud/aqi/body/parse.py:12 look, mud/aqi/body/parse.py:84 hp, mud/aqi/body/parse.py:197 inventory, mud/aqi/body/parse.py:129 money_flags | — | prod |

## import

- `json`   (L4)
- `os`   (L4)
- `sys`   (L4)
- `time`   (L4)
- `aqi.transport.mud` MudCLI  (L6)
- `aqi.body` parse  (L7)