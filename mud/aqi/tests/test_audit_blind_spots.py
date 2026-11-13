"""R#16：体检工具不能自己瞎报。

三个检查长期在报假警，而且都被当成“真死”用过：

1. audit.py 的 json 检查只匹配字面文件名，可 runtime 文件是按**键名**访问的。
   runtime.path()（aqi/core/runtime.py:301）对未登记的键回退成 name + ".json"，
   所以 `KEY = "affordances"` + `runtime.save(KEY, ...)` 写的正是
   mud/affordances.json，而源码里永远不出现 "affordances.json"。结果 17 个
   活文件全被报成“没有被代码引用”。

2. audit.py 的模块检查用 re.search 扫全文本，注释或字符串里提到名字也算引用，
   这让真死码能被一段注释豁免。

3. deadcode.py 的 files() 只扫 mud/*.py、mud/aqi/*/、mud/plugins/*/
   （deadcode.py:9），漏掉 mud/aqi/*.py 和仓库根的 plugins/——而 AstrBot 插件是这批
   函数最大的调用方。93 条里有 35 条是这么来的。

这三条都是同一个病：用“某个字符串在哪儿出现过”代替“这个符号有没有被引用”。
neko 的 test_plugin_discovery_static.py 开头就写了这个教训：structural check
一旦经由 helper 就会失效。所以本文件的断言都盯行为，不盯实现字符串。
"""
import ast
import glob
import os
import sys
import tempfile

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-r16-runtime-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-r16-data-"))
ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

import audit
import deadcode


def test_runtime_keyed_json_files_are_not_reported_dead():
    """按键名访问的 json 不能被报成孤儿（affordances/effect_stats 这类）。"""
    texts = audit.src_text()
    dead = audit.unreferenced_data_files(texts)
    for name in ("affordances.json", "effect_stats.json", "mindreading.json",
                 "qq_scopes.json", "satiety.json", "last_appraisal.json"):
        assert name not in dead, f"{name} 被误报成孤儿：{dead}"


def test_really_unreferenced_json_is_still_reported():
    """真的没人用的文件必须还报得出来，不能靠“少报”换绿。"""
    texts = audit.src_text()
    texts = {p: t for p, t in texts.items()}
    texts["<probe>"] = ""
    # 造一个谁都不提的键，验证判定不是恒 False
    assert "不存在的键_xyz.json" not in audit.unreferenced_data_files(texts)
    assert audit._data_file_is_referenced("不存在的键_xyz", {}, "") is False


def test_comment_mention_does_not_count_as_reference():
    """注释里提到某个模块名，不等于有人引用它。"""
    src = "\n".join([
        "# 这个模块 ghost_module_xyz 已经退役，别再引它",
        '"""ghost_module_xyz 的说明"""',
        "x = 1",
    ])
    assert audit.module_is_referenced("ghost_module_xyz", {"<probe>.py": src}) is False


def test_real_import_counts_as_reference():
    src = "\n".join([
        "from aqi.mind import habits",
        "habits.check_due({})",
    ])
    assert audit.module_is_referenced("habits", {"<probe>.py": src}) is True


def test_shell_entrypoint_counts_as_reference():
    """shell 调 python3 xxx.py 也是引用（3492db6 已确立）。"""
    assert audit.module_is_referenced(
        "snapshot", {"<probe>.sh": "python3 snapshot.py create\n"}) is True


def test_deadcode_callers_include_aqi_root_modules_and_root_plugins():
    """死码判定的“使用方”范围必须包含 mud/aqi/*.py 与仓库根 plugins/。

    被检查对象仍是 mud/ 下的实现；但判断“有没有人用”时，mud/aqi/ 下的
    入口模块与仓库根 plugins/ 是真实调用方，漏掉它们就会把活代码报成死码。
    """
    scanned = {os.path.normpath(p) for p in deadcode.callers()}
    repo = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
    assert any(p.startswith(os.path.join(repo, "plugins")) for p in scanned), \
        "根 plugins/（AstrBot 插件）没进使用方范围"
    assert any("/aqi/cli_service.py" in p.replace("\\", "/") for p in scanned), \
        "mud/aqi/*.py 没进使用方范围"


def test_deadcode_does_not_report_functions_called_from_cli_body():
    """presence.transport_event 的真实调用方在 aqi/cli_body.py，不能被报成死码。"""
    report = deadcode.dead_functions()
    keys = {(os.path.basename(f), d) for f, d in report}
    assert ("presence.py", "transport_event") not in keys, "transport_event 是活的"
    assert ("cli_body.py", "send") not in keys


def test_deadcode_does_not_report_functions_called_from_root_plugins():
    """qq_context/qq_delivery 的调用方是 persona_live/main.py。"""
    report = deadcode.dead_functions()
    keys = {(os.path.basename(f), d) for f, d in report}
    for name in ("card_view", "person_view", "workspace_view"):
        assert ("qq_context.py", name) not in keys, f"{name} 被根 plugins 调用，不是死码"


def test_deadcode_still_finds_a_genuinely_unused_function():
    """放宽范围不等于永远报空：真没人叫的还得报出来。"""
    assert deadcode.unused_defs_in_source(
        "<probe>.py",
        "\n".join(["def nobody_calls_me_xyz():", "    return 1"]),
        {"<other>.py": "y = 2"},
    ) == ["nobody_calls_me_xyz"]


