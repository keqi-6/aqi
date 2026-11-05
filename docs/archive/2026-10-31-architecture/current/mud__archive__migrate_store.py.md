# mud/archive/migrate_store.py

> `archive.migrate_store` · 40 行 · 状态 legacy · 最后提交 2026-10-27 12:01

把现有 JSONL 一次性迁进统一存储。幂等：按文本去重。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 6 | `load` | `(p)` | — | — | — | prod |

## import

- `json`   (L2)
- `os`   (L2)
- `sys`   (L2)
- `aqi.core` store  (L4)