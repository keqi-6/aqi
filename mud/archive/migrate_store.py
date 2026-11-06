"""把现有 JSONL 一次性迁进统一存储。幂等：按文本去重。"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from aqi.core import store as S

def load(p):
    if not os.path.exists(p): return []
    out = []
    for line in open(p, encoding="utf-8"):
        try: out.append(json.loads(line))
        except Exception: pass
    return out

n = 0
for r in load("/opt/qqbot/mud/knowledge.jsonl"):
    if r.get("status") in ("retired", "invalid"): continue
    S.put("facts", r.get("text", ""), kind=r.get("topic", ""), source=r.get("source", ""),
          conf=r.get("conf", 0.6), importance=0.6, ts=r.get("updated_ts"))
    n += 1

for r in load("/opt/qqbot/mud/memories.jsonl"):
    S.put("events", r.get("text", ""), kind=r.get("kind", "event"), importance=r.get("imp", 0.5), ts=r.get("ts"))
    n += 1

for r in load("/opt/qqbot/mud/notes.jsonl"):
    S.put("notes", r.get("text", ""), kind=r.get("kind", ""), importance=r.get("value", 0.5), ts=r.get("ts"))
    n += 1

# 技能（程序性记忆）
try:
    sk = json.load(open("/opt/qqbot/mud/skills.json", encoding="utf-8"))
    for k, v in sk.items():
        S.put("skills", k, kind=str(v.get("effect", "")), importance=min(1.0, (v.get("ok", 0) + 1) / 10),
              meta={"ok": v.get("ok", 0), "fail": v.get("fail", 0), "macro": v.get("macro", "")})
        n += 1
except Exception as e:
    print("skills skip:", e)

print("迁移条数:", n)
print("分布:", S.stats())
