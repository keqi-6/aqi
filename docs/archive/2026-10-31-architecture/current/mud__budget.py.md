# mud/budget.py

> `budget` · 207 行 · 状态 entry · 最后提交 2026-10-30 03:45

每日花费：游戏侧（/tmp/token_usage.jsonl）+ 聊天侧（AstrBot provider_stats）。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 26 | `is_peak` | `(now)` | — | — | mud/budget.py:85 game_cost, mud/budget.py:95 llm_chat_cost, mud/budget.py:130 chat_cost, mud/budget.py:153 dsh_cost, mud/budget.py:166 cost | prod |
| 32 | `_day_range` | `()` | — | — | mud/budget.py:115 _chat_rows | internal |
| 37 | `_parse_t` | `(t, now)` | 日志里的 '%m-%d %H:%M' → 带时区的 datetime；解析不了就退回 now。 | — | mud/budget.py:85 game_cost, mud/budget.py:95 llm_chat_cost, mud/budget.py:153 dsh_cost | internal |
| 47 | `_side` | `(row)` | 这一行该记哪份预算：显式 side 优先；旧行按模块名兜底。 | — | mud/budget.py:54 _token_rows | internal |
| 54 | `_token_rows` | `(now)` | 今天的 token 明细（带 side），供按次计价/分组统计。 | mud/budget.py:47 _side | mud/budget.py:77 game_usage, mud/budget.py:85 game_cost, mud/budget.py:95 llm_chat_cost, mud/budget.py:105 chat_usage | internal |
| 68 | `_price` | `(inp, hit, out, peak)` | 一次调用的钱（人民币）。peak 是**这次调用发生时**的价格档。 | — | mud/budget.py:85 game_cost, mud/budget.py:95 llm_chat_cost, mud/budget.py:130 chat_cost, mud/budget.py:153 dsh_cost, mud/budget.py:166 cost | internal |
| 77 | `game_usage` | `()` | — | mud/budget.py:54 _token_rows | mud/budget.py:174 total | internal |
| 85 | `game_cost` | `(now)` | 今天的 MUD 花费：只算 side=game；逐条按它自己的时刻计价。 | mud/budget.py:54 _token_rows, mud/budget.py:68 _price, mud/budget.py:26 is_peak, mud/budget.py:37 _parse_t | mud/aqi2/cli_brain.py:20 _snapshot, mud/aqi2/tests/test_budget_pricing.py:34 test_each_row_priced_at_its_own_hour, mud/aqi2/tests/test_budget_side.py:39 test_chat_side_rows_do_not_touch_game_cost, mud/aqi2/tests/test_budget_side.py:50 test_legacy_rows_without_side_still_classified_by_module, mud/aqi2/tests/test_budget_pricing.py:51 test_day_total_does_not_move_when_clock_moves, mud/aqi2/cli_brain.py:56 _budget_ok, mud/aqi2/tests/test_budget_pricing.py:72 test_other_days_are_ignored, mud/budget.py:174 total | prod |
| 95 | `llm_chat_cost` | `(now)` | QQ 侧经 llmcfg 的调用花费（memory_judge_chat/reconcile/humanize/...）。 | mud/budget.py:54 _token_rows, mud/budget.py:68 _price, mud/budget.py:26 is_peak, mud/budget.py:37 _parse_t | mud/budget.py:130 chat_cost | internal |
| 105 | `chat_usage` | `()` | — | mud/budget.py:115 _chat_rows, mud/budget.py:54 _token_rows | mud/budget.py:174 total | internal |
| 115 | `_chat_rows` | `()` | — | mud/budget.py:32 _day_range | mud/budget.py:105 chat_usage, mud/budget.py:130 chat_cost | internal |
| 130 | `chat_cost` | `(now)` | 聊天侧花费：AstrBot provider_stats（按 start_time）+ QQ 侧 llmcfg 调用。 | mud/budget.py:115 _chat_rows, mud/budget.py:68 _price, mud/budget.py:26 is_peak, mud/budget.py:95 llm_chat_cost | mud/aqi2/tests/test_budget_side.py:39 test_chat_side_rows_do_not_touch_game_cost, mud/aqi2/tests/test_budget_side.py:50 test_legacy_rows_without_side_still_classified_by_module, mud/budget.py:174 total | internal |
| 141 | `dsh_usage` | `()` | — | — | mud/budget.py:174 total | internal |
| 153 | `dsh_cost` | `(now)` | — | mud/budget.py:68 _price, mud/budget.py:26 is_peak, mud/budget.py:37 _parse_t | mud/budget.py:174 total | internal |
| 166 | `cost` | `(a, peak)` | 展示用：把一段聚合值按**指定/当前**价格档折算。 | mud/budget.py:26 is_peak, mud/budget.py:68 _price | mud/aqi2/loop.py:42 Guard.budget | prod |
| 174 | `total` | `()` | — | mud/budget.py:77 game_usage, mud/budget.py:105 chat_usage, mud/budget.py:141 dsh_usage, mud/budget.py:153 dsh_cost, mud/budget.py:85 game_cost, mud/budget.py:130 chat_cost | mud/aqi2/cli_brain.py:20 _snapshot, mud/aqi2/loop.py:42 Guard.budget, mud/aqi2/cli_brain.py:56 _budget_ok, mud/aqi2/tests/test_budget_side.py:61 test_total_does_not_double_count, mud/aqi/memory/memory_os.py:123 _spent | prod |
| 178 | `by_module` | `(day_only)` | — | — | — | internal |

## import

- `json`   (L12)
- `os`   (L12)
- `sqlite3`   (L12)
- `sys`   (L12)
- `datetime` datetime  (L13)
- `zoneinfo` ZoneInfo  (L14)
- `collections` defaultdict  (L179)