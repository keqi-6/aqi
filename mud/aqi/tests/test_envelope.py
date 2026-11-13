"""TAG2：出站消息必须有 target/visibility，路由层才能不混发。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core.envelope import Envelope, parse, validate


def test_parse_json_envelope():
    e = parse('{"target":"qq:group","kind":"reply","text":"在","responds_to":["e1"],"confidence":0.8}')
    assert isinstance(e, Envelope)
    assert e.target == "qq:group" and e.kind == "reply" and e.text == "在"
    assert e.responds_to == ["e1"] and e.confidence == 0.8


def test_plain_text_falls_back_to_current_channel():
    e = parse("随便说一句", default_target="qq:private", default_visibility="private")
    assert e.target == "qq:private" and e.visibility == "private"
    assert e.text == "随便说一句" and e.confidence <= 0.5


def test_validate_rejects_bad_target_and_private_to_group():
    assert validate(parse('{"target":"wechat","kind":"reply","text":"x"}'))
    assert validate(parse('{"target":"qq:group","kind":"reply","text":"x","visibility":"private"}'))
    bad = parse('{"target":"qq:group","kind":"reply","text":"x","responds_to":["p1"]}')
    errs = validate(bad, private_refs={"p1"})
    assert any("private" in e for e in errs), errs


def test_validate_accepts_group_reply():
    assert validate(parse('{"target":"qq:group","kind":"reply","text":"x","visibility":"public"}')) == []


if __name__ == "__main__":
    test_parse_json_envelope()
    test_plain_text_falls_back_to_current_channel()
    test_validate_rejects_bad_target_and_private_to_group()
    test_validate_accepts_group_reply()
    print("envelope tests ok")
