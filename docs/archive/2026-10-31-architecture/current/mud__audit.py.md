# mud/audit.py

> `audit` · 79 行 · 状态 entry · 最后提交 2026-10-28 03:51

项目体检：模块、数据文件、引用、漂移。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 12 | `modules` | `()` | — | — | mud/audit.py:40 main | internal |
| 19 | `src_text` | `()` | — | — | mud/audit.py:40 main | internal |
| 26 | `refs` | `(name, texts, self_path)` | — | — | mud/audit.py:40 main | prod |
| 33 | `data_files` | `()` | — | — | mud/audit.py:40 main | internal |
| 40 | `main` | `()` | — | mud/audit.py:19 src_text, mud/aqi/mind/plan.py:19 set, mud/audit.py:12 modules, mud/audit.py:26 refs, mud/audit.py:33 data_files, mud/aqi/core/store.py:246 stats | — | prod |

## import

- `os`   (L4)
- `sys`   (L4)
- `aqi.core.paths` MUD  (L6)
- `glob`   (L7)
- `json`   (L7)
- `os`   (L7)
- `re`   (L7)
- `sys`   (L7)
- `aqi.core` store  (L59)