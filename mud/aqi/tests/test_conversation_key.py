"""P4-C1：频道类型之外要有具体会话 key；不替换 Envelope.target。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
import bus


def test_group_key_has_group_id_and_author():
    g = bus.qq_tags("1129808911", private=False, addressed=True, peer_id="1234567890")
    assert g["conversation_key"] == "qq:group:1129808911"
    assert g["surface"] == "qq:group"
    assert g["channel_type"] == "qq:group"
    assert g["author_identity"] == "qq:1234567890"
    assert g["group_id"] == "1129808911"


def test_private_key_has_peer_id():
    p = bus.qq_tags("", private=True, addressed=False, peer_id="1234567890")
    assert p["conversation_key"] == "qq:private:1234567890"
    assert p["surface"] == "qq:private"
    assert p["channel_type"] == "qq:private"
    assert p["author_identity"] == "qq:1234567890"
    assert p["visibility"] == "private"


def test_missing_peer_is_unknown_not_a_concrete_peer():
    p = bus.qq_tags("", private=True, addressed=False)
    assert p["conversation_key"] == "qq:private:unknown"
    assert p["peer_id"] == ""


def test_out_tags_keep_target_and_add_key():
    g = bus.qq_out_tags("1129808911", private=False, peer_id="1234567890")
    assert g["target"] == "qq:group"
    assert g["conversation_key"] == "qq:group:1129808911"
    p = bus.qq_out_tags("", private=True, peer_id="1234567890")
    assert p["target"] == "qq:private"
    assert p["conversation_key"] == "qq:private:1234567890"


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
    print("conversation key tests ok")
