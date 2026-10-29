"""运行态文件服务：world/state/map/affect 等实时状态统一读写。
- 原子写（tmp + rename），避免写一半被读
- 文件锁，避免 brain / 插件 / 试点并发写坏
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import MUD
import fcntl, json, os, tempfile

# 运行态根目录：生产默认 mud/；测试/CI 用 AQI_RUNTIME 指到临时目录。
# 参考 pytest 的 tmp_path / Django 的 test DB：测试绝不写生产运行态。
BASE = os.environ.get("AQI_RUNTIME") or (MUD + "")
FILES = {
    "world": "world.json",
    "state": "state.json",
    "map": "map.json",
    "affect": "affect.json",
    "people": "people.json",
    "group_memory": "group_memory.json",
    "group_style": "group_style.json",
    "card": "card.json",
    "containers": "containers.json",
    "inner": "inner.json",
    "selfstate": "selfstate.json",
    "workspace": "workspace.json",
    "intentions": "intentions.json",
    "tasks": "tasks.json",
    "qq_policy": "qq_policy.json",
    "qq_sent": "qq_sent.json",
    "qq_ambient": "qq_ambient.json",
    "qq_activity": "qq_activity.json",
    "qq_last_reply": "qq_last_reply.json",
    "qq_last_msg": "qq_last_msg.json",
    "qq_mind": "qq_mind.json",
    "qq_mind_seen": "qq_mind_seen.json",
    "qq_mind_her_seen": "qq_mind_her_seen.json",
    "appraisal_flag": "appraisal_flag.json",
    "automations": "automations.json",
    "memory_index": "memory_index.json",
    "place_learned": "place_learned.json",
    "room_visits": "room_visits.json",
    "sip_gain": "sip_gain.json",
    "food_gain": "food_gain.json",

}

def path(name):
    return os.path.join(BASE, FILES.get(name, name if name.endswith(".json") else name + ".json"))

def load(name, default=None):
    try:
        with open(path(name), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default if default is not None else {}

def _write_unlocked(p, obj):
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(p), prefix=".tmp-")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    os.replace(tmp, p)

def save(name, obj):
    p = path(name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    lock = open(p + ".lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX)
        _write_unlocked(p, obj)
        return True
    finally:
        try: fcntl.flock(lock, fcntl.LOCK_UN)
        except Exception: pass
        lock.close()

def update(name, fn, default=None):
    """读-改-写在同一把文件锁内完成；避免两个写者互相覆盖。"""
    p = path(name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    lock = open(p + ".lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX)
        obj = load(name, default if default is not None else {})
        out = fn(obj)
        out = out if out is not None else obj
        _write_unlocked(p, out)
        return out
    finally:
        try: fcntl.flock(lock, fcntl.LOCK_UN)
        except Exception: pass
        lock.close()

if __name__ == "__main__":
    print("world 键数:", len(load("world", {})))
