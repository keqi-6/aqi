"""守卫：禁止「同一个函数作用域里，名字在绑定之前被读取」（F823 类死代码）。

来源：persona_live:778 `threading` 在 816 行才 import → 整段记忆写入永远抛
      UnboundLocalError 并被 except 吞掉（10-29 15:34 起静默 19 小时）。
参考：pyflakes@5324946 pyflakes/checker.py:1021 handleNodeLoad + scopeStack
      （先建本地绑定表，再看使用是否早于任何绑定）。

规则：函数体内有绑定（赋值/import/for/with/except/def/class/海象）的名字，
      如果某次读取的行号早于**最早**的绑定行号，就是死代码。嵌套函数各自成域。
"""
import ast
import os

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SCAN = [
    os.path.join(ROOT, "plugins"),
    os.path.join(ROOT, "mud", "aqi"),
    os.path.join(ROOT, "mud", "aqi2"),
]
SKIP_DIRS = {"tests", "__pycache__", "emb", ".git"}


def _iter_py():
    for base in SCAN:
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for fn in filenames:
                if fn.endswith(".py"):
                    yield os.path.join(dirpath, fn)


def _targets(node):
    """赋值目标里的名字。"""
    out = []
    for n in ast.walk(node):
        if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
            out.append(n.id)
    return out


def _bindings(fn):
    """该函数自己这一层的绑定：名字 → 最早行号。"""
    out = {}

    def add(name, line):
        if name and (name not in out or line < out[name]):
            out[name] = line

    # 形参也是本地绑定
    a = fn.args
    for arg in (list(a.posonlyargs) + list(a.args) + list(a.kwonlyargs)
                + [x for x in (a.vararg, a.kwarg) if x is not None]):
        add(arg.arg, fn.lineno)

    stack = list(fn.body)
    while stack:
        node = stack.pop()
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            # 嵌套函数/类的名字本身是绑定，内部另算作用域
            add(getattr(node, "name", ""), node.lineno)
            continue
        if isinstance(node, ast.Lambda):
            continue
        if isinstance(node, ast.Import):
            for a in node.names:
                add((a.asname or a.name).split(".")[0], node.lineno)
        elif isinstance(node, ast.ImportFrom):
            for a in node.names:
                if a.name != "*":
                    add(a.asname or a.name, node.lineno)
        elif isinstance(node, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
            for name in _targets(node):
                add(name, node.lineno)
        elif isinstance(node, (ast.For, ast.AsyncFor)):
            for name in _targets(node.target):
                add(name, node.lineno)
        elif isinstance(node, (ast.With, ast.AsyncWith)):
            for item in node.items:
                if item.optional_vars is not None:
                    for name in _targets(item.optional_vars):
                        add(name, node.lineno)
        elif isinstance(node, ast.ExceptHandler) and node.name:
            add(node.name, node.lineno)
        elif isinstance(node, ast.NamedExpr):
            for name in _targets(node.target):
                add(name, node.lineno)
        elif isinstance(node, ast.Global) or isinstance(node, ast.Nonlocal):
            for name in node.names:
                add(name, node.lineno)
        for child in ast.iter_child_nodes(node):
            stack.append(child)
    return out


def _reads_before(fn, binds):
    bad = []
    stack = list(fn.body)
    while stack:
        node = stack.pop()
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef,
                             ast.Lambda, ast.ListComp, ast.SetComp,
                             ast.DictComp, ast.GeneratorExp)):
            continue
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id in binds:
            if node.lineno < binds[node.id]:
                bad.append((node.id, node.lineno, binds[node.id]))
        for child in ast.iter_child_nodes(node):
            stack.append(child)
    return bad


def check(path):
    tree = ast.parse(open(path, encoding="utf-8").read(), filename=path)
    problems = []
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        binds = _bindings(fn)
        if not binds:
            continue
        for name, used_at, bound_at in _reads_before(fn, binds):
            problems.append(
                f"{path}:{used_at} 读取 {name!r}，但该名字在这个函数里最早 {bound_at} 行才绑定")
    return problems


def test_no_use_before_local_binding():
    problems = []
    for p in _iter_py():
        try:
            problems += check(p)
        except SyntaxError as e:  # 语法坏的文件由别的测试拦
            problems.append(f"{p}: SyntaxError {e}")
    assert problems == [], "\n".join(problems)


if __name__ == "__main__":
    test_no_use_before_local_binding()
    print("local-binding shadow guard ok")
