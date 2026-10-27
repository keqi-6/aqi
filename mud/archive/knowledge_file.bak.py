"""知识层 v2：每条知识有来源、置信度、状态，并能被现实检验推翻。
- source: 源码/实测/推断，决定初始置信度
- conf: 0~1，命中失败会掉，被证实会涨
- status: active / suspect / retired
- 检索按 "相关 × 置信度" 排序，suspect 的会带"未经证实"标记
"""
import json, os, re, time, hashlib

KB = "/opt/qqbot/mud/knowledge.jsonl"
STOP = set("的了是在我你他她它们这那有和与就不都也还很更最一个些".split())
BASE_CONF = {"源码": 0.9, "实测": 0.85, "游戏内 help": 0.85, "经验/源码": 0.8, "经验总结": 0.5, "推断": 0.4}

def _base_conf(source):
    s = str(source or "")
    for k, v in BASE_CONF.items():
        if k in s: return v
    if s.startswith(("pkuxkx", "xkx", "doc/")): return 0.9
    return 0.5

def _tok(s):
    """中文按二元组切，英文按词切——否则"装水"匹配不到"装水机制"。"""
    out = set()
    for run in re.findall(r"[A-Za-z_]+|[\u4e00-\u9fa5]+", s or ""):
        if run.isascii():
            if run not in STOP and len(run) > 1: out.add(run.lower())
        else:
            if len(run) <= 4: out.add(run)
            for i in range(len(run) - 1):
                bg = run[i:i+2]
                if bg not in STOP: out.add(bg)
    return out

# ACT-R 基础激活：B = ln( Σ t_j^-d )，t_j 是第 j 次被用到距今的秒数，d≈0.5
# 同时包含"最近用过"和"用过多少次"两个因素，比单纯半衰期更接近人脑
ACT_D = 0.5

def _activation(r):
    times = r.get("access") or []
    if not times:
        t0 = r.get("updated_ts") or time.time()
        times = [t0]
    now = time.time()
    s = 0.0
    for t in times[-20:]:
        age = max(1.0, now - float(t))
        s += age ** (-ACT_D)
    import math
    b = math.log(max(s, 1e-9))
    # 归一到 0~1（B 大约在 -6..0 之间）
    return max(0.0, min(1.0, (b + 6.0) / 6.0))

def _eff_conf(r):
    """有效置信度 = 置信度 × 激活度（ACT-R 式：越常用越牢，久不用会淡）。"""
    return float(r.get("conf", 0.5)) * (0.35 + 0.65 * _activation(r))

def invalidate(fact_id, reason="", new_text=None, source="实测"):
    """Graphiti 式：旧事实作废，可选地由新事实接替（顺应）。"""
    items = _load()
    for r in items:
        if r["id"] == fact_id:
            r["status"] = "invalid"
            r["valid_until"] = time.strftime("%m-%d %H:%M")
            r["invalid_reason"] = str(reason)[:80]
            break
    else:
        return None
    _save(items)
    if new_text:
        new = add("修正", new_text, source)
        if new:
            items = _load()
            for r in items:
                if r["id"] == new["id"]:
                    r["supersedes"] = fact_id
                elif r["id"] == fact_id:
                    r["superseded_by"] = new["id"]
            _save(items)
        return new
    return True


def _load():
    out = []
    if os.path.exists(KB):
        for line in open(KB, encoding="utf-8"):
            try:
                r = json.loads(line)
            except Exception:
                continue
            r.setdefault("conf", _base_conf(r.get("source", "")))
            r.setdefault("status", "active")
            r.setdefault("hits", 0); r.setdefault("miss", 0)
            r.setdefault("access", [r.get("updated_ts") or time.time()])
            if not r.get("updated_ts"):
                r["updated_ts"] = time.time()
            r.setdefault("id", hashlib.md5((r.get("topic","")+r.get("text","")).encode()).hexdigest()[:10])
            out.append(r)
    return out

