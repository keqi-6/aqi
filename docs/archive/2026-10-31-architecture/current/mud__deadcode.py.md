# mud/deadcode.py

> `deadcode` · 67 行 · 状态 entry · 最后提交 2026-10-27 16:50

静态审计：未被引用的顶层函数/类、未使用的 import、孤儿脚本。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 11 | `files` | `()` | — | — | mud/deadcode.py:15 parse_all | prod |
| 15 | `parse_all` | `()` | — | mud/deadcode.py:11 files | mud/deadcode.py:39 main | prod |
| 22 | `idents` | `(tree)` | — | — | mud/deadcode.py:39 main | internal |
| 25 | `defs` | `(tree)` | — | — | mud/deadcode.py:39 main | internal |
| 31 | `imports` | `(tree)` | — | — | mud/deadcode.py:39 main | internal |
| 39 | `main` | `()` | — | mud/deadcode.py:15 parse_all, mud/deadcode.py:22 idents, mud/aqi/mind/plan.py:19 set, mud/deadcode.py:25 defs, mud/deadcode.py:31 imports | — | prod |

## import

- `os`   (L4)
- `sys`   (L4)
- `aqi.core.paths` ROOT  (L6)
- `aqi.core.paths` MUD  (L6)
- `ast`   (L7)
- `glob`   (L7)
- `os`   (L7)
- `re`   (L7)