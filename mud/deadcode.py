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
    """被检查的对象：mud/ 下的实现 + 部署侧插件。

    扫描范围曾经只有 mud/*.py、mud/aqi/*/、mud/plugins/*/，于是 aqi2/ 和仓库根
    plugins/ 里的调用方全被当成不存在：presence.transport_event 的真实调用方是
    aqi2/cli_body.py，qq_context 那一大批的真实调用方是仓库根
    plugins/astrbot_plugin_persona_live/main.py（AstrBot 插件）。93 条报告里 35 条
    是这么来的假死码（R#16）。

    但“被检查对象”不能无限扩：aqi2/ 和根 plugins/ 是**使用方**，它们自己的顶层
    函数由各自的契约测试覆盖，混进来只会多出没人读的条目。所以这里只把使用方
    补进 callers()，被检查集合仍是 mud/ 下的实现。
    """
    out = glob.glob(BASE + "/*.py") + glob.glob(BASE + "/aqi/*/*.py") + glob.glob(BASE + "/plugins/*/*.py")
    out += [f for f in EXTRA if os.path.exists(f)]
    return [f for f in out if not f.endswith(("__init__.py",)) and "tests/" not in f]


def callers():
    """谁算“使用方”：mud/ 全部实现 + aqi2/ + 仓库根 plugins/。

    这部分只用来收集名字，不产出报告条目。
    """
    out = list(files())
    out += glob.glob(BASE + "/aqi2/*.py") + glob.glob(BASE + "/aqi2/*/*.py")
    out += glob.glob(ROOT + "/plugins/*/*.py") + glob.glob(ROOT + "/plugins/*/*/*.py")
    out += glob.glob(ROOT + "/scripts/*.py")
    return [f for f in out if not f.endswith("__init__.py") and "/tests/" not in f and "tests/" not in f]
def parse_all(paths=None):
    out = {}
    for f in (paths if paths is not None else files()):
        try: out[f] = ast.parse(open(f, encoding="utf-8").read())
        except Exception as e:
            print("解析失败", f, e)
    return out
def idents(tree):
    """文件里被“用到”的名字：Name + Attribute。

    故意不收 import 进来的名字：那样“未使用的 import”检查会全部失效——每个
    import 名都会因为自己而显得“被用过”。（R#18 第一版就是这么错的，报告从
    120 条掉到 4 条。）
    """
    return {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} | \
           {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}


def registered_names(tree):
    """被装饰器“注册”进去的名字，运行时不靠调用方显式调用。

    典型是 HTTP 路由：emb_server.py 的
        @app.post("/v1/embeddings")
        async def embeddings(req): ...
    没人 import 也没人调 embeddings，是 FastAPI 按路由表调它。同理还有
    @app.get("/health") 的 health、注册到事件总线的 on_* 钩子。

    判据只认“顶层 def/class 上挂了装饰器”这一种明确形态，不猜装饰器语义：
    挂装饰器的顶层定义，框架随时可能按名字回调它，静态说它死就是不严谨。
    """
    out = set()
    for n in tree.body:
        if not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        if n.decorator_list:
            out.add(n.name)
    return out


def plugin_entry_classes(tree, path=""):
    """插件目录里继承宿主基类的入口类，由宿主按目录发现后实例化。

    AstrBot 插件不 import 也不调 PersonaLive / TimeAwarePlugin：它扫描
    data/plugins/*/main.py，把里面的 Star 子类实例化。静态看就是“没人用”。

    判据只认一种明确形态：文件位于 plugins 目录下、顶层类、基类名是 Star。
    不按“名字像插件”猜。
    """
    out = set()
    if "plugins" not in path.replace("\\", "/"):
        return out
    for n in tree.body:
        if not isinstance(n, ast.ClassDef):
            continue
        for b in n.bases:
            if isinstance(b, ast.Name) and b.id == "Star":
                out.add(n.name)
            elif isinstance(b, ast.Attribute) and b.attr == "Star":
                out.add(n.name)
    return out


def names_in_outer_strings(tree):
    """被写进字符串、交给 python3 -c 执行的名字。

    daemon.sh:62 是
        python3 -c "...;from aqi.core import store as S;S.export_jsonl('...')"
    export_jsonl 既不是 import、也不是把名字当变量用，只在字符串里被调用。
    这里把源码中所有字符串常量里出现的标识符收进来——是近似，会偏保守
    （宁可漏报也不误报真死码），因为字符串里出现的名字无法可靠区分是调用
    还是提及。
    """
    out = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            for m in re.finditer(r"[A-Za-z_][A-Za-z0-9_]*", n.value):
                out.add(m.group(0))
    return out


