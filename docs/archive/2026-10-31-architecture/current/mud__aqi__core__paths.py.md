# mud/aqi/core/paths.py

> `aqi.core.paths` · 25 行 · 状态 live · 最后提交 2026-10-30 04:50

路径配置：默认 /opt/qqbot，可用 AQI_ROOT / AQI_MUD / AQI_DATA 覆盖。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 18 | `rt` | `(name)` | 运行态文件路径：AQI_RUNTIME 优先，未设置时退回 mud/。 | — | mud/aqi2/tests/test_runtime_paths.py:24 test_rt_honours_runtime_env | prod |

## import

- `os`   (L2)
- `sys`   (L3)
- `tempfile`   (L4)
- `os`   (L24)