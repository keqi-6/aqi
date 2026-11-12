"""静态调用网：解析 aqi/、plugins/、入口脚本的 import 依赖，输出 DOT / Mermaid。"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD") or _os.path.join(_os.environ.get("AQI_ROOT", "/opt/qqbot"), "mud"))
from aqi.core.paths import ROOT, MUD
import ast, os

ROOT = MUD + ""
CLUSTERS = {"aqi/core": "core", "aqi/body": "body", "aqi/memory": "memory",
            "aqi/mind": "mind", "aqi/social": "social", "plugins": "plugins"}

def modname(path):
    rel = os.path.relpath(path, ROOT)[:-3].replace("/", ".")
    if rel.endswith(".__init__"): rel = rel[:-9]
    return rel

def collect():
    files = []
    for base in ("aqi", "plugins"):
        for d, _, fs in os.walk(os.path.join(ROOT, base)):
            for f in fs:
                if f.endswith(".py") and "__pycache__" not in d:
                    files.append(os.path.join(d, f))
    for f in os.listdir(ROOT):
        if f.endswith(".py") and f not in ("callgraph.py",):
            files.append(os.path.join(ROOT, f))
    return files

def imports_of(path):
    try: tree = ast.parse(open(path, encoding="utf-8").read())
    except Exception: return []
    out = []
    for n in ast.walk(tree):
        if isinstance(n, ast.ImportFrom) and n.module and n.module.startswith(("aqi", "plugins")):
            out.append(n.module)
        elif isinstance(n, ast.Import):
            for a in n.names:
                if a.name.startswith(("aqi", "plugins")): out.append(a.name)
    return out

def build():
    files = collect()
    mods = {modname(p): p for p in files}
    edges = set()
    for m, p in mods.items():
        for im in imports_of(p):
            # 归到存在的模块
            if im in mods: edges.add((m, im))
            else:
                for cand in mods:
                    if cand.startswith(im + "."):
                        edges.add((m, cand))
    return mods, edges

def cluster(m):
    for k, v in CLUSTERS.items():
        if m.startswith(k.replace("/", ".")): return v
    return "entry"

def dot(mods, edges, path="/tmp/callgraph.dot"):
    lines = ["digraph G {", 'rankdir=LR; node [shape=box,fontname="Helvetica",fontsize=10];']
    for c in ("core", "body", "memory", "mind", "social", "plugins", "entry"):
        ms = [m for m in mods if cluster(m) == c]
        if not ms: continue
        lines.append(f'subgraph cluster_{c} {{ label="{c}"; style=dashed;')
        for m in sorted(ms):
            lines.append(f'  "{m}";')
        lines.append("}")
    for a, b in sorted(edges):
        lines.append(f'  "{a}" -> "{b}";')
    lines.append("}")
    open(path, "w").write("\n".join(lines))
    return path

def mermaid(edges):
    out = ["graph LR"]
    for a, b in sorted(edges):
        out.append(f"  {a.replace('.','_')}[{a}] --> {b.replace('.','_')}[{b}]")
    return "\n".join(out)

def report(mods, edges):
    indeg = {m: 0 for m in mods}; outdeg = {m: 0 for m in mods}
    for a, b in edges:
        outdeg[a] = outdeg.get(a, 0) + 1; indeg[b] = indeg.get(b, 0) + 1
    print(f"模块 {len(mods)} | 依赖边 {len(edges)}")
    print("\n没有任何模块引用（入口/孤立）：")
    for m in sorted(mods):
        if indeg.get(m, 0) == 0 and outdeg.get(m, 0) > 0:
            print("  ", m, f"-> {outdeg[m]} 个依赖")
    print("\n只被引用、不引用别人（叶子）：")
    for m in sorted(mods):
        if outdeg.get(m, 0) == 0 and indeg.get(m, 0) > 0:
            print("  ", m, f"<- {indeg[m]} 次")
    print("\n枢纽（双向都高）：")
    for m in sorted(mods, key=lambda x: -(indeg.get(x, 0) * outdeg.get(x, 0)))[:8]:
        if indeg.get(m, 0) and outdeg.get(m, 0):
            print(f"   {m}: in={indeg[m]} out={outdeg[m]}")

if __name__ == "__main__":
    mods, edges = build()
    p = dot(mods, edges)
    report(mods, edges)
    print("\nDOT:", p)
    open(MUD + "/callgraph.mmd", "w").write(mermaid(edges))
