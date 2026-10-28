"""P3-G：反思材料不把 private QQ 带进公开自我。"""
import json, os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
import reflect3
from aqi.core import store as S


def test_gather_excludes_private_qq():
    old_mud, old_db = reflect3.MUD, S.DB
    d = tempfile.mkdtemp(prefix="aqi-reflect-")
    reflect3.MUD = d
    fd, db = tempfile.mkstemp(prefix="aqi-reflect-", suffix=".db"); os.close(fd)
    S.DB = db
    try:
        json.dump({"last_state": {"location": "尚武堂", "hp_num": {"food": 1, "water": 1}},
                   "log": []}, open(os.path.join(d, "world.json"), "w"))
        rows = [
            {"source": "qq", "kind": "in", "who": "u1", "text": "公开群消息",
             "visibility": "public", "ts": 1},
            {"source": "qq", "kind": "in", "who": "u2", "text": "私密内容",
             "visibility": "private", "ts": 2},
        ]
        with open(os.path.join(d, "bus.jsonl"), "w") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        out = reflect3.gather()
        assert "公开群消息" in out, out
        assert "私密内容" not in out, out
    finally:
        reflect3.MUD, S.DB = old_mud, old_db
        try:
            os.unlink(db)
        except OSError:
            pass


if __name__ == "__main__":
    test_gather_excludes_private_qq()
    print("reflect privacy tests ok")
