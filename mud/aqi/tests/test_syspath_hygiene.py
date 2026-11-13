"""AQI-LIFE-20261102 修：模块不得把固定的生产检出路径写进 sys.path。

历史问题：约 50 个模块把生产检出 `/opt/qqbot/mud` 写死进 sys.path，在同一台
机器上跑第二份检出（或跑测试）时会静默导入生产目录里的旧代码，测试与真实
运行都会“看起来正常”。

2026-11-12 补：上面这条规则当年只查了字面量形态
`sys.path.insert(0, "/opt/qqbot/mud")`，于是
`os.environ.get("AQI_MUD", "/opt/qqbot/mud")` 这种“默认值仍是字面量”的写法
被判为合格而留了下来——47 个文件都这么写，结果是 `AQI_ROOT` 从来不起作用：
不设 AQI_MUD 时永远插生产路径，第二份检出的模块全被遮蔽。现在把两种形态
一起查：默认值必须是派生值（`os.path.join(os.environ.get("AQI_ROOT", ...), "mud")`），
不能是同一条常量路径。
"""
import re
from pathlib import Path

MUD = Path(__file__).resolve().parents[2]
REPO = MUD.parent
HARDCODED = re.compile(r'sys\.path\.insert\(\s*0\s*,\s*["\']/opt/qqbot/mud["\']\s*\)')
# `os.environ.get("AQI_MUD", "/opt/qqbot/mud")`：默认值仍是字面量，AQI_ROOT 被绕过
LITERAL_DEFAULT = re.compile(
    r'os\.environ\.get\(\s*["\']AQI_MUD["\']\s*,\s*["\']/opt/qqbot/mud["\']\s*\)')


def hardcoded_inserts():
    found = []
    skip_dirs = {"__pycache__", "emb", "NapCat", ".git", "avatars", "data"}
    me = Path(__file__).resolve()
    for path in sorted(REPO.rglob("*.py")):
        if skip_dirs & set(path.parts) or path == me:
            continue  # 第三方/运行态不算；本文件里写的是规则和反例
        for no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if HARDCODED.search(line) or LITERAL_DEFAULT.search(line):
                found.append(f"{path.relative_to(REPO)}:{no}")
    return found


def test_no_hardcoded_mud_path_in_sys_path():
    found = hardcoded_inserts()
    assert found == [], "写死的生产路径会遮蔽 AQI_MUD: " + ", ".join(found)


if __name__ == "__main__":
    test_no_hardcoded_mud_path_in_sys_path()
    print("syspath hygiene ok")
