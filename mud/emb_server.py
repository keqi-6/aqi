"""本地嵌入服务：OpenAI /v1/embeddings 兼容，给 LivingMemory 用。
模型：model2vec potion-multilingual-128M（静态向量，CPU 上很快）。"""
import os
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
from fastapi import FastAPI, Request
from model2vec import StaticModel

MODEL_NAME = "potion-multilingual-128M"
model = StaticModel.from_pretrained("minishlab/potion-multilingual-128M")
app = FastAPI()

@app.post("/v1/embeddings")
async def embeddings(req: Request):
    body = await req.json()
    inp = body.get("input") or []
    if isinstance(inp, str):
        inp = [inp]
    vecs = model.encode(inp)
    data = [{"object": "embedding", "index": i, "embedding": v.tolist()} for i, v in enumerate(vecs)]
    n = sum(len(t) for t in inp)
    return {"object": "list", "model": MODEL_NAME, "data": data,
            "usage": {"prompt_tokens": n, "total_tokens": n}}

@app.get("/v1/models")
def models():
    return {"object": "list", "data": [{"id": MODEL_NAME, "object": "model"}]}

@app.get("/health")
def health():
    return {"ok": True, "model": MODEL_NAME}
