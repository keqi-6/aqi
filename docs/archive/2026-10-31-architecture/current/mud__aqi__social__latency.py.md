# mud/aqi/social/latency.py

> `aqi.social.latency` · 8 行 · 状态 live · 最后提交 2026-10-28 17:41

QQ 回复的时间预算：主 LLM 已慢时，跳过可选改写，避免尾部叠加。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 4 | `should_rewrite` | `(latency_s, score, budget, min_score)` | — | — | mud/aqi2/tests/test_latency_budget.py:7 test_slow_turn_skips_rewrite, mud/aqi2/tests/test_latency_budget.py:12 test_fast_turn_with_ai_score_rewrites, mud/aqi2/tests/test_latency_budget.py:16 test_low_score_skips, plugins/astrbot_plugin_persona_live/main.py:580 PersonaLive.fix_period | prod |

## import
