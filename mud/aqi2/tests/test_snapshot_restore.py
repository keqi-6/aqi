"""P5：快照可安全恢复，store.db 可打开。"""
import json, os, sqlite3, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
import snapshot


def _root():
    d = tempfile.mkdtemp(prefix="aqi-restore-src-")
    os.makedirs(os.path.join(d, "data")); os.makedirs(os.path.join(d, "mud"))
    c = sqlite3.connect(os.path.join(d, "data", "store.db"))
    c.execute("create table docs(id integer primary key, text text)")
    c.execute("insert into docs(text) values('x')"); c.commit(); c.close()
    json.dump({"core": {"name": "阿栖"}}, open(os.path.join(d, "mud", "card.json"), "w"))
    return d


def test_create_restore_roundtrip():
    src = _root()
    p, man = snapshot.create(root=src, out_dir=os.path.join(src, "snaps"), keep=2)
    dst = tempfile.mkdtemp(prefix="aqi-restore-dst-")
    out = snapshot.restore(p, dst)
    assert os.path.exists(os.path.join(dst, "data", "store.db"))
    assert os.path.exists(os.path.join(dst, "mud", "card.json"))
    c = sqlite3.connect(os.path.join(dst, "data", "store.db"))
    assert c.execute("select text from docs").fetchone()[0] == "x"
    c.close()
    assert out["ok"] is True


if __name__ == "__main__":
    test_create_restore_roundtrip()
    print("snapshot restore tests ok")
