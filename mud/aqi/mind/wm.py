"""工作记忆：有限容量，候选按显著度竞争进入。
显著度 = 类别权重 × 新近/相关修正。超出预算的候选被挤掉。
"""
import time

CAP_ITEMS = 9          # 一次最多带 9 条进上下文
CAP_CHARS = 1600       # 总字数上限
CAP_TOKENS = 700       # 粗略 token 上限（中文约 1.5 字/token）

def est_tokens(s):
    return max(1, int(len(str(s)) / 1.5))

BASE = {"state": 1.0, "aim": 0.95, "recent": 0.85, "relation": 0.8,
        "affect": 0.75, "memory": 0.6, "knowledge": 0.55, "goal": 0.7}

def assemble(candidates):
    """candidates: [{kind, text, ts?, rel?}] -> 选中的列表（按显著度降序）"""
    now = time.time()
    scored = []
    for c in candidates:
        if not c.get("text"): continue
        s = BASE.get(c.get("kind"), 0.5)
        if c.get("rel") is not None: s *= (0.6 + 0.4 * float(c["rel"]))
        age_min = (now - c["ts"]) / 60 if c.get("ts") else 0
        s *= 0.7 ** (age_min / 30.0) if age_min else 1.0
        scored.append((s, c))
    scored.sort(key=lambda x: -x[0])
    out, chars, toks = [], 0, 0
    for s, c in scored:
        t = str(c["text"]); tk = est_tokens(t)
        if len(out) >= CAP_ITEMS or chars + len(t) > CAP_CHARS or toks + tk > CAP_TOKENS: break
        out.append({"kind": c["kind"], "text": t, "salience": round(s, 2)})
        chars += len(t); toks += tk
    return out

if __name__ == "__main__":
    c = [{"kind":"state","text":"在集镇小道，水 0"},
         {"kind":"memory","text":"记得在酒铺买过酒袋", "ts": time.time()-600},
         {"kind":"knowledge","text":"fill 只在有水源的房间", "rel":0.8},
         {"kind":"aim","text":"找有水的房间装水"}]
    for x in assemble(c): print(x)
