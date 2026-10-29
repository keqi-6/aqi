"""记忆巩固：清掉重复的动作流水，合并相同文本，让事件库不被噪声淹没。
只在夜里跑（daemon 调用），幂等。
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import MUD
import re, sys, time
sys.path.insert(0, MUD + "")
from aqi.core import store as S

def norm(t):
    t = re.sub(r"^在[^：]{1,12}：", "", t)          # 去掉地点前缀
    t = re.sub(r"[0-9]{2}:[0-9]{2}", "", t)         # 去掉时间
    return t.strip()[:60]

def main(keep=1):
    import sqlite3
    c = sqlite3.connect(S.DB)
    rows = c.execute("SELECT id,text FROM docs WHERE ns='events' AND status='active'").fetchall()
    seen = {}
    removed = 0
    for i, t in rows:
        k = norm(t)
        if not k: continue
        if k in seen:
            c.execute("UPDATE docs SET status='invalid' WHERE id=?", (i,)); removed += 1
        else:
            seen[k] = i
    # 过期：低重要性的旧流水（>48h）不再留着
    import sqlite3, time
    now = time.time()
    expired = 0
    for i, imp, created, source in c.execute(
            "SELECT id,importance,created,source FROM docs WHERE ns='events' AND status='active'"):
        if (imp or 0) <= 0.4 and created and now - created > 48 * 3600:
            # LLM 判断过的记忆由它自己（或后续反思）决定去留，不由程序阈值删
            if str(source or "").startswith("llm.") or str(source or "") == "reflect3":
                continue
            c.execute("UPDATE docs SET status='invalid' WHERE id=?", (i,)); expired += 1
    c.commit(); c.close()
    print(f"事件巩固：保留 {len(seen)} 条，合并 {removed} 条，过期 {expired} 条")

if __name__ == "__main__":
    main()
