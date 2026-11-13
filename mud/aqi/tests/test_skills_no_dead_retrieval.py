"""skills 模块只留有人调的函数。

历史：`skills.best(effect)` + `aqi/memory/action_words.py` 是一对。
`best()` 用 `r["effect"] == effect` 精确匹配，`action_words.expand()` 负责把
「往东走」「找水喝」这类中文思路展开成命令词——它的 docstring 写的是
「她检索技能时用」。

258e06a 里确实这么用（`learned = skills.best(effect)`）。7bf69b9 把那段重构为
`run_task(task, world, skills)` 之后，调用点消失，`best()` 再没被调过；
检索方式也改成了向量化（`embed_all` + `store.embed`）。于是 `best()` 与
`action_words` 一起变成死代码，而 docstring 仍声称在用——01 §8 的
「把文档当现状」。

R#26 已删除这对。这条测试防止它们长回来。
"""
import ast
import os

HERE = os.path.dirname(os.path.abspath(__file__))
MUD = os.path.normpath(os.path.join(HERE, "..", ".."))


def _public_funcs(path):
    tree = ast.parse(open(path, encoding="utf-8").read())
    return [n.name for n in tree.body
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
            and not n.name.startswith("_")]


def _referenced(name, path):
    """除自身以外的调用点。允许它自己被 `__main__` 里调用——那是脚本入口，
    例如 `python3 skills.py` 跑一次性迁移，也是真实消费者。"""
    text = open(path, encoding="utf-8").read()
    if "__main__" in text and f"{name}()" in text.split("__main__", 1)[1]:
        return True
    for base, dirs, files in os.walk(MUD):
        dirs[:] = [d for d in dirs if d not in ("__pycache__", "tests")]
        for f in files:
            if not f.endswith((".py", ".sh")):
                continue
            full = os.path.join(base, f)
            if os.path.abspath(full) == os.path.abspath(path):
                continue
            try:
                src = open(full, encoding="utf-8").read()
            except Exception:
                continue
            if f"{name}(" in src or f".{name}" in src:
                return True
    return False


def test_skills_has_no_uncalled_retrieval():
    """`best` 曾是死检索；这类「看起来像检索器、实际没人调」的函数不许回流。"""
    path = os.path.join(MUD, "aqi", "memory", "skills.py")
    funcs = _public_funcs(path)
    assert "best" not in funcs, "skills.best 已被删除（检索已向量化），不要加回"
    uncalled = [f for f in funcs if not _referenced(f, path)]
    assert not uncalled, "skills 模块里有没人调用的公开函数: " + ", ".join(uncalled)


def test_action_words_stays_gone():
    assert not os.path.exists(os.path.join(MUD, "aqi", "memory", "action_words.py")), \
        "action_words 是为 skills.best 做中文展开的配件，best 删了它也没有消费者"


if __name__ == "__main__":
    test_skills_has_no_uncalled_retrieval()
    test_action_words_stays_gone()
    print("skills 死检索守卫 ok")
