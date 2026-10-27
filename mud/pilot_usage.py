"""把 DSH 试点的 token 用量记进我们的账本（照 chat/game 同样口径）。"""
import json, os, time, glob

SRC = os.path.expanduser("~/.dsh/storages/session_projcache/sessions")
OUT = "/tmp/dsh_usage.jsonl"

def collect():
    rows = []
    for p in glob.glob(SRC + "/*.json"):
        try: d = json.load(open(p, encoding="utf-8"))
        except Exception: continue
        ident = (d.get("record") or {}).get("identity") or {}
        if str(ident.get("cwd") or "") != "/tmp":
            continue  # 只统计试点会话，别把主会话算进来
        tu = ((d.get("record") or {}).get("rows") or {}).get("tokenUsage") or {}
        v = (tu.get("val") or {}).get("totals") or {}
        if not v: continue
        rows.append({"session": os.path.basename(p)[:-5],
                     "in": int(v.get("uncachedInputTokens") or 0) + int(v.get("cacheReadTokens") or 0),
                     "hit": int(v.get("cacheReadTokens") or 0),
                     "out": int(v.get("outputTokens") or 0)})
    return rows

def main():
    rows = collect()
    seen = set()
    if os.path.exists(OUT):
        for line in open(OUT, encoding="utf-8"):
            try: seen.add(json.loads(line).get("session"))
            except Exception: pass
    n = 0
    with open(OUT, "a", encoding="utf-8") as f:
        for r in rows:
            if r["session"] in seen: continue
            r["t"] = time.strftime("%m-%d %H:%M")
            f.write(json.dumps(r) + "\n"); n += 1
    print(f"新记 {n} 个试点会话，共 {len(rows)} 个")
    for r in rows[-3:]:
        print(" ", r["session"][:16], "in", r["in"], "hit", r["hit"], "out", r["out"])

if __name__ == "__main__":
    main()
