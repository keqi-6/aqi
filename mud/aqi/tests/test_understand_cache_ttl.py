"""R#26：理解缓存的 TTL 只在写入时裁剪，读取时完全不校验。

_cache_put 里写着"超过 24 小时就丢"（understand.py:209），但 _cache_get
只按 hash 查表、不看 ts。于是缓存一旦停写，里面的旧结果就永久有效：
生产 understand_cache.json 里 503 条全部超过 24 小时，最新一条停在
2026-10-30，却仍会被 parse() 当成有效结果直接返回（understand.py:217 命中
后 return，跳过 :239 的模型调用）。

这不是磁盘浪费，是行为问题：她会拿十几天前的理解当此刻的理解。TTL 的意图
写入方已经声明过，读取方遵守它属于修 bug，不是改行为。
"""
import json
import os
import sys
import tempfile
import time

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-r26-runtime-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-r26-data-"))
HERE = os.path.dirname(__file__)
MUD = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, MUD)


def _with_cache(entries):
    """把 understand_cache 换成给定内容，返回恢复函数。"""
    from aqi.core import runtime
    old_load, old_save = runtime.load, runtime.save
    store = {"understand_cache": entries}

    def load(k, d=None):
        return store.get(k, d)

    def save(k, v):
        store[k] = v

    runtime.load, runtime.save = load, save
    def restore():
        runtime.load, runtime.save = old_load, old_save
    return store, restore


def test_expired_entry_is_not_returned():
    """超过 24 小时的缓存条目不能再被当成有效结果。"""
    from aqi.mind import understand
    old = time.time() - 3 * 86400
    import hashlib
    h = hashlib.md5(("v8|" + "jq" + "|" + "老回显")[:600].encode("utf-8", "ignore")).hexdigest()[:16]
    store, restore = _with_cache({h: {"out": {"has_task": True, "task": "旧任务"}, "ts": old}})
    try:
        got = understand._cache_get("jq", "老回显")
        assert got is None, f"过期条目不该被返回: {got}"
    finally:
        restore()


def test_fresh_entry_still_returned():
    """24 小时内的缓存照常命中，别把缓存功能一起关掉。"""
    from aqi.mind import understand
    import hashlib
    h = hashlib.md5(("v8|" + "jq" + "|" + "新回显")[:600].encode("utf-8", "ignore")).hexdigest()[:16]
    store, restore = _with_cache({h: {"out": {"has_task": True, "task": "新任务"}, "ts": time.time()}})
    try:
        got = understand._cache_get("jq", "新回显")
        # _cache_get 返回 {"out":..., "ts":...}，解包成业务字段是 parse() 的事
        assert got is not None and got.get("out", {}).get("task") == "新任务", got
    finally:
        restore()


def test_entry_without_ts_is_treated_as_expired():
    """没有 ts 的旧格式条目无法证明新鲜，按过期处理。"""
    from aqi.mind import understand
    import hashlib
    h = hashlib.md5(("v8|" + "jq" + "|" + "无戳回显")[:600].encode("utf-8", "ignore")).hexdigest()[:16]
    store, restore = _with_cache({h: {"has_task": True, "task": "无戳"}})
    try:
        assert understand._cache_get("jq", "无戳回显") is None
    finally:
        restore()


def test_put_still_prunes_old_entries():
    """写入侧的裁剪行为保持不变。"""
    from aqi.mind import understand
    import hashlib
    old_h = hashlib.md5(("v8|" + "jq" + "|" + "很久以前")[:600].encode("utf-8", "ignore")).hexdigest()[:16]
    store, restore = _with_cache({old_h: {"out": {"has_task": True}, "ts": time.time() - 5 * 86400}})
    try:
        understand._cache_put("jq", "现在的回显", {"has_task": False, "task": ""})
        assert old_h not in store["understand_cache"], "过期条目应在写入时被裁掉"
    finally:
        restore()


if __name__ == "__main__":
    test_expired_entry_is_not_returned()
    test_fresh_entry_still_returned()
    test_entry_without_ts_is_treated_as_expired()
    test_put_still_prunes_old_entries()
    print("R#26 tests ok")
