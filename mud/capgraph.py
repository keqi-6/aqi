"""能力/数据流图：谁写、谁读同一份东西（比 import 图更接近真实联系）。"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD") or _os.path.join(_os.environ.get("AQI_ROOT", "/opt/qqbot"), "mud"))
from aqi.core.paths import ROOT, MUD
import os, re, json
from collections import defaultdict

ROOT = MUD + ""
FILES = []
for base in ("aqi", "plugins", "brain.py", "reflect3.py", "mcp_server.py", "mcp_qq.py",
             "spontaneous.py", "pilot_run.py", "consolidate.py", "memory_os.py", "daemon.sh"):
    p = os.path.join(ROOT, base)
    if os.path.isdir(p):
        for d, _, fs in os.walk(p):
            FILES += [os.path.join(d, f) for f in fs if f.endswith(".py") and "__pycache__" not in d]
    elif os.path.isfile(p): FILES.append(p)
FILES.append("/opt/astrbot/data/plugins/astrbot_plugin_persona_live/main.py")

RUNTIME = ["world", "state", "map", "affect", "people", "intents", "objectives", "group_memory", "group_style"]
NS = ["facts", "events", "skills", "self", "actions", "notes"]

def name(p):
    if "astrbot_plugin_persona_live" in p: return "qq.persona"
    r = os.path.relpath(p, ROOT)[:-3].replace("/", ".")
    return r[:-9] if r.endswith(".__init__") else r

def scan():
    use = defaultdict(lambda: {"read": set(), "write": set()})
    for p in FILES:
        try: s = open(p, encoding="utf-8").read()
        except Exception: continue
        m = name(p)
        for k in RUNTIME:
            for mt in re.finditer(rf'runtime\.(load|save|update)\(\s*["\']{k}["\']', s):
                use[f"data.{k}"]["read" if mt.group(1) == "load" else "write"].add(m)
        for ns in NS:
            for mt in re.finditer(rf'(put|query|remember)\(\s*["\']{ns}["\']', s):
                use[f"store.{ns}"]["read" if mt.group(1) == "query" else "write"].add(m)
        if "bus.push" in s: use["bus.jsonl"]["write"].add(m)
        if "bus.recent" in s or "unread_qq" in s: use["bus.jsonl"]["read"].add(m)
    return use

def main():
    use = scan()
    print(f"数据/能力节点 {len(use)}\n")
    hubs = []
    for k, v in use.items():
        r, w = sorted(v["read"]), sorted(v["write"])
        if not r and not w: continue
        hubs.append((len(r) + len(w), k, r, w))
    for n, k, r, w in sorted(hubs, reverse=True):
        print(f"■ {k}  写={len(w)} 读={len(r)}")
        if w: print("   写:", ", ".join(w[:6]) + ("..." if len(w) > 6 else ""))
        if r: print("   读:", ", ".join(r[:6]) + ("..." if len(r) > 6 else ""))
        if not r: print("   ⚠ 只写不读（断了）")
        if not w and k.startswith("data."): print("   ⚠ 只读不写（可能没人维护）")
    open("/tmp/capgraph.json", "w").write(json.dumps({k: {"read": sorted(v["read"]), "write": sorted(v["write"])} for k, v in use.items()}, ensure_ascii=False, indent=1))
    print("\n明细: /tmp/capgraph.json")

if __name__ == "__main__":
    main()
