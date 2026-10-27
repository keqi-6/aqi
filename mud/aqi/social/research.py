"""查一下：不知道的事，用 DeepSeek 官方 Search 接口查（只读，按次计费）。
拿不到就返回空，让她说"不知道"，而不是编。
"""
import json, os, sys
sys.path.insert(0, "/opt/qqbot/mud")

async def search(query, count=5, timeout=6):
    try:
        import aiohttp
        from aqi.core import llmcfg
        cfg = llmcfg.creds()
        if not cfg: return []
        body = {"query": str(query)[:120], "count": count, "need_content": False}
        async with aiohttp.ClientSession() as s:
            async with s.post(cfg["api"].split("/chat/completions")[0] + "/tools/search",
                              json=body, headers={"Authorization": "Bearer " + cfg["key"]},
                              timeout=aiohttp.ClientTimeout(total=timeout)) as r:
                if r.status != 200: return []
                data = await r.json()
        out = []
        for x in (data.get("results") or [])[:count]:
            t = str(x.get("title") or "").strip()
            sn = str(x.get("snippet") or x.get("content") or "").strip()
            if t or sn: out.append((t, sn))
        return out
    except Exception:
        return []

def brief(results, n=2):
    return "；".join(f"{t}：{s[:80]}" for t, s in results[:n] if t or s)
