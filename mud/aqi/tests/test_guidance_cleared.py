"""P0-1c：失效指引必须能被真正清掉，且不能吃掉整轮决策。

真实现场（15:06–15:10）：world.guidance 指向铁匠铺（east），人在药铺（唯一出口
southwest）。reflexes.guidance 每步都返回「指引和出口不符，停下」，4 步没有
任何动作、没有 LLM 调用；guidance.clear() 只 pop 内存，brain._merge_world 是
合并语义，磁盘旧 guidance 永远保留，于是下一轮又被读回来。
"""
import os, sys, tempfile, time

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-guidance-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-guidance-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from aqi.mind import guidance
from aqi.game import reflexes


def _g(steps, i=0, ts=None):
    return {"steps": steps, "i": i, "target": "铁匠铺", "source": "npc",
            "conf": 0.3, "ts": ts or time.time(), "fails": 0, "lost": False}


def test_clear_is_mergeable_with_disk_state():
    world = {}
    guidance.start(world, [{"dir": "east", "to": "铁匠铺"}], target="铁匠铺")
    assert guidance.active(world)
    guidance.clear(world)
    assert not guidance.active(world)
    # 模拟 brain._merge_world：磁盘旧值 + 内存 tombstone
    disk = {"guidance": _g([{"dir": "east", "to": "铁匠铺"}])}
    merged = dict(disk)
    merged.update(world)
    assert not guidance.active(merged), merged


def test_mismatched_guidance_returns_to_llm():
    world = {"guidance": _g([{"dir": "east", "to": "铁匠铺"}])}
    st = {"location": "药铺", "exits": ["southwest"]}
    sent = []
    r = reflexes.guidance(st, world, lambda c: sent.append(c) or "", lambda full=True: (st, ""))
    assert r is None, r
    assert sent == [], "不该替她发命令"
    assert not guidance.active(world), "失效指引要被清掉"


def test_matching_step_still_executes():
    world = {"guidance": _g([{"dir": "east", "to": "B"}])}
    calls = []
    seen = {"n": 0}

    def send(c):
        calls.append(c)
        return "你往东走去。\n> "

    def observe(full=True):
        seen["n"] += 1
        if seen["n"] == 1:
            return {"location": "A", "exits": ["east"]}, ""
        return {"location": "B", "exits": []}, ""

    r = reflexes.guidance({"location": "A", "exits": ["east"]}, world, send, observe)
    assert r is not None and calls == ["east"], (r, calls)


if __name__ == "__main__":
    test_clear_is_mergeable_with_disk_state()
    test_mismatched_guidance_returns_to_llm()
    test_matching_step_still_executes()
    print("guidance clear tests ok")
