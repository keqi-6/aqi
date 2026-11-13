"""P4-C6：qq_recent 默认不返回 private；必须显式 allow_private。"""
import json, os, sys, tempfile, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
import mcp_qq


def _with_bus(fn):
    old = mcp_qq.BUS
    p = tempfile.mktemp()
    mcp_qq.BUS = p
    now = time.time()
    with open(p, "w", encoding="utf-8") as f:
        for r in [
            {"ts": now, "source": "qq", "kind": "in", "visibility": "public",
             "channel": "qq:group", "who": "u1", "text": "public"},
            {"ts": now, "source": "qq", "kind": "in", "visibility": "private",
             "channel": "qq:private", "who": "u1", "text": "private"},
        ]:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    try:
        fn()
    finally:
        mcp_qq.BUS = old
        try: os.unlink(p)
        except OSError: pass


def test_recent_default_excludes_private():
    def run():
        out = mcp_qq._recent(minutes=5, limit=10)
        assert [r["text"] for r in out] == ["public"], out
    _with_bus(run)


def test_recent_explicit_allow_private():
    def run():
        out = mcp_qq._recent(minutes=5, limit=10, allow_private=True)
        assert {r["text"] for r in out} == {"public", "private"}, out
    _with_bus(run)


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
    print("mcp qq private tests ok")
