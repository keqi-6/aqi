"""观测完备性：命令目录、缺失 parser、parse_status。

不碰 production world；只读 fixture。
"""
import json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from aqi2 import catalog
from aqi2.capabilities import Capabilities
from aqi2.observe import parse
from aqi2 import persist
from aqi.core import runtime

FIX = os.path.join(os.path.dirname(__file__), "fixtures", "cli_capture.jsonl")


def raw(cmd):
    for line in open(FIX, encoding="utf-8"):
        r = json.loads(line)
        if r["cmd"] == cmd:
            return r["raw"]
    return ""


def test_catalog():
    secs = catalog.sections()
    total = sum(len(v) for v in secs.values())
    assert total >= 130, total                 # 当前真机 139
    assert "look" in catalog.all_commands()
    assert catalog.is_readonly("look") and catalog.is_readonly("localmaps")
    assert not catalog.is_readonly("kill") and catalog.is_dangerous("kill")


def test_capabilities_use_catalog():
    secs = catalog.sections()
    c = Capabilities.from_catalog(secs)
    for x in ("look", "score", "hp", "skills", "localmaps", "help"):
        assert c.has(x), x
    assert c.has("kill") and not c.is_readonly("kill")


def test_missing_parsers():
    sk = parse("skills", raw("skills"))
    assert sk.get("none") is True and sk.get("skills") == []

    lm = parse("localmaps", raw("localmaps"))
    assert lm.get("rooms") and lm.get("edges")
    assert len(lm.get("rooms") or {}) >= 20

    hp = parse("help", "faq：常见问题\ncmds：命令说明\n")
    assert "faq" in (hp.get("topics") or [])
    top = parse("help", raw("help"))
    assert top.get("topic") == "top" and "list" in (top.get("topics") or [])

    d = parse("date", raw("date"))
    assert d.get("text") and "约谁" in d.get("text")   # date 是玩笑文本，不是日期

    npc = parse("look A shu", "阿姝(A shu)\n柳秀山庄丫鬟。")
    assert npc.get("target") == "A shu" and npc.get("text")

    sc = parse("score", raw("score"))
    assert sc.get("deposit") and sc.get("膂力") == "20"

    ask = parse("ask A shu about 水", "阿姝说道：井在東边。")
    assert ask.get("npc") == "A shu" and ask.get("topic") == "水"

    shop = parse("list", "│烧刀子(Shaodaozi)    │九十文铜板 │")
    assert shop.get("shop")


def test_localmap_merge_is_injectable():
    from aqi.world.map import merge_localmap
    mem = {}
    def load():
        return {"rooms": {}, "edges": {}, "blocked": {}, "edge_meta": {}}
    def save(m):
        mem.update(m)
    r = merge_localmap(raw("localmaps"), load_fn=load, save_fn=save)
    assert r["rooms"] >= 20 and r["edges"] >= 20
    assert len(mem.get("rooms") or {}) >= 20


def test_parse_status_and_raw():
    old_load, old_save = runtime.load, runtime.save
    mem = {"world": {"last_state": {"location": "A"}}}
    runtime.load = lambda k, d=None: mem.get(k, d)
    runtime.save = lambda k, v: mem.__setitem__(k, v)
    try:
        persist.record(parse("north", "你往北走。\n> "))
        st = mem["world"]["last_state"]
        assert st["parse_status"] == "raw" and st["last_raw"] and st["location"] == "A"

        persist.record(parse("skills", raw("skills")))
        st = mem["world"]["last_state"]
        assert st["parse_status"] == "parsed" and st["skills_none"] is True

        persist.record(parse("localmaps", raw("localmaps")))
        st = mem["world"]["last_state"]
        assert st["localmaps"]["rooms"] >= 20

        persist.record(parse("help", "faq：常见问题\ncmds：命令说明\n"))
        st = mem["world"]["last_state"]
        assert "faq" in st["help"]["topics"]
    finally:
        runtime.load, runtime.save = old_load, old_save


if __name__ == "__main__":
    test_catalog(); test_capabilities_use_catalog(); test_missing_parsers()
    test_localmap_merge_is_injectable(); test_parse_status_and_raw()
    print("aqi2 observe-full tests ok")
