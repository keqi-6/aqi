"""承诺 = intentions(kind=promise) 的视图：单一目标系统。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-cm-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-cm-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import store as S
S.DB = os.path.join(tempfile.mkdtemp(prefix="aqi-cm-db-"), "store.db")
from aqi.social import commitments as C
from aqi.mind import intentions as I


def test_add_creates_promise_intention():
    c = C.add("回头帮你看看镇上的客栈", to="柯祁", when="今晚")
    assert c and c["status"] == "open"
    rows = [i for i in I.all() if i.get("kind") == "promise"]
    assert len(rows) == 1 and rows[0]["goal"].startswith("答应：")
    assert C.open_items()[0]["what"] == "回头帮你看看镇上的客栈"


def test_close_updates_intention():
    c = C.add("去看看桥头", to="柯祁")
    C.close(c["id"], "去了", source="mud")
    rows = [i for i in I.all() if i.get("kind") == "promise"]
    row = next(i for i in rows if (i.get("promise") or {}).get("what") == "去看看桥头")
    assert row["status"] == "done"
    assert all(x["what"] != "去看看桥头" for x in C.open_items())


def test_no_separate_json_store():
    p = os.path.join(os.path.dirname(__file__), "..", "..", "aqi", "social", "commitments.py")
    src = open(p, encoding="utf-8").read()
    assert "runtime.load(KEY" not in src and 'runtime.save(KEY' not in src


def test_prune_does_not_forget_promises():
    """M16/P1-5：prune(keep=5) 只能剪普通意图，承诺不能被数量上限静默忘掉。"""
    import tempfile
    old = S.DB
    S.DB = os.path.join(tempfile.mkdtemp(prefix="aqi-cm-prune-"), "store.db")
    try:
        c = C.add("测试承诺不要被剪掉", to="柯祁")
        assert c
        for i, name in enumerate(("甲事", "乙事", "丙事", "丁事", "戊事", "己事")):
            I.add(name, kind="other", source="self")
        I.prune(5)
        rows = [i for i in I.all() if i.get("kind") == "promise"]
        row = next(i for i in rows if (i.get("promise") or {}).get("what") == "测试承诺不要被剪掉")
        assert row.get("status") == "active", row
        assert any(x["what"] == "测试承诺不要被剪掉" for x in C.open_items()), C.open_items()
    finally:
        S.DB = old


def test_forgotten_promise_is_not_open():
    """M16/P1-5：intent 已 forgotten 时，视图不能还因为 promise.status=open 显示 open。"""
    import tempfile
    old = S.DB
    S.DB = os.path.join(tempfile.mkdtemp(prefix="aqi-cm-forgot-"), "store.db")
    try:
        c = C.add("测试已经忘记的承诺", to="柯祁")
        assert c
        rows = [i for i in I.all() if (i.get("promise") or {}).get("what") == "测试已经忘记的承诺"]
        it = rows[0]
        it["status"] = "forgotten"
        I.save([it])
        assert all(x["what"] != "测试已经忘记的承诺" for x in C.open_items()), C.open_items()
    finally:
        S.DB = old


def test_visible_when_promise_meta_exists_even_if_kind_other():
    """M16/P1-5：承诺的真相是 promise 子对象；kind 被写成 other 也不能消失。"""
    import tempfile, time
    old = S.DB
    S.DB = os.path.join(tempfile.mkdtemp(prefix="aqi-cm-kind-"), "store.db")
    try:
        it = I.add("普通目标占位", kind="other", source="self")
        it["promise"] = {"what": "隐藏的承诺", "status": "open",
                         "ts": time.time(), "kw": "隐藏承诺"}
        I.save([it])
        assert any(x["what"] == "隐藏的承诺" for x in C.open_items()), C.open_items()
    finally:
        S.DB = old


if __name__ == "__main__":
    test_add_creates_promise_intention()
    test_close_updates_intention()
    test_no_separate_json_store()
    test_prune_does_not_forget_promises()
    test_forgotten_promise_is_not_open()
    test_visible_when_promise_meta_exists_even_if_kind_other()
    print("commitments store tests ok")