def imported_originals(tree):
    """import 语句带进来的原始名，含别名形式。

    `from aqi.game.turn import take as _take_turn` 用的是别名 _take_turn，
    原始名 take 不会作为 Name/Attribute 出现。只看 idents 的话，turn.take——
    brain.py:247 别名导入后立刻调用、整条主循环都经过它——会被报成“没人调用”。
    所以判断“某个定义有没有人用”时，要额外认这组名字；但判断“某个 import 有
    没有用到”时不能用它，两者方向相反。
    """
    out = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.ImportFrom):
            for a in n.names:
                out.add(a.name)
        elif isinstance(n, ast.Import):
            for a in n.names:
                out.add(a.name.split(".")[-1])
    return out
def defs(tree):
    out = []
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out.append(n.name)
    return out
def imports(tree):
    """(名字, 行号)。跳过 __future__：它的语义是改变本文件编译行为，按定义
    不会被当名字引用，报成"未使用 import"是错的（R#25）。"""
    out = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names: out.append((a.asname or a.name.split(".")[0], n.lineno))
        elif isinstance(n, ast.ImportFrom):
            if n.module == "__future__":
                continue
            for a in n.names: out.append((a.asname or a.name, n.lineno))
    return out


def unused_defs_in_source(path, source, other_sources):
    """一个源文件里，既没被别的文件当名字用过、也没在本文件内用过的顶层定义。

    抽成纯函数是为了能被测：范围出错时报告会整片失真，而要证明“范围对了”必须
    能拿构造样本验，不能只看真实仓库碰巧报了几条。
    """
    tree = ast.parse(source)
    names = (idents(tree) | imported_originals(tree)
             | registered_names(tree) | names_in_outer_strings(tree)
             | plugin_entry_classes(tree, path))
    others = {}
    for p, t in other_sources.items():
        try:
            sub = ast.parse(t)
        except Exception:
            continue
        others[p] = (idents(sub) | imported_originals(sub)
                     | registered_names(sub) | names_in_outer_strings(sub)
                     | plugin_entry_classes(sub, p))
    out = []
    for d in defs(tree):
        if d.startswith("_") or d.startswith(("on_", "stage_")):
            continue
        used_elsewhere = any(d in s for s in others.values())
        used_here = d in names
        if not used_elsewhere and not used_here:
            out.append(d)
    return out


def test_sources():
    """测试源文件：只用来抑制误报，不进 callers()。

    为什么单列：测试引用**不是**生产能力。把测试并进 callers() 会让一条真死码
    因为被测试碰过就变活——那就把"没人用"和"只有测试守着"混成了一件好事。
    两栏分开报，让人分别判断（R#23）。
    """
    out = glob.glob(BASE + "/tests/*.py") + glob.glob(BASE + "/aqi2/tests/*.py") \
        + glob.glob(BASE + "/aqi2/tests/*/*.py")
    return [f for f in out if not f.endswith("__init__.py")]


def _reported_defs():
    """[(abs路径, 相对路径, 名字, 是否只被测试引用)]。

    判据仍是"生产里没人叫"；测试引用只决定归到哪一栏，不决定报不报。
    """
    trees = parse_all()
    callers_trees = parse_all(callers())
    allnames = {f: (idents(t) | imported_originals(t)
                    | registered_names(t) | names_in_outer_strings(t)
                    | plugin_entry_classes(t, f))
                for f, t in callers_trees.items()}
    testnames = {}
    for f, t in parse_all(test_sources()).items():
        testnames[f] = (idents(t) | imported_originals(t))
    out = []
    for f, t in trees.items():
        names = (idents(t) | imported_originals(t)
                 | registered_names(t) | names_in_outer_strings(t)
                 | plugin_entry_classes(t, f))
        for d in defs(t):
            if d.startswith("_") or d.startswith(("on_", "stage_")):
                continue
            others = any(d in allnames[g] for g in allnames if g != f)
            inner = d in names
            if others or inner:
                continue
            guarded = any(d in ns for g, ns in testnames.items()
                          if os.path.abspath(g) != os.path.abspath(f))
            out.append((f, os.path.relpath(f, BASE), d, guarded))
    return out