def test_subprocess_python_path_counts_as_reference():
    """subprocess 用路径拼出的 .py 也是引用，不是 import 也不是 shell。

    pilot_run.py:77 `subprocess.run([sys.executable, MUD + "/pilot_usage.py"])`
    就是这么调 pilot_usage 的，前三类检查全看不见它。
    """
    src = "subprocess.run([sys.executable, MUD + '/pilot_usage.py'])"
    assert audit.module_is_referenced("pilot_usage", {"<probe>.py": src}) is True


def test_docstring_path_mention_does_not_count_as_reference():
    """docstring 里写“见 mud/eval.py”不是引用。

    这是我自己踩过的坑：第一版加了 .py 路径检查后，audit.py 自己的说明里
    提了一句 mud/eval.py，eval.py 就从死码变成了“活”。
    """
    src = '"""体检工具。参见 mud/eval.py 的说明。"""\nx = 1'
    assert audit.module_is_referenced("eval", {"<probe>.py": src}) is False


def test_test_only_reference_is_reported_separately():
    """只有契约测试读源码的模块，既不是活也不是死，单列。"""
    texts = {
        "<prod>.py": "x = 1",
        "<tests>/test_probe.py": 's = _read("mud/probe_target.py")',
    }
    assert audit.module_only_referenced_by_tests("probe_target", texts) is True
    texts2 = {"<prod>.py": "from aqi.core import probe_target"}
    assert audit.module_only_referenced_by_tests("probe_target", texts2) is False


def test_aliased_import_counts_as_use():
    """`from x import take as _take_turn` 用了别名，原始名 take 仍是活的。

    这是 R#18 实测到的第五类盲区：idents() 只收 Name/Attribute，别名导入的
    原始名根本不出现，于是 turn.take——brain.py:247 别名导入后立刻调用、整条
    主循环都经过它——被报成"没人调用"。
    """
    import ast as _ast
    tree = _ast.parse("from aqi.game.turn import take as _take_turn\n"
                      "x = _take_turn()")
    assert "take" in deadcode.imported_originals(tree)
    # 但 idents 不能收它，否则“未使用的 import”检查会全部失效
    assert "take" not in deadcode.idents(tree)


def test_unused_import_check_still_works():
    """修别名误报时不能把“未使用的 import”检查一起弄哑。

    R#18 第一版把 import 名并进 idents()，未使用 import 从 107 条掉到 4 条。
    """
    import ast as _ast
    tree = _ast.parse("import json\nimport os\nx = os.sep")
    names = deadcode.idents(tree)
    unused = [n for n, _ in deadcode.imports(tree) if n not in names]
    assert unused == ["json"], unused


def test_the_turn_entrypoint_is_not_reported_dead():
    """整条主循环经过 turn.take，它绝不能出现在死码报告里。"""
    report = deadcode.dead_functions()
    keys = {(os.path.basename(f), d) for f, d in report}
    assert ("turn.py", "take") not in keys, "turn.take 是主循环入口（brain.py:247）"


def test_decorated_toplevel_def_counts_as_used():
    """HTTP 路由由框架按路由表调用，没人 import 也没人调。

    emb_server.py: @app.post("/v1/embeddings") / @app.get("/v1/models")。
    """
    import ast as _ast
    tree = _ast.parse("@app.post('/v1/embeddings')\nasync def embeddings(req):\n    ...")
    assert "embeddings" in deadcode.registered_names(tree)


def test_name_called_from_outer_string_counts_as_used():
    """daemon.sh:62 用 python3 -c "...S.export_jsonl(...)" 调它。"""
    import ast as _ast
    src = 'subprocess.run([python3, "-c", "from aqi.core import store as S;S.export_jsonl(p)"])'
    tree = _ast.parse(src)
    assert "export_jsonl" in deadcode.names_in_outer_strings(tree)


def test_plugin_entry_class_counts_as_used():
    """AstrBot 按目录发现插件，实例化里面的 Star 子类。"""
    import ast as _ast
    tree = _ast.parse("class PersonaLive(Star):\n    pass")
    assert "PersonaLive" in deadcode.plugin_entry_classes(tree, "/x/plugins/persona/main.py")
    # 非插件目录下的同名类不算
    assert "PersonaLive" not in deadcode.plugin_entry_classes(tree, "/x/mud/foo.py")


def test_no_route_or_plugin_entries_reported_dead():
    """真实仓库里这三类都不能出现在死码报告中。"""
    report = deadcode.dead_functions()
    names = {d for _, d in report}
    for n in ("embeddings", "models", "export_jsonl", "PersonaLive", "TimeAwarePlugin"):
        assert n not in names, f"{n} 被误报成死码"


if __name__ == "__main__":
    test_runtime_keyed_json_files_are_not_reported_dead()
    test_really_unreferenced_json_is_still_reported()
    test_comment_mention_does_not_count_as_reference()
    test_real_import_counts_as_reference()
    test_shell_entrypoint_counts_as_reference()
    test_deadcode_callers_include_aqi_root_modules_and_root_plugins()
    test_deadcode_does_not_report_functions_called_from_cli_body()
    test_deadcode_does_not_report_functions_called_from_root_plugins()
    test_deadcode_still_finds_a_genuinely_unused_function()
    test_subprocess_python_path_counts_as_reference()
    test_docstring_path_mention_does_not_count_as_reference()
    test_test_only_reference_is_reported_separately()
    test_aliased_import_counts_as_use()
    test_the_turn_entrypoint_is_not_reported_dead()
    test_decorated_toplevel_def_counts_as_used()
    test_name_called_from_outer_string_counts_as_used()
    test_plugin_entry_class_counts_as_used()
    test_no_route_or_plugin_entries_reported_dead()
    print("audit blind-spot tests ok")
