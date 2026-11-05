# mud/aqi/core/features.py

> `aqi.core.features` · 75 行 · 状态 entry · 最后提交 2026-10-28 17:37

功能清单：只读 AstrBot 配置/插件目录，报告静默关闭与部署漂移。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 16 | `_md5` | `(path)` | — | — | mud/aqi/core/features.py:23 inventory | internal |
| 23 | `inventory` | `(linxi_path, cmd_path, plugins_dir, repo_path, host_path)` | — | mud/aqi/core/features.py:16 _md5 | mud/aqi2/tests/test_features.py:23 test_inventory_reports_flags, mud/aqi/core/features.py:51 check | prod |
| 51 | `check` | `(linxi_path, cmd_path, plugins_dir, repo_path, host_path)` | — | mud/aqi/core/features.py:23 inventory | mud/aqi2/tests/test_features.py:33 test_check_flags_probability_off_and_drift, mud/aqi2/tests/test_features.py:40 test_check_clean | prod |

## import

- `hashlib`   (L5)
- `json`   (L6)
- `os`   (L7)
- `sys`   (L69)