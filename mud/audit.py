"""项目体检：模块、数据文件、引用。
输出两类问题：没人用的模块 / 被多处读写的文件。
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD") or _os.path.join(_os.environ.get("AQI_ROOT", "/opt/qqbot"), "mud"))
from aqi.core.paths import MUD
import glob, json, os, re, sys
import ast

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


# ---------- 按符号判断，不按“字符串出现过”判断 ----------
#
# 这块原先只有一句 `if f in t`，于是两类谎话都报得出来：
#   1) 假死：runtime 文件是按**键名**访问的。runtime.path()（core/runtime.py:301）
#      对未登记的键回退成 name + ".json"，所以 `KEY = "affordances"` 配
#      `runtime.save(KEY, ...)` 写的正是 affordances.json，可源码里永远不出现
#      这个文件名——17 个活文件因此全被报成孤儿。
#   2) 假活：模块检查用 re.search 扫全文本，注释里提一句名字就能豁免真死码。
# neko@6a76e75 test_plugin_discovery_static.py:1-13 记过同一条教训：结构式检查
# 一旦经由 helper 就会失效。故下面全部落到 AST 的符号引用上。

def _module_string_consts(tree):
    """模块级字符串常量：KEY = "affordances" 这种。

    只认模块顶层 Assign，不认函数内的临时字符串——那不是“这个文件的身份”。
    """
    out = set()
    for node in getattr(tree, "body", []) or []:
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant):
            v = node.value.value
            if isinstance(v, str):
                out.add(v)
    return out


def _runtime_keys(tree):
    """runtime.<fn>("key") 的第一个参数。"""
    out = set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        f = node.func
        if not (isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name)
                and f.value.id == "runtime"):
            continue
        if node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
            out.add(node.args[0].value)
    return out


def _tree_of(source):
    try:
        return ast.parse(source)
    except Exception:
        return None


def _parsed(texts):
    """把 {path: text} 解析成 {path: (tree, keys, consts)}；坏文件跳过。"""
    out = {}
    for p, t in texts.items():
        if not p.endswith(".py"):
            continue
        tree = _tree_of(t)
        if tree is None:
            continue
        out[p] = (tree, _runtime_keys(tree), _module_string_consts(tree))
    return out


def _data_file_is_referenced(key, texts, filename, parsed=None):
    """这个运行态文件有没有活引用。

    三路合一，任一路命中即算活：
      - 有代码写出 "<name>.json" 这个文件名（map.json 这类硬编码路径）；
      - 有 runtime.<fn>("<key>") 调用（world / memory_index 这类登记过的键）；
      - 有模块级字符串常量 "<key>"（affordances / effect_stats 这类未登记键）。
    故意的保守：报“活”最多漏一个死文件，报“死”会让人删掉活代码。
    """
    if filename and any(filename in t for t in texts.values()):
        return True
    name = key
    for tree, keys, consts in (parsed or _parsed(texts)).values():
        if name in keys or name in consts:
            return True
    return False


def unreferenced_data_files(texts):
    """返回确实没人引用的 json/jsonl 文件名列表。"""
    parsed = _parsed(texts)
    dead = []
    for f in data_files():
        if not f.endswith((".json", ".jsonl")):
            continue
        key = f.rsplit(".", 1)[0]
        if not _data_file_is_referenced(key, texts, f, parsed):
            dead.append(f)
    return dead


def _docstring_nodes(tree):
    """所有 docstring 的 ast.Constant 节点。

    docstring 里写“见 mud/eval.py”不是引用。第一版没排掉它们，结果我自己在
    audit.py 的说明里提了一句 mud/eval.py，就让 eval.py 从死码变成了“活”——
    同一类假活，这次是我自己制造的。
    """
    out = set()
    for node in ast.walk(tree):
        if not isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        body = getattr(node, "body", None) or []
        if not body:
            continue
        first = body[0]
        if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) \
                and isinstance(first.value.value, str):
            out.add(id(first.value))
    return out


def _python_file_refs(tree):
    """代码里以 `.py` 文件路径形式出现的模块名。

    两种真实形态：
      - 字符串字面量："pilot_usage.py"
      - 路径拼接表达式：MUD + "/pilot_usage.py"（右操作数是常量字符串）

    subprocess 起子进程时用的是后者（pilot_run.py:77
    `subprocess.run([sys.executable, MUD + "/pilot_usage.py"])`），它不是 import、
    不是 shell、也不是把名字当变量用，前几类检查全都看不见它。

    只认带 `.py` 的字符串，且跳过 docstring：文档里提到某个名字不算引用，否则
    「ghost_module_xyz 的说明」就能豁免一个真死模块。
    """
    docs = _docstring_nodes(tree)
    out = set()
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Constant) and isinstance(node.value, str)):
            continue
        if id(node) in docs:
            continue
        for m in re.finditer(r"([A-Za-z_][A-Za-z0-9_]*)\.py\b", node.value):
            out.add(m.group(1))
    return out


def module_is_referenced(name, texts):
    """这个模块名有没有被真正引用（import / 属性 / 名字 / 路径字面量 / shell）。

    不看注释和文档字符串：它们不是引用，让它们豁免就等于给死码发通行证。
    """
    if not name:
        return False
    probes = (_tree_of(t) for p, t in texts.items() if p.endswith(".py"))
    for tree in probes:
        if tree is None:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    if name in (a.name.split(".")[0], a.name.split(".")[-1]):
                        return True
            elif isinstance(node, ast.ImportFrom):
                if node.module and name == node.module.split(".")[-1]:
                    return True
                for a in node.names:
                    if a.name == name:
                        return True
            elif isinstance(node, ast.Name) and node.id == name:
                return True
            elif isinstance(node, ast.Attribute) and node.attr == name:
                return True
    # 被当成 .py 文件路径拼出来（subprocess 起进程），或外层字符串里带了文件名。
    for p, t in texts.items():
        if not p.endswith(".py"):
            continue
        tree = _tree_of(t)
        if tree is None:
            continue
        if name in _python_file_refs(tree):
            return True
    # shell 也是调用方：`python3 snapshot.py` / `python3 -m aqi.core.watchdog`。
    for p, t in texts.items():
        if not p.endswith((".sh", ".yml", ".yaml")):
            continue
        if re.search(rf"\b{re.escape(name)}(\.py)?\b", t):
            return True
    return False

def _is_test_path(p):
    base = os.path.basename(p)
    return "/tests/" in p.replace("\\", "/") or base.startswith("test_")


def module_only_referenced_by_tests(name, texts):
    """有没有运行时引用；只有测试读它不算活着。

    mud/eval.py 就是这种情况：project.json:16 把它登记成 entrypoint，却没有任何
    调用方（没有 shell 调它、没有 subprocess 起它），唯一提到它的是
    aqi2/tests/test_cadence.py:46——而那条测试读它的源码只是断言“仍然走
    cli_brain”，属于契约，不是可达性。

    这类不能混进“死模块”（有契约在守，删之前得连契约一起处理），也不能算活着
    （生产路径上没人用它）。单列一栏，让人自己决定。
    """
    runtime_texts = {p: t for p, t in texts.items() if not _is_test_path(p)}
    if module_is_referenced(name, {p: t for p, t in runtime_texts.items()
                                   if not p.endswith(f"/{name}.py")}):
        return False
    test_texts = {p: t for p, t in texts.items() if _is_test_path(p)}
    return module_is_referenced(name, test_texts)


def main():
    texts = src_text()
    try: manifest = json.load(open(BASE + "/project.json", encoding="utf-8"))
    except Exception: manifest = {}
    # 只豁免 tools：那些是手工跑的一次性工具，本来就没有调用方。
    # entrypoints 不再豁免——它们被 shell 调，shell 已经在扫描范围内；
    # 再豁免一次，就等于「登记了但没人调」也能过，真死码就藏进白名单里了。
    exempt = {e[:-3] for e in manifest.get("tools", {}).values() if e.endswith(".py")}
    mods = [m for m in modules() if m not in ("audit",)]
    dead, test_only = [], []
    for m in mods:
        if m in exempt or m == "__init__":
            continue
        if module_only_referenced_by_tests(m, texts):
            test_only.append(m)
            continue
        if not module_is_referenced(m, {p: t for p, t in texts.items()
                                        if not p.endswith(f"/{m}.py")}):
            dead.append(m)
    print("== 没人引用的模块 ==")
    for m in dead: print("  -", m)
    if test_only:
        print("\n== 只有测试在读源码的模块（生产路径没有调用方）==")
        for m in test_only: print("  -", m)

    print("\n== 数据文件的引用次数 ==")
    orphans = unreferenced_data_files(texts)
    for f in orphans:
        print(f"  ⚠ {f} 没有被代码引用")
    if not orphans:
        print("  全部有引用")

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
