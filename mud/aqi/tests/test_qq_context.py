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


def test_workspace_view_offers_and_reads():
    b = qq_context.workspace_view("柯祁在吗", addressed=True)
    assert b, b


def test_other_view_empty_is_safe():
    v = qq_context.other_view("不存在的人")
    assert v["brief"] == ""


def test_practice_view_answers_addressed_question():
    v = qq_context.practice_view("在吗？", addressed=True, group_id="g1")
    assert v["move"] == "回答", v
    assert v["why"], v


def test_persona_uses_workspace_practice_context():
    p = os.path.join(os.path.dirname(__file__), "..", "..", "..", "plugins",
                     "astrbot_plugin_persona_live", "main.py")
    src = open(p, encoding="utf-8").read()
    assert "workspace_view" in src and "practice_view" in src, "persona 未接上下文"


def test_recent_game_empty_safe():
    assert isinstance(qq_context.recent_game_view(3), list)


def test_card_and_style_and_memory_views():
    c = qq_context.card_view()
    assert "register" in c and "summary" in c and "examples" in c
    assert isinstance(qq_context.style_view(2), str)
    assert isinstance(qq_context.memory_latest("mud", 1), list)


def test_persona_uses_remaining_views():
    p = os.path.join(os.path.dirname(__file__), "..", "..", "..", "plugins",
                     "astrbot_plugin_persona_live", "main.py")
    src = open(p, encoding="utf-8").read()
    for k in ("recent_game_view", "card_view", "style_view", "memory_latest"):
        assert k in src, k


if __name__ == "__main__":
    test_anchor_fresh_uses_where()
    test_anchor_stale_is_explicit()
    test_group_note_empty_without_summary()
    test_persona_uses_context_pack()
    test_person_view_summary_and_facts()
    test_workspace_view_offers_and_reads()
    test_other_view_empty_is_safe()
    test_practice_view_answers_addressed_question()
    test_persona_uses_workspace_practice_context()
    test_recent_game_empty_safe()
    test_card_and_style_and_memory_views()
    test_persona_uses_remaining_views()
    print("qq context tests ok")
