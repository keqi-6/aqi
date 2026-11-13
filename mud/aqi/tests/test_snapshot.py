"""P5：跨设备快照含核心状态、manifest、SQLite 一致备份。"""
import json, os, sqlite3, sys, tarfile, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
import snapshot


def _root():
    d = tempfile.mkdtemp(prefix="aqi-snap-")
    os.makedirs(os.path.join(d, "data"))
    os.makedirs(os.path.join(d, "mud"))
    c = sqlite3.connect(os.path.join(d, "data", "store.db"))
    c.execute("create table docs(id integer primary key, text text)")
    c.execute("insert into docs(text) values('x')")
    c.commit(); c.close()
    for name in ("state.json", "intentions.json", "world.json", "containers.json"):
        json.dump({"name": name}, open(os.path.join(d, "mud", name), "w"))
    open(os.path.join(d, "mud", "self.md"), "w").write("# self\n")
    return d


def test_snapshot_has_manifest_and_core_files():
    root = _root()
    p, man = snapshot.create(root=root, out_dir=os.path.join(root, "snaps"), keep=2)
    assert os.path.exists(p) and man["files"]
    with tarfile.open(p, "r:gz") as t:
        names = t.getnames()
    assert "manifest.json" in names
    assert any(n.endswith("store.db") for n in names)
    assert any(n.endswith("state.json") for n in names)
    assert any(n.endswith("self.md") for n in names)
    assert not any("token" in n.lower() or "secret" in n.lower() for n in names)


def test_keep_retention():
    root = _root()
    out = os.path.join(root, "snaps")
    for i in range(4):
        snapshot.create(root=root, out_dir=out, keep=2, tag=f"t{i}")
    snaps = [x for x in os.listdir(out) if x.endswith(".tar.gz")]
    assert len(snaps) <= 2, snaps


if __name__ == "__main__":
    test_snapshot_has_manifest_and_core_files()
    test_keep_retention()
    print("snapshot tests ok")
