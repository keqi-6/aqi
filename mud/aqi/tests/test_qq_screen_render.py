"""一屏消息要像她真在看手机：带时间、带来源，不带系统游标词。

历史：P1a（a6f73e6）的时间线设计里有 unread/cursor，`mark_read()` 与 `unread`
都实现了，但 P3a 接线只做了 snapshot→渲染，从没调用 `mark_read`。
第一次修的时候我把游标直接渲染成「← 新」，这是把系统机制漏进她的感知层：
"新"是相对游标的说法，人看群聊看到的是时间，她没有游标。用户指出后改成时间戳。

第二个问题：`screen_block` 的标题参数默认值写死 `"群聊"`，私聊也渲染成「群聊」，
不同会话渲染出来的块长得一模一样，多来源混进上下文会串。改成从 qq_scopes
取 title（群名 / 私聊对象名），取不到退回会话 id。
"""
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
MUD = os.path.normpath(os.path.join(HERE, "..", ".."))
if MUD not in sys.path:
    sys.path.insert(0, MUD)


def _setup():
    os.environ["AQI_SURFACE_SHADOW"] = "1"
    os.environ["AQI_SURFACE_LOG"] = tempfile.mktemp(prefix="surface-")
    from aqi.social import qq_surface_shadow as sh
    sh.reset()
    return sh


def _rec(key, who, text, ago=10.0, vis="public", from_me=False):
    now = time.time()
    return {"conversation_key": key, "visibility": vis,
            "kind": "out" if from_me else "in", "who": who, "text": text,
            "ts": now - ago, "id": f"{key}:{who}:{text}", "source": "qq",
            "from_me": from_me}


def test_messages_carry_time():
    sh = _setup()
    from aqi.social import qq_prompt
    sh.observe_record(_rec("qq:group:t1", "甲", "很久以前", ago=600))
    sh.observe_record(_rec("qq:group:t1", "甲", "刚说的", ago=3))
    block = qq_prompt.screen_block(sh.snapshot("qq:group:t1"), "现在")
    assert "[10分钟前] 甲: 很久以前" in block
    assert "[刚刚] 甲: 刚说的" in block


def test_no_system_cursor_wording():
    """她的感知层里不该出现"新/未读"这种只有系统才知道的词。"""
    sh = _setup()
    from aqi.social import qq_prompt
    sh.observe_record(_rec("qq:group:t2", "甲", "一句话"))
    block = qq_prompt.screen_block(sh.snapshot("qq:group:t2"), "现在")
    for word in ("← 新", "未读", "还没看过"):
        assert word not in block, f"不该把系统游标词「{word}」写进她看到的一屏"


def test_block_names_its_source():
    """群聊/私聊要能区分，且写清是哪一个。"""
    sh = _setup()
    from aqi.social import qq_prompt, qq_scopes
    qq_scopes.ensure("qq:group:g1", kind="group", title="未明谷闲聊群")
    qq_scopes.ensure("qq:private:p1", kind="private", title="小明")
    sh.observe_record(_rec("qq:group:g1", "甲", "群里的话"))
    sh.observe_record(_rec("qq:private:p1", "小明", "私聊的话", vis="private"))
    g = qq_prompt.screen_block(sh.snapshot("qq:group:g1"), "x")
    p = qq_prompt.screen_block(sh.snapshot("qq:private:p1"), "x")
    assert g.splitlines()[0] == "【群聊：未明谷闲聊群】", g.splitlines()[0]
    assert p.splitlines()[0] == "【私聊：小明】", p.splitlines()[0]


def test_unknown_scope_falls_back_to_id_and_stays_distinct():
    """没注册名字的群也必须能区分开，不能都写成「群聊」。"""
    sh = _setup()
    from aqi.social import qq_prompt
    sh.observe_record(_rec("qq:group:888", "甲", "我的话"))
    sh.observe_record(_rec("qq:group:999", "乙", "我的话"))
    a = qq_prompt.screen_block(sh.snapshot("qq:group:888"), "x").splitlines()[0]
    b = qq_prompt.screen_block(sh.snapshot("qq:group:999"), "x").splitlines()[0]
    assert a != b, "不同群的标题不能一样"
    assert "888" in a and "999" in b


def test_screen_block_does_not_advance_read():
    """纯函数：渲染不能有副作用，否则本轮失败就再也看不到这一屏。"""
    sh = _setup()
    from aqi.social import qq_prompt
    sh.observe_record(_rec("qq:group:t3", "甲", "x"))
    before = sh.snapshot("qq:group:t3")["unread"]
    qq_prompt.screen_block(sh.snapshot("qq:group:t3"), "y")
    assert sh.snapshot("qq:group:t3")["unread"] == before


def test_outgoing_not_counted_as_unread():
    sh = _setup()
    sh.observe_record(_rec("qq:group:t4", "甲", "对方说的"))
    sh.observe_record(_rec("qq:group:t4", "", "我说的", from_me=True))
    assert sh.snapshot("qq:group:t4")["unread"] == 1


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
    print("一屏渲染（时间+来源）ok")
