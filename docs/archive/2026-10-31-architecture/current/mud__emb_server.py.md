# mud/emb_server.py

> `emb_server` · 30 行 · 状态 orphan · 最后提交 2026-10-27 03:18

本地嵌入服务：OpenAI /v1/embeddings 兼容，给 LivingMemory 用。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 13 | `embeddings` | `(req)` | — | — | — | hook |
| 25 | `models` | `()` | — | — | — | hook |
| 29 | `health` | `()` | — | — | — | hook |

## import

- `os`   (L3)
- `fastapi` FastAPI  (L5)
- `fastapi` Request  (L5)
- `model2vec` StaticModel  (L6)