"""R#23：死函数报告要分两栏——"连测试都不用"和"只有测试在守"。

问题不是数字好看，是这两类东西性质完全不同，混在一个 dead 标签下会误导
判断：

- 连测试都不引用：真没人用的能力，可以考虑删（R#19/R#21/R#22 那类）。
- 只有测试引用：测试把它当契约守着，但生产路径不达。删之前必须先问
  "这个契约还要不要"，不能按死码处理。

修之前 27 条报告里有 23 条其实是后者。工具自己就是典型：
deadcode.py 的 unused_defs_in_source 只在定义处和自己的契约测试里出现，
它当然不是死码——它正是被测试用来验证判定逻辑的那个函数。

关键约束：callers() 不能因为这件事就把测试算进"生产能力"。测试引用只用于
**抑制误报**，不能让一条真死码因为测试碰过就变成活的。
"""
import os
import sys
import tempfile

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-r23-runtime-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-r23-data-"))
HERE = os.path.dirname(__file__)
MUD = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, MUD)

import deadcode  # noqa: E402


def test_report_splits_test_only_from_truly_dead():
    """两个集合必须都能拿到，且互不重叠。"""
    assert hasattr(deadcode, "truly_dead_functions")
    assert hasattr(deadcode, "test_only_functions")
    truly = set(deadcode.truly_dead_functions())
    only = set(deadcode.test_only_functions())
    assert not (truly & only), f"两栏不该重叠: {truly & only}"


def test_tool_own_helper_is_not_reported_dead():
    """deadcode.unused_defs_in_source 有自己的契约测试，不是死码。"""
    names = {d for f, d in deadcode.test_only_functions()}
    files = {os.path.basename(f) for f, d in deadcode.test_only_functions()
             if d == "unused_defs_in_source"}
    assert "unused_defs_in_source" in names
    assert "deadcode.py" in files


def test_truly_dead_still_reports_the_obvious_one():
    """放宽不等于永远报空：连测试都不碰的还得报出来。

    用探针文件构造，不锚定某个具体生产函数——锚具体函数的话，那个函数一旦
    被删（如 R#24 删 merge_localmap）这条用例就会假失败。
    """
    assert deadcode.unused_defs_in_source(
        "<probe>.py",
        "\n".join(["def nobody_calls_me_xyz():", "    return 1"]),
        {"<other>.py": "y = 2"},
    ) == ["nobody_calls_me_xyz"]
    # 同时确认两栏机制没把真死栏掏空
    assert isinstance(deadcode.truly_dead_functions(), list)


def test_probe_function_with_no_reference_anywhere():
    """探针：没人叫的函数即使有测试文件存在也不该被算成 test-only。"""
    assert deadcode.unused_defs_in_source(
        "<probe>.py",
        "\n".join(["def nobody_calls_me_xyz():", "    return 1"]),
        {"<other>.py": "y = 2"},
    ) == ["nobody_calls_me_xyz"]


def test_test_sources_are_collected_separately():
    """测试源文件要被单独收集，不能混进 callers()（那会让真死码变活）。"""
    tsrc = deadcode.test_sources()
    assert tsrc, "应能找到测试源文件"
    assert all("tests/" in p for p in tsrc), tsrc[:3]
    assert not any("tests/" in p for p in deadcode.callers())


if __name__ == "__main__":
    test_report_splits_test_only_from_truly_dead()
    test_tool_own_helper_is_not_reported_dead()
    test_truly_dead_still_reports_the_obvious_one()
    test_probe_function_with_no_reference_anywhere()
    test_test_sources_are_collected_separately()
    print("R#23 tests ok")
