"""运行态文件服务：world/state/map/affect 等实时状态统一读写。
- 原子写（tmp + rename），避免写一半被读
- 文件锁，避免 brain / 插件 / 试点并发写坏
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import ROOT, MUD, DATA
import fcntl, json, os, tempfile

BASE = MUD + ""
FILES = {
    "world": "world.json",
    "state": "state.json",
    "map": "map.json",
    "affect": "affect.json",
    "objectives": "objectives.json",
    "people": "people.json",
    "intents": "intents.json",
    "group_memory": "group_memory.json",
    "group_style": "group_style.json",
}

def path(name):
    return os.path.join(BASE, FILES.get(name, name if name.endswith(".json") else name + ".json"))

def load(name, default=None):
    try:
        with open(path(name), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default if default is not None else {}

def save(name, obj):
    p = path(name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    lock = open(p + ".lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX)
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(p), prefix=".tmp-")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=1)
        os.replace(tmp, p)
        return True
    finally:
        try: fcntl.flock(lock, fcntl.LOCK_UN)
        except Exception: pass
        lock.close()

def update(name, fn, default=None):
    obj = load(name, default if default is not None else {})
    out = fn(obj)
    save(name, out if out is not None else obj)
    return out if out is not None else obj

if __name__ == "__main__":
    print("world 键数:", len(load("world", {})))
