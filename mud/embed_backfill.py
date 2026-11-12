"""给库里还缺向量的文档补上嵌入（走本地 8765 服务）。分批、可中断、幂等。"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD") or _os.path.join(_os.environ.get("AQI_ROOT", "/opt/qqbot"), "mud"))
from aqi.core.paths import MUD
import json, sys, time
sys.path.insert(0, MUD + "")
from aqi.core import store as S

BATCH = 16

def main(limit=500):
    c = S._conn()
    rows = c.execute("SELECT id,text FROM docs WHERE (embedding IS NULL OR embedding='') AND status!='invalid' LIMIT ?", (limit,)).fetchall()
    c.close()
    if not rows:
        print("没有需要补的"); return
    n = 0
    for i in range(0, len(rows), BATCH):
        chunk = rows[i:i+BATCH]
        texts = [r[1] for r in chunk]
        try:
            import urllib.request
            body = json.dumps({"input": texts, "model": "potion-multilingual-128M"}).encode()
            req = urllib.request.Request("http://127.0.0.1:8765/v1/embeddings", data=body,
                                         headers={"Content-Type": "application/json"})
            data = json.load(urllib.request.urlopen(req, timeout=30))["data"]
            for row, emb in zip(chunk, data):
                S.set_embedding(row[0], emb["embedding"]); n += 1
        except Exception as e:
            print("批失败:", e); time.sleep(2)
    print(f"补向量 {n} 条")

if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 500)