def truly_dead_functions():
    """连测试都不引用的：真没人用的能力，可以考虑删。"""
    return [(rel, d) for _, rel, d, guarded in _reported_defs() if not guarded]


def test_only_functions():
    """只有测试在守的：生产路径不达，但契约可能还要——不能按死码处理。"""
    return [(rel, d) for _, rel, d, guarded in _reported_defs() if guarded]


def dead_functions():
    """两栏合并，供测试断言某条具体条目不在里面。"""
    return truly_dead_functions() + test_only_functions()


def main():
    trees = parse_all()
    # 使用方要包括 aqi2/ 与仓库根 plugins/：它们是真实调用方（见 callers()）。
    callers_trees = parse_all(callers())
    allnames = {}
    for f, t in trees.items():
        allnames[f] = idents(t)
    for f, t in callers_trees.items():
        allnames[f] = idents(t)
    # 全库名字使用（含 shell 脚本里 python 调用）
    used = set()
    for f, s in allnames.items(): used |= s
    for sh in glob.glob(ROOT + "/*.sh") + glob.glob(BASE + "/*.sh") + glob.glob(ROOT + "/docker/*.sh"):
        try: used |= set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", open(sh, encoding="utf-8").read()))
        except Exception: pass
    print("== 可能没人调用的顶层定义（连测试都不引用）==")
    for f, d in truly_dead_functions():
        print(f"  {f}: {d}")
    print("\n== 只有测试在守的顶层定义（生产路径不达，删前先问契约还要不要）==")
    for f, d in test_only_functions():
        print(f"  {f}: {d}")
    print("\n== 未使用的 import ==")
    # re-export 兼容层：名字在本文件没被用到，但别的文件以 `模块.名字` 形式调用。
    # 典型是 aqi/mind/worldmap.py —— 它是地图核心的兼容层，learning.py:240 调
    # `worldmap.record_move(...)`、context.py:10 调 `worldmap.summary(...)`。
    # 只按本文件 Name 用法判定会把这类对外 API 当成死 import 删掉，进而打断
    # 真实调用链（R#25 第一版就是这么错的，core 从 174/174 掉到 172/174）。
    #
    # 判据必须精确到"本模块"：不能用全库属性名集合，那等于把所有同名属性都算
    # 成引用，检查会形同虚设（R#18 第一版从 120 条掉到 4 条就是这么错的）。
    # 做法：对每个文件，找出它在别处被用作模块前缀的那些别名，只把这些别名
    # 上的属性名算作该文件的对外 API。
    #
    # 仍有一类看不见：字符串形式的引用，例如
    #   patch("aqi.mind.worldmap.get_shop", return_value=[])
    #   {"shop": "aqi.mind.worldmap.get_shop"}   # 插件钩子映射表
    # 这类要人工判断。目前唯一一条残留就是 worldmap.get_shop，保留是对的。
    imported_as = {}
    for g, t in list(trees.items()) + list(callers_trees.items()):
        for n in ast.walk(t):
            if isinstance(n, ast.ImportFrom) and n.module:
                for a in n.names:
                    # `from aqi.mind import worldmap` 与 `... as worldmap` 都要算：
                    # 前者的模块名本身就成了本地别名。
                    alias = a.asname or a.name
                    mod = (n.module + "." + a.name).replace(".", "/") + ".py"
                    imported_as.setdefault(alias, set()).add(mod)
            elif isinstance(n, ast.Import):
                for a in n.names:
                    alias = a.asname or a.name.split(".")[0]
                    imported_as.setdefault(alias, set()).add(a.name.replace(".", "/") + ".py")
    attrs_by_alias = {}
    for g, t in list(trees.items()) + list(callers_trees.items()):
        for n in ast.walk(t):
            if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name):
                attrs_by_alias.setdefault(n.value.id, set()).add(n.attr)
    def _reexported(path):
        """本文件被别处以某别名 import 时，那些别名上出现过的属性名。"""
        rel = os.path.relpath(path, BASE)
        out = set()
        for alias, mods in imported_as.items():
            if rel in mods or path in mods:
                out |= attrs_by_alias.get(alias, set())
        return out
    for f, t in trees.items():
        names = idents(t)
        api = _reexported(f)
        for name, line in imports(t):
            if name not in names and name not in api:
                print(f"  {os.path.relpath(f, BASE)}:{line}  {name}")
if __name__ == "__main__":
    main()
