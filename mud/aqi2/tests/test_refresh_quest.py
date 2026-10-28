"""P3-4a：jq 缓存不能阻止 quest 更新；任务不自动变 intent。"""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.game import refresh


def test_cached_jq_still_reparses():
    from aqi.mind import understand, intentions
    old_u = understand.parse
    old_i = intentions.all
    old_k = None
    try:
        from aqi.memory import knowledge
        old_k = knowledge.add
        knowledge.add = lambda *a, **k: None
    except Exception:
        pass
    understand.parse = lambda kind, raw, st=None, world=None: {
        "has_task": True, "finished": False, "target": "药铺",
        "action": "buy yao", "goal": "去药铺买药", "tags": ["buy"]}
    try:
        w = {"jq_hint": "去药铺买药", "jq_ts": time.time(),
             "quest": {"action": "go 票号", "name": "票号"}}
        forward = []
        refresh.quest({}, w, lambda: forward.append(1) or "")
        assert w["quest"]["action"] == "buy yao", w["quest"]
        assert forward == []          # 缓存有效，不重新发 jq
        assert not any(i.get("status") == "active" for i in intentions.all())
    finally:
        understand.parse = old_u
        if old_k is not None:
            from aqi.memory import knowledge
            knowledge.add = old_k


if __name__ == "__main__":
    test_cached_jq_still_reparses()
    print("refresh quest tests ok")
