"""P4-C5：群 recall 只读显式 public；unknown 不默认公开。"""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import store as S
from aqi.memory import memories


def _with_temp(fn):
    old = S.DB
    tmp = tempfile.mktemp(suffix=".db")
    S.DB = tmp
    try:
        fn()
    finally:
        S.DB = old
        try: os.unlink(tmp)
        except OSError: pass


def test_public_strict_excludes_unknown_and_private():
    def run():
        S.put("events", "公开的事", meta={"visibility": "public"}, world="qq")
        S.put("events", "私聊的事", meta={"visibility": "private"}, world="qq")
        S.put("events", "未分类的事", meta={}, world="qq")
        strict = S.query("events", "公开", k=10, world="qq", visibility="public_strict")
        texts = [r["text"] for r in strict]
        assert "公开的事" in texts
        assert "私聊的事" not in texts
        assert "未分类的事" not in texts
    _with_temp(run)


def test_memories_group_recall_uses_strict_public():
    def run():
        S.put("events", "公开记忆", meta={"visibility": "public"}, world="qq")
        S.put("events", "未分类记忆", meta={}, world="qq")
        rows = memories.recall("公开", k=10, world="qq", allow_private=False)
        texts = [r["text"] for r in rows]
        assert "公开记忆" in texts
        assert "未分类记忆" not in texts
    _with_temp(run)


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
    print("visibility strict tests ok")
