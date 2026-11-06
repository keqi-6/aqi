"""AQI-LIFE-20261102 修：模块不得把固定的生产检出路径写进 sys.path。

历史问题：约 50 个模块把生产检出 `/opt/qqbot/mud` 写死进 sys.path，在同一台
机器上跑第二份检出（或跑测试）时会静默导入生产目录里的旧代码，测试与真实
运行都会“看起来正常”。允许的写法是显式环境变量，如
`os.environ.get("AQI_MUD", ...)`，或在入口处统一插入一次。
"""
import re
from pathlib import Path

MUD = Path(__file__).resolve().parents[2]
REPO = MUD.parent
HARDCODED = re.compile(r'sys\.path\.insert\(\s*0\s*,\s*["\']/opt/qqbot/mud["\']\s*\)')


def hardcoded_inserts():
    found = []
    for path in sorted(MUD.rglob("*.py")):
        if "__pycache__" in path.parts:
            continue
        for no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if HARDCODED.search(line):
                found.append(f"{path.relative_to(REPO)}:{no}")
    return found


def test_no_hardcoded_mud_path_in_sys_path():
    found = hardcoded_inserts()
    assert found == [], "写死的生产路径会遮蔽 AQI_MUD: " + ", ".join(found)


if __name__ == "__main__":
    test_no_hardcoded_mud_path_in_sys_path()
    print("syspath hygiene ok")
