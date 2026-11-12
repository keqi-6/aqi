"""项目体检：模块、数据文件、引用。
输出两类问题：没人用的模块 / 被多处读写的文件。
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD") or _os.path.join(_os.environ.get("AQI_ROOT", "/opt/qqbot"), "mud"))
from aqi.core.paths import MUD
import glob, json, os, re, sys

BASE = MUD + ""
sys.path.insert(0, BASE)

def modules():
    out = []
    for pat in ("/*.py", "/aqi/*/*.py", "/aqi2/*.py"):
        for p in glob.glob(BASE + pat):
            if "__init__" in p: continue
            out.append(os.path.basename(p)[:-3])
    return sorted(out)

def src_text():
    """全仓库的源码文本，用于“这名字还有没有人提”。

    以前只扫 mud/*.py、mud/aqi/*/*.py、mud/plugins/*/*.py，漏掉仓库根的
    plugins/（AstrBot 插件，最大的调用方）和 mud/aqi2/，于是 aqi.social 的
    模块被报成“没人引用”，而 persona_live/main.py 里引了十几次。

    后来发现同一个坑还有一半没补：**shell 也是调用方**。daemon.sh 调
    snapshot.py / wake.py、svc.py 调 aqi2/cli_service.py、watchdog.sh 调
    aqi/core/watchdog.py，这些名字一个都不在 .py 里，于是它们只能靠
    project.json 的 entrypoints 白名单豁免——白名单一长，真死码就藏进去了。
    现在把 shell 和 yml 一起扫，白名单只留给扫描器确实看不见的手工工具。
    """
    t = {}
    for pat in ("/*.py", "/aqi/*/*.py", "/aqi2/*.py", "/aqi2/*/*.py",
                "/plugins/*/*.py", "/plugins/*/*/*.py",
                "/*.sh", "/aqi/*/*.py", "/*.yml", "/*.yaml"):
        for p in glob.glob(BASE + pat):
            try: t[p] = open(p, encoding="utf-8").read()
            except Exception: pass
    repo = os.path.dirname(BASE)
    for pat in ("/plugins/*/*.py", "/scripts/*.py", "/scripts/*.sh",
                "/docker/*.sh", "/docker/*.yml", "/*.sh", "/compose.yaml"):
        for p in glob.glob(repo + pat):
            try: t[p] = open(p, encoding="utf-8").read()
            except Exception: pass
    return t

def refs(name, texts, self_path=None):
    n = 0
    for p, t in texts.items():
        if self_path and p.endswith(self_path): continue
        if re.search(rf"\b{re.escape(name)}\b", t): n += 1
    return n

def data_files():
    out = []
    for pat in ("*.json", "*.jsonl", "*.md", "*.db"):
        for p in glob.glob(BASE + "/" + pat):
            out.append(os.path.basename(p))
    return sorted(out)

def main():
    texts = src_text()
    try: manifest = json.load(open(BASE + "/project.json", encoding="utf-8"))
    except Exception: manifest = {}
    # 只豁免 tools：那些是手工跑的一次性工具，本来就没有调用方。
    # entrypoints 不再豁免——它们被 shell 调，shell 已经在扫描范围内；
    # 再豁免一次，就等于「登记了但没人调」也能过，真死码就藏进白名单里了。
    exempt = {e[:-3] for e in manifest.get("tools", {}).values() if e.endswith(".py")}
    mods = [m for m in modules() if m not in ("audit",)]
    dead = [m for m in mods if m not in exempt and refs(m, texts, self_path=f"{m}.py") == 0 and m != "__init__"]
    print("== 没人引用的模块 ==")
    for m in dead: print("  -", m)

    print("\n== 数据文件的引用次数 ==")
    for f in data_files():
        cnt = sum(1 for t in texts.values() if f in t)
        if f.endswith((".json", ".jsonl")) and cnt == 0:
            print(f"  ⚠ {f} 没有被代码引用")

    # 新旧两套账
    try:
        from aqi.core import store as S
        st = S.stats()
        print("\n== 统一存储 ==", st)
    except Exception as e:
        print("存储检查失败:", e)

    # 直接读写旧文件的代码
    print("\n== 仍直接读写旧文件的模块 ==")
    for f in ("map.json", "objectives.json", "world.json", "state.json", "self.md"):
        users = [os.path.basename(p) for p, t in texts.items() if f in t]
        if users: print(f"  {f}: {', '.join(sorted(set(users)))}")

if __name__ == "__main__":
    main()
