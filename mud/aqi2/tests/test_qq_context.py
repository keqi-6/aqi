"""P5c：QQ 只读 ContextPack（状态锚点/群前情）。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-qc-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-qcd-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.social import qq_context


def test_anchor_fresh_uses_where():
    s = qq_context.game_anchor("", fresh=True, seen="酒铺", age_s=1)
    assert "【状态锚点】" in s and "酒铺" in s, s


def test_anchor_stale_is_explicit():
    s = qq_context.game_anchor("", fresh=False, seen="缓坡", age_s=300)
    assert "未知（最后看到：缓坡" in s, s


def test_group_note_empty_without_summary():
    assert qq_context.group_note("") == ""


def test_persona_uses_context_pack():
    p = os.path.join(os.path.dirname(__file__), "..", "..", "..", "plugins",
                     "astrbot_plugin_persona_live", "main.py")
    src = open(p, encoding="utf-8").read()
    assert "qq_context" in src and "game_anchor" in src, "persona_live 未接 ContextPack"


def test_person_view_summary_and_facts():
    from aqi.core import runtime
    from aqi.social import chat_summary, people
    runtime.save("chat_summary", {"qq:group:g1": {"summary": "阿明最近在找水源"}})
    people.add_fact("u1", "阿明在找水源", key="qq:group:g1", visibility="public")
    v = qq_context.person_view("u1", key="qq:group:g1", name="阿明", text="")
    assert "水源" in v["summary"], v
    assert any("水源" in x for x in v["facts"]), v
    assert "familiarity" in v


if __name__ == "__main__":
    test_anchor_fresh_uses_where()
    test_anchor_stale_is_explicit()
    test_group_note_empty_without_summary()
    test_person_view_summary_and_facts()
    test_persona_uses_context_pack()
    print("qq context tests ok")
