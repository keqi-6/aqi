# mud/aqi/core/deploy.py

> `aqi.core.deploy` · 37 行 · 状态 live · 最后提交 2026-10-30 03:45

部署开关：canary / 功能开关落成配置文件，进程环境变量优先。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 15 | `apply_env` | `(path, env)` | 把配置里「环境尚未设置」的 AQI_* 键补进 env；返回这次补上的键值。 | — | mud/aqi2/tests/test_persona_flags.py:26 test_fills_missing_env, mud/aqi2/tests/test_persona_flags.py:34 test_explicit_env_wins, mud/aqi2/tests/test_persona_flags.py:41 test_missing_or_bad_file_is_noop | prod |

## import

- `json`   (L9)
- `os`   (L10)