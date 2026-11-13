"""记忆行里的「谁」必须用昵称，不能把 QQ 号写进永久记忆。

来源：用户 10-26 23:38「只用昵称，不拿真名与私人关系」；03 §4 同条。
现场（M2 修好写入器后暴露）：11:30–11:33 的 6 条新记忆里，3 条写成
「1234567890问我身体还能不能动…」，而 people.json 里这个名字是「柯祁.」。
根因：bus 的 who 存的是 sender_id（给 people 查表用），capture_intent 直接把它
当成了对话行的人名喂给 judge。
"""
import os
import sys
import tempfile

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-name-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.social import people

P = os.path.join(os.path.dirname(__file__), "..", "..", "..", "plugins",
                 "astrbot_plugin_persona_live", "main.py")


def test_nickname_is_used():
    people.touch("1234567890", "柯祁.", warmth=0.0)
    assert people.display("1234567890") == "柯祁."


def test_unknown_falls_back_to_id():
    assert people.display("999000111") == "999000111"
    assert people.display("") == ""


def test_plugin_builds_lines_with_display_name():
    src = open(P, encoding="utf-8").read()
    assert "display(" in src, "capture_intent 的对话行必须走 people.display"
    assert 'else (_r.get("who") or "对方")' not in src, "不要直接把 who(id) 当人名"


if __name__ == "__main__":
    test_nickname_is_used()
    test_unknown_falls_back_to_id()
    test_plugin_builds_lines_with_display_name()
    print("people display-name tests ok")
