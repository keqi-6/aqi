"""体检脚本必须尊重 AQI_RUNTIME，不能偷看生产。

历史：`smoke.py` 里写 `base = MUD + "/"`，然后用 `open(base+"map.json")`。
`rt()` 会尊重 `AQI_RUNTIME`，`MUD + "/"` 不会。后果是：在隔离环境（测试、
新实例、换 checkout）里跑体检，读的是**生产运行态**——既可能给出假绿灯
（生产数据新，隔离环境其实是空的），也可能把生产的脏读成自己的。

02 §4 要求测试默认用临时 AQI_RUNTIME、不碰生产；02 §6 要求运行态与代码分开。
这条测试守住：smoke.py 里不许再出现裸路径拼接读运行态文件。

同一轮还加了「服务声明」检查：svc.SERVICES 在册的服务，启动脚本必须存在，
且不能被 `AQI_X:-0` 这种「默认永久关闭」卡住（pilot 就是这么空转的）。
"""
import ast
import os

HERE = os.path.dirname(os.path.abspath(__file__))
MUD = os.path.normpath(os.path.join(HERE, "..", ".."))


def _smoke_src():
    return open(os.path.join(MUD, "smoke.py"), encoding="utf-8").read()


def test_smoke_reads_runtime_through_rt():
    src = _smoke_src()
    assert "rt(" in src, "smoke 必须通过 rt() 取运行态路径"
    assert 'base = MUD + "/"' not in src, "旧的 base 硬拼又回来了，会绕过 AQI_RUNTIME"
    # 去掉注释后再查，避免注释里提到历史写法误报
    code = "\n".join(l.split("#", 1)[0] for l in src.splitlines())
    for name in ("map.json", "state.json", "world.json", "affect.json", "self.md"):
        assert f'"{name}"' in code or f"'{name}'" in code, f"{name} 没有被体检覆盖"
    # 用 AST 看真实代码，而不是正则扫文本：注释/docstring 里提到历史写法不算违规。
    tree = ast.parse(src)
    for node in ast.walk(tree):
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            left = node.left
            if isinstance(left, ast.Name) and left.id == "MUD":
                raise AssertionError(
                    f"smoke.py:{node.lineno} 用 MUD + ... 拼路径，会绕过 AQI_RUNTIME")


def test_smoke_checks_service_declarations():
    """pilot 型静默空转只能静态发现，进程表看不出来。"""
    src = _smoke_src()
    assert "_service_declarations" in src
    assert "SERVICES" in src, "应直接取 svc.SERVICES 求值，而不是用正则猜路径"


def test_service_declaration_check_flags_default_off():
    """把 pilot 那种模式喂给检查函数，必须报出来。"""
    import importlib.util, sys, tempfile, textwrap
    root = tempfile.mkdtemp(prefix="svcdeco-")
    mud = os.path.join(root, "mud")
    os.makedirs(mud)
    with open(os.path.join(mud, "svc.py"), "w", encoding="utf-8") as f:
        f.write(textwrap.dedent(f'''
            SERVICES = {{"ghost": ["bash", "{mud}/ghost.sh"]}}
        '''))
    with open(os.path.join(mud, "ghost.sh"), "w", encoding="utf-8") as f:
        f.write('if [ "${AQI_ENABLE_GHOST:-0}" != "1" ]; then\n  exit 0\nfi\n')

    spec = importlib.util.spec_from_file_location(
        "smoke_probe", os.path.join(MUD, "smoke.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["smoke_probe"] = mod
    spec.loader.exec_module(mod)

    saved = (mod.MUD, sys.path[:])
    try:
        mod.MUD = mud
        sys.path.insert(0, mud)
        sys.modules.pop("svc", None)
        result = mod._service_declarations()
    finally:
        mod.MUD, sys.path[:] = saved
        sys.modules.pop("svc", None)
    assert not result["ok"], "默认永久关闭的服务必须被报出来"
    assert "AQI_ENABLE_GHOST" in result["detail"], result["detail"]


if __name__ == "__main__":
    test_smoke_reads_runtime_through_rt()
    test_smoke_checks_service_declarations()
    test_service_declaration_check_flags_default_off()
    print("smoke 守卫 ok")
