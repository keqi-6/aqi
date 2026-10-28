"""ask 协议：发现话题、提取回答、分类、节流、存经验。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi2 import ask


def test_parse_command():
    assert ask.parse_command("ask Nv shitong about all") == {
        "npc": "Nv shitong", "topic": "all", "all": True}
    assert ask.parse_command("ask You kunyi about 闯荡江湖") == {
        "npc": "You kunyi", "topic": "闯荡江湖", "all": False}
    assert ask.parse_command("ask A shu about") is None


def test_parse_all_topics():
    raw = ("【谣言】某人: x\n女侍童对你说道：你可以向我打听以下的内容：\n"
           "ferry 、name、here、rumors、wagon\n> ")
    assert ask.parse_all(raw) == ["ferry", "name", "here", "rumors", "wagon"]


def test_classify_absent_and_too_fast():
    a = ask.classify("ask A shu about 水", "这里没有这个人。\n> ")
    assert a["status"] == "absent"
    b = ask.classify("ask A shu about 水", "你说话太快，对方听不懂，慢点说吧。\n> ")
    assert b["status"] == "too_fast"


def test_classify_no_info_and_valid():
    no = ("你向女侍童打听有关『水』的消息。\n"
          "女侍童说道：嗯....这我可不清楚，你最好问问别人吧。\n> ")
    assert ask.classify("ask Nv shitong about 水", no, topics=["ferry"])["status"] == "no_info"

    neg = ("你向女侍童问道：小姑娘当面……\n"
           "女侍童说道：「这里没有渡口。」\n> ")
    assert ask.classify("ask Nv shitong about ferry", neg, topics=["ferry"])["status"] == "valid_negative"

    info = ("你向女侍童问道：……\n"
            "女侍童说道：「最近听闻，各地的树都可以用clamber/leap <树id> 爬上去。」\n> ")
    assert ask.classify("ask Nv shitong about rumors", info, topics=["rumors"])["status"] == "valid_info"

    trivial = ("你向女侍童问道：敢问尊姓大名？\n"
               "女侍童抱拳道：「不敢，小女子就是女侍童。」\n> ")
    assert ask.classify("ask Nv shitong about name", trivial, topics=["name"])["status"] == "valid_trivial"


def test_classify_all_list():
    raw = ("女侍童对你说道：你可以向我打听以下的内容：\n"
           "ferry 、name、here、rumors、wagon\n> ")
    r = ask.classify("ask Nv shitong about all", raw)
    assert r["status"] == "all_list" and r["topics"] == ["ferry", "name", "here", "rumors", "wagon"]


def test_target_only_from_state():
    st = {"npcs": ["A shu", "You kunyi"]}
    assert ask.target_in_state(st, "a shu")
    assert not ask.target_in_state(st, "xinyipopo")


def test_run_allows_unlisted_probe_and_records():
    sent = []
    def send(cmd, timeout=20):
        sent.append(cmd)
        return {"raw": "女侍童说道：嗯....这我可不清楚，你最好问问别人吧。\n>"}
    world = {}
    st = {"npcs": ["Nv shitong"]}
    r = ask.run("ask Nv shitong about 水", st, world, send,
                sleep=lambda s: None, now=1000)
    assert sent == ["ask Nv shitong about 水"]      # 不在列表也执行，让 LLM 从结果学
    assert r["status"] == "no_info"
    assert r["listed"] is False
    assert world["npc_ask_attempts"]["Nv shitong"]["水"]["status"] == "no_info"


def test_run_allows_absent_target_and_records():
    sent = []
    def send(cmd, timeout=20):
        sent.append(cmd)
        return {"raw": "这里没有这个人。\n>"}
    world = {}
    r = ask.run("ask xinyipopo about 水", {"npcs": []}, world, send,
                sleep=lambda s: None, now=1000)
    assert sent == ["ask xinyipopo about 水"]
    assert r["status"] == "absent"


def test_run_explicit_ask_all_stores_topics():
    sent = []
    def send(cmd, timeout=20):
        sent.append(cmd)
        return {"raw": "女侍童对你说道：你可以向我打听以下的内容：\nferry 、name\n>"}
    world = {}
    r = ask.run("ask Nv shitong about all", {"npcs": ["Nv shitong"]}, world, send,
                sleep=lambda s: None, now=1000)
    assert r["status"] == "all_list"
    assert world["npc_topics"]["Nv shitong"]["topics"] == ["ferry", "name"]


def test_should_wait():
    assert ask.should_wait(0, now=1) == 0      # 从没问过，不用等
    assert ask.should_wait(1, now=1) == 5
    assert ask.should_wait(999, now=1000) == 4
    assert ask.should_wait(996, now=1000) == 1
    assert ask.should_wait(990, now=1000) == 0


if __name__ == "__main__":
    test_parse_command(); test_parse_all_topics(); test_classify_absent_and_too_fast()
    test_classify_no_info_and_valid(); test_classify_all_list(); test_target_only_from_state()
    test_run_allows_unlisted_probe_and_records(); test_run_allows_absent_target_and_records()
    test_run_explicit_ask_all_stores_topics(); test_should_wait()
    print("ask protocol tests ok")
