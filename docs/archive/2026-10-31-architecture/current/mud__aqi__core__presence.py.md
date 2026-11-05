# mud/aqi/core/presence.py

> `aqi.core.presence` · 98 行 · 状态 live · 最后提交 2026-10-30 09:15

常驻状态：身体/守护/心跳/QQ 的单一判定，不伪造在线。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 4 | `compute` | `(body_ok, daemon_ok, cycle_age_s, qq_ok, room, last_activity)` | — | — | — | prod |
| 28 | `cycle_state` | `(path, max_age, now)` | 读取 daemon 的 cycle 状态；只有“最近一次真的成功”才算 online。 | — | mud/aqi2/tests/test_cycle_state.py:15 test_cycle_state_branches, healthcheck.py:81 mud_heartbeat, mud/aqi/mind/selfstate.py:235 tick | prod |
| 46 | `cycle_verdict` | `(ok, reason)` | 周期三态：ok（真跑过）/ paused（预算用尽，规格内）/ failed（真故障）。 | — | mud/aqi2/tests/test_cycle_verdict.py:14 test_ok_when_cycle_really_ran, mud/aqi2/tests/test_cycle_verdict.py:19 test_budget_is_paused_not_failed, mud/aqi2/tests/test_cycle_verdict.py:23 test_other_reasons_are_failures, mud/aqi/mind/selfstate.py:235 tick | prod |
| 58 | `overall_ok` | `(checks, allowed)` | 体检总判定：必须是 bool。 | mud/aqi/mind/plan.py:19 set | mud/aqi2/tests/test_health_status.py:21 test_overall_ok_is_bool_false_when_no_allowlist, mud/aqi2/tests/test_health_status.py:27 test_overall_ok_respects_starting_allowlist, mud/aqi2/tests/test_health_status.py:34 test_overall_ok_true_when_all_green | prod |
| 77 | `write_json` | `(path, data, ensure_ascii, indent)` | 原子写 JSON：临时文件成功后 os.replace，失败不破坏旧快照。 | — | mud/aqi2/tests/test_health_status.py:38 test_write_json_keeps_old_file_when_serialize_fails, mud/aqi2/tests/test_health_status.py:56 test_write_json_roundtrip_is_valid_json | prod |

## import

- `json`   (L33)
- `os`   (L33)
- `time`   (L33)
- `json`   (L84)
- `os`   (L85)