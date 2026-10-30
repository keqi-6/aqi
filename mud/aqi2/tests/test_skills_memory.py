"""M16/P1-7：skills 只收命令，不收中文整句计划。

来源：上轮报告 9645/9466 等 31 条整句；skills.py 契约是“命令 → 效果与成败”。
"""
import importlib.util
import os
import sys
import tempfile

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-sk-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-sk-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from aqi.core import store as S
S.DB = os.path.join(tempfile.mkdtemp(prefix="aqi-sk-db-"), "store.db")
S._conn().close()
from aqi.memory import skills

_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "plugins", "skills_memory", "main.py")
_spec = importlib.util.spec_from_file_location("skills_memory", _PATH)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)


def _texts():
    return [r["cmd"] for r in skills._all()]


def test_rejects_chinese_prose():
    prose = "渴得嗓子发干、肚子也空，可这酒铺不是水源，得先找水。"
    _mod.on_action({"skills": skills}, {"cmd": prose}, "", {}, ok=True)
    assert prose not in _texts(), _texts()


def test_accepts_command():
    _mod.on_action({"skills": skills}, {"cmd": "look river"}, "", {}, ok=True)
    assert "look river" in _texts(), _texts()


def test_rejects_short_chinese_plan():
    _mod.on_action({"skills": skills}, {"cmd": "看看四周"}, "", {}, ok=True)
    assert "看看四周" not in _texts(), _texts()


def test_rejects_plan_prefixed_command():
    _mod.on_action({"skills": skills}, {"cmd": "按计划（任务动作）：south"}, "", {}, ok=True)
    assert "按计划（任务动作）：south" not in _texts(), _texts()


if __name__ == "__main__":
    test_rejects_chinese_prose()
    test_accepts_command()
    test_rejects_short_chinese_plan()
    test_rejects_plan_prefixed_command()
    print("skills memory tests ok")