def _save(items):
    with open(KB, "w", encoding="utf-8") as f:
        for r in items:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

def add(topic, text, source="推断", conf=None):
    items = _load()
    text = re.sub(r"\s+", " ", str(text)).strip()[:400]
    if len(text) < 6: return None
    for r in items:
        if r["text"][:30] == text[:30]:
            r["conf"] = min(1.0, r.get("conf", 0.5) + 0.05)
            r["updated"] = time.strftime("%m-%d %H:%M"); r["updated_ts"] = time.time()
            _save(items); return r
    rec = {"id": hashlib.md5((topic+text).encode()).hexdigest()[:10], "topic": topic[:40],
           "text": text, "source": source, "conf": conf if conf is not None else _base_conf(source),
           "status": "active", "hits": 0, "miss": 0, "updated_ts": time.time(),
           "access": [time.time()],
           "ts": time.strftime("%m-%d %H:%M"),
           "updated": time.strftime("%m-%d %H:%M")}
    items.append(rec); _save(items); return rec

def revise(old_id, new_text, source="实测", reason=""):
    """现实推翻了旧知识：旧条失效，新条接替（Graphiti 式）。"""
    return invalidate(old_id, reason, new_text, source)

def contradict(keyword, evidence=""):
    """某条知识被现实打脸：掉置信度，太低就标记可疑。"""
    items = _load(); changed = 0
    for r in items:
        if keyword and keyword in r["text"] and r.get("status") == "active":
            r["conf"] = max(0.0, r.get("conf", 0.5) - 0.25)
            r["miss"] = r.get("miss", 0) + 1
            r["conflict_with"] = evidence[:60]
            if r["conf"] < 0.3: r["status"] = "suspect"
            r["updated"] = time.strftime("%m-%d %H:%M")
            changed += 1
    if changed: _save(items)
    return changed

def confirm(keyword):
    items = _load(); changed = 0
    for r in items:
        if keyword and keyword in r["text"] and r.get("status") != "retired":
            r["conf"] = min(1.0, r.get("conf", 0.5) + 0.1)
            r["updated_ts"] = time.time()
            r.setdefault("access", []).append(time.time())
            r["access"] = r["access"][-30:]
            r["hits"] = r.get("hits", 0) + 1
            if r["status"] == "suspect" and r["conf"] > 0.5: r["status"] = "active"
            r["updated"] = time.strftime("%m-%d %H:%M")
            changed += 1
    if changed: _save(items)
    return changed

def search(query, k=3, min_conf=0.25):
    q = _tok(query)
    if not q: return []
    scored = []
    for r in _load():
        if r.get("status") in ("retired", "invalid"): continue
        eff = _eff_conf(r)
        if eff < min_conf: continue
        rel = len(q & _tok(r["topic"] + " " + r["text"])) / (len(q) + 1)
        if rel <= 0: continue
        scored.append((rel * (0.4 + 0.6 * eff), r))
    scored.sort(key=lambda x: -x[0])
    return [r for _, r in scored[:k]]

def harvest(screen, room=""):
    n = 0
    for line in (screen or "").splitlines():
        l = line.strip()
        if len(l) < 10: continue
        if re.search(r"你可以|请输入|帮助|说明|应该|需要|任务|提示|指令|用法", l):
            if add(f"{room}·提示", l, "实测"): n += 1
    return n

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "list":
        for r in _load():
            if r["status"] != "retired":
                print(f"[{r['conf']:.2f}/{r['status']}] {r['topic']}: {r['text'][:60]}")
    elif len(sys.argv) > 1 and sys.argv[1] == "contradict":
        print("影响条数:", contradict(sys.argv[2], "命令行实测"))
    else:
        for r in search(" ".join(sys.argv[1:]) or "装水 水源"):
            print(f"[{r['conf']:.2f}] {r['text'][:80]}")
