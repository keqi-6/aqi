"""知识层：存游戏规则/提示，按关键词相似度检索（Cradle 的 semantic memory 简化版）。"""
import json, os, re, time, hashlib

KB = "/opt/qqbot/mud/knowledge.jsonl"

STOP = set("的了是在我你他她它们这那有和与就不都也还很更最一个些".split())

def _tokens(s):
    return set(t for t in re.findall(r"[\w\u4e00-\u9fa5]+", s) if t not in STOP and len(t) > 1)

def add(topic, text, source="screen"):
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) < 8: return False
    sig = hashlib.md5(text.encode()).hexdigest()[:12]
    if os.path.exists(KB):
        for line in open(KB, encoding="utf-8"):
            try:
                if json.loads(line).get("sig") == sig: return False
            except Exception: pass
    rec = {"sig": sig, "topic": topic[:40], "text": text[:300], "source": source,
           "ts": time.strftime("%m-%d %H:%M"), "hits": 0}
    with open(KB, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return True

def search(query, k=3):
    if not os.path.exists(KB): return []
    q = _tokens(query)
    if not q: return []
    scored = []
    for line in open(KB, encoding="utf-8"):
        try: r = json.loads(line)
        except Exception: continue
        s = len(q & _tokens(r["topic"] + " " + r["text"]))
        if s: scored.append((s, r))
    scored.sort(key=lambda x: -x[0])
    return [r for _, r in scored[:k]]

def harvest(screen, room=""):
    """从屏幕里提取教学性文本：帮助、提示、说明、任务指引。"""
    n = 0
    for line in screen.splitlines():
        l = line.strip()
        if not l or len(l) < 10: continue
        if re.search(r"你可以|请输入|帮助|说明|应该|需要|任务|提示|指令|用法", l):
            if add(f"{room}·提示", l, "screen"): n += 1
    return n

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "add":
        print(add(sys.argv[2], sys.argv[3], "manual"))
    else:
        for r in search(" ".join(sys.argv[1:]) or "新手村 喝水"):
            print(f"[{r['topic']}] {r['text']}")
