"""跨设备快照：SQLite 一致备份 + 核心状态 + manifest。不碰 QQ/token。"""
import hashlib
import json
import os
import sqlite3
import tarfile
import tempfile
import time

CORE = ("data/store.db", "mud/card.json", "mud/state.json", "mud/self.md",
        "mud/commitments.json", "mud/intentions.json", "mud/world.json",
        "mud/containers.json")


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(65536), b""):
            h.update(b)
    return h.hexdigest()


def create(root="/opt/qqbot", out_dir=None, keep=7, tag=""):
    root = os.path.abspath(root)
    out_dir = out_dir or os.path.join(root, "data", "snapshots")
    os.makedirs(out_dir, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    safe_tag = "".join(c for c in str(tag or "") if c.isalnum() or c in "-_")[:20]
    name = "snap-" + stamp + (("-" + safe_tag) if safe_tag else "") + ".tar.gz"
    final = os.path.join(out_dir, name)
    work = tempfile.mkdtemp(prefix="aqi-snap-work-")
    files = {}
    try:
        for rel in CORE:
            src = os.path.join(root, rel)
            if not os.path.exists(src):
                continue
            dst = os.path.join(work, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if rel.endswith("store.db"):
                s = sqlite3.connect(src, timeout=30)
                d = sqlite3.connect(dst)
                try:
                    s.backup(d)
                finally:
                    d.close(); s.close()
            else:
                with open(src, "rb") as fi, open(dst, "wb") as fo:
                    fo.write(fi.read())
            files[rel] = _sha(dst)
        manifest = {"created": time.time(), "tag": safe_tag, "files": files}
        with open(os.path.join(work, "manifest.json"), "w", encoding="utf-8") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=1)
        with tarfile.open(final, "w:gz") as t:
            for rel in [""] + list(files):
                p = os.path.join(work, rel) if rel else work
                if rel in files:
                    t.add(os.path.join(work, rel), arcname=rel)
            t.add(os.path.join(work, "manifest.json"), arcname="manifest.json")
    finally:
        import shutil
        shutil.rmtree(work, ignore_errors=True)
    snaps = sorted((os.path.join(out_dir, x) for x in os.listdir(out_dir)
                    if x.startswith("snap-") and x.endswith(".tar.gz")),
                   key=lambda p: os.path.getmtime(p), reverse=True)
    for old in snaps[int(keep):]:
        try: os.unlink(old)
        except OSError: pass
    return final, manifest


def restore(path, root):
    """解包快照到 root；拒绝路径穿越；store.db 做 integrity_check。"""
    root = os.path.abspath(root)
    os.makedirs(root, exist_ok=True)
    with tarfile.open(path, "r:gz") as t:
        t.extractall(root, filter="data")
    db = os.path.join(root, "data", "store.db")
    ok, detail = True, "no_db"
    if os.path.exists(db):
        try:
            c = sqlite3.connect(db)
            detail = c.execute("PRAGMA integrity_check").fetchone()[0]
            ok = (detail == "ok")
            c.close()
        except Exception as e:
            ok, detail = False, str(e)[:80]
    return {"ok": ok, "root": root, "db": db, "detail": detail}


if __name__ == "__main__":
    p, m = create()
    print("snapshot:", p)
    print("files:", len(m.get("files") or {}))
