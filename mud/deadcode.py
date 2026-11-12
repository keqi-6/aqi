"""静态审计：未被引用的顶层函数/类、未使用的 import、孤儿脚本。
只做静态判断，不执行代码。
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD") or _os.path.join(_os.environ.get("AQI_ROOT", "/opt/qqbot"), "mud"))
from aqi.core.paths import ROOT, MUD
import ast, glob, os, re
BASE = MUD + ""
EXTRA = ["/opt/astrbot/data/plugins/astrbot_plugin_persona_live/main.py",
         "/opt/astrbot/data/plugins/astrbot_plugin_timeaware/main.py"]
def files():
    out = glob.glob(BASE + "/*.py") + glob.glob(BASE + "/aqi/*/*.py") + glob.glob(BASE + "/plugins/*/*.py")
    out += [f for f in EXTRA if os.path.exists(f)]
    return [f for f in out if not f.endswith(("__init__.py",)) and "tests/" not in f]
def parse_all():
    out = {}
    for f in files():
        try: out[f] = ast.parse(open(f, encoding="utf-8").read())
        except Exception as e:
            print("解析失败", f, e)
    return out
def idents(tree):
    return {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} | \
           {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
def defs(tree):
    out = []
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out.append(n.name)
    return out
def imports(tree):
    out = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names: out.append((a.asname or a.name.split(".")[0], n.lineno))
        elif isinstance(n, ast.ImportFrom):
            for a in n.names: out.append((a.asname or a.name, n.lineno))
    return out
def main():
    trees = parse_all()
    allnames = {}
    for f, t in trees.items():
        allnames[f] = idents(t)
    # 全库名字使用（含 shell 脚本里 python 调用）
    used = set()
    for f, s in allnames.items(): used |= s
    for sh in glob.glob(ROOT + "/*.sh") + glob.glob(BASE + "/*.sh"):
        try: used |= set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", open(sh, encoding="utf-8").read()))
        except Exception: pass
    print("== 可能没人调用的顶层定义 ==")
    for f, t in trees.items():
        own = os.path.basename(f)[:-3]
        for d in defs(t):
            if d.startswith("_") or d.startswith(("on_", "stage_")): continue
            # 自己被别的文件引用，或本文件内被用（含插件钩子约定）
            others = any(d in allnames[g] for g in allnames if g != f)
            inner = d in {n.id for n in ast.walk(t) if isinstance(n, ast.Name)}
            if not others and not inner:
                print(f"  {os.path.relpath(f, BASE)}: {d}")
    print("\n== 未使用的 import ==")
    for f, t in trees.items():
        names = idents(t)
        for name, line in imports(t):
            if name not in names:
                print(f"  {os.path.relpath(f, BASE)}:{line}  {name}")
if __name__ == "__main__":
    main()
