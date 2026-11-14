"""catalog 只留有人调的函数：删掉的 is_dangerous 不许回流。

历史：`ad27ec9`「冷修复——删掉多代并存，只留一条活链」删掉了 test_catalog 里
唯一调用 `catalog.is_dangerous("kill")` 的断言，但把 `is_dangerous()` 函数和它
专用的 `DANGER` 常量（26 项）留下了。于是 catalog 里有一个"看起来是安全门禁、
实际没有任何调用方"的函数——读者会误以为危险命令被拦着。

对照：同文件的 `is_readonly()` 被 `mud/aqi/cli_service.py:150` 真实调用，是活的。
所以问题不是"catalog 里不该有判断函数"，而是这个特定的判断没有消费者。

注意 `mud/aqi/memory/actions.py:88` 也有一个 `DANGER`（11 项，少了 suicide、
多了 team/steal/throw），那个是"学习时挑新命令试、避开危险动作"的过滤表，
和安全门禁语义不同，**保留**，不要合并。

R#29 删掉了 `catalog.is_dangerous` 与 `catalog.DANGER`。
"""
import ast
import os

HERE = os.path.dirname(os.path.abspath(__file__))
MUD = os.path.normpath(os.path.join(HERE, "..", ".."))


def _catalog_src():
    return open(os.path.join(MUD, "aqi", "catalog.py"), encoding="utf-8").read()


def test_is_dangerous_stays_gone():
    src = _catalog_src()
    assert "def is_dangerous" not in src, \
        "catalog.is_dangerous 没有调用方（唯一调用它的测试在 ad27ec9 被删），不要加回"
    assert "DANGER" not in src, \
        "catalog.DANGER 只服务 is_dangerous，一并删除；动作过滤表在 memory/actions.py"


def test_is_readonly_still_alive():
    """对照组：不能因为删了一个判断函数就顺手删掉另一个活的。"""
    src = _catalog_src()
    assert "def is_readonly" in src
    cli = open(os.path.join(MUD, "aqi", "cli_service.py"), encoding="utf-8").read()
    assert "is_readonly" in cli, "is_readonly 的生产调用方不见了"


def test_actions_danger_list_is_separate():
    """两个 DANGER 语义不同，不许合并成一份。"""
    acts = open(os.path.join(MUD, "aqi", "memory", "actions.py"),
                encoding="utf-8").read()
    tree = ast.parse(acts)
    found = False
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id == "DANGER":
                    found = True
    assert found, "memory/actions.py 的 DANGER（学习过滤表）不该被删"


if __name__ == "__main__":
    test_is_dangerous_stays_gone()
    test_is_readonly_still_alive()
    test_actions_danger_list_is_separate()
    print("catalog 死判断守卫 ok")
