# mud/aqi2/catalog.py

> `aqi2.catalog` · 79 行 · 状态 live · 最后提交 2026-10-29 02:33

命令目录：`commands_names.txt` 是真正的命令表。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 30 | `load_text` | `(path)` | — | — | mud/aqi2/catalog.py:37 sections | internal |
| 37 | `sections` | `(text)` | 返回 {分类: [命令...]}。命令可能和分类头在同一行。 | mud/aqi2/catalog.py:30 load_text, mud/aqi/mind/plan.py:19 set | mud/aqi2/tests/test_observe_full.py:25 test_catalog, mud/aqi2/tests/test_observe_full.py:34 test_capabilities_use_catalog, mud/aqi2/catalog.py:64 all_commands | prod |
| 64 | `all_commands` | `(text)` | — | mud/aqi2/catalog.py:37 sections | mud/aqi2/tests/test_observe_full.py:25 test_catalog, mud/aqi2/catalog.py:68 readonly_commands | internal |
| 68 | `readonly_commands` | `(text)` | — | mud/aqi2/catalog.py:64 all_commands | — | dead |
| 72 | `is_readonly` | `(cmd)` | — | — | mud/aqi2/tests/test_observe_full.py:25 test_catalog, mud/aqi2/cli_service.py:88 _driver_reject | prod |
| 77 | `is_dangerous` | `(cmd)` | — | — | mud/aqi2/tests/test_observe_full.py:25 test_catalog | test-only |

## import

- `os`   (L6)
- `re`   (L7)