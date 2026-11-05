# mud/plugins/notable_facts/main.py

> `plugins.notable_facts.main` · 15 行 · 状态 entry · 最后提交 2026-10-30 07:51

插件：值得注意的信息。内核只调度，不认识"价格"是什么。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 6 | `on_action` | `(ctx, action, result, state, room, ok)` | — | mud/aqi/social/notable.py:17 extract, mud/aqi/social/notable.py:34 observe_notes, mud/aqi/social/notable.py:80 save | — | test-only |

## import

- `re`   (L2)
- `aqi.social` notable  (L3)