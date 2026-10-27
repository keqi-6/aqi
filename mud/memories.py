"""记忆流：按 时近 / 重要 / 相关 三因子召回（Generative Agents 的检索公式）。"""
import json, os, re, time

PATH = "/opt/qqbot/mud/memories.jsonl"
STOP = set("的了是在我你他她它们这那有和与就不都也还很更最一个些".split())

def _tok(s):
    return set(t for t in re.findall(r"[\w\u4e00-\u9fa5]+", s) if t not in STOP and len(t) > 1)

def remember(text, importance=0.5, kind="event"):
    text = re.sub(r"\s+", " ", str(text)).strip()[:200]
    if len(text) < 6: return
    rec = {"ts": time.time(), "text": text, "imp": float(importance), "kind": kind}
    with open(PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

DEV_WORDS = ("优化", "改造", "测试", "仓库", "人设卡", "代码", "部署", "开源", "prompt")

def recall(query, k=3, half_life=86400.0):
    if not os.path.exists(PATH): return []
    q = _tok(query); now = time.time(); scored = []
    for line in open(PATH, encoding="utf-8"):
        try: r = json.loads(line)
        except Exception: continue
        if any(w in r["text"] for w in DEV_WORDS):
            continue
        rel = len(q & _tok(r["text"])) / (len(q) + 1) if q else 0
        rec = 0.5 ** ((now - r["ts"]) / half_life)
        score = 0.5 * rel + 0.3 * rec + 0.2 * r.get("imp", 0.5)
        scored.append((score, r))
    scored.sort(key=lambda x: -x[0])
    return [r for _, r in scored[:k]]

if __name__ == "__main__":
    import sys
    for r in recall(" ".join(sys.argv[1:]) or "未明谷 喝水"):
        print(f"{r['text'][:60]}  (imp {r['imp']})")
