"""她的水壶认知：只从游戏里的观察来，不假设源码数字。
- look hulu 的说明：装满了/七、八分满/五、六分满/少许/空
- 每喝一口，记一次；状态栏的水涨了多少也记下来（经验值）
"""
import sys, re, time
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

KEY = "containers"
LEVELS = {"装满了": "满", "七、八分满": "七分", "五、六分满": "五分", "少许": "少许",
          "一滴也不剩": "空", "是空的": "空"}

def load():
    return runtime.load(KEY, {})

def save(d):
    runtime.save(KEY, d)

def _key(name):
    n = str(name or "").lower()
    if "hulu" in n or "葫芦" in n: return "hulu"
    if "jiudai" in n or "酒袋" in n: return "jiudai"
    return n.split()[-1] if n else ""

def from_look(text):
    """只用 look 的说明校准：这是她在游戏里能看到的。"""
    t = str(text or "")
    m = re.search(r"(装满了|七、八分满|五、六分满|少许|一滴也不剩|是空的)", t)
    if not m: return None
    name = "jiudai" if "酒袋" in t and "葫芦" not in t else "hulu"
    d = load()
    c = d.setdefault(name, {})
    c["level"] = LEVELS.get(m.group(1), "?")
    c["sips"] = 0
    c["ts"] = time.time()
    save(d); return c

def on_fill(name, out=""):
    d = load(); k = _key(name)
    c = d.setdefault(k, {})
    if re.search(r"灌满|装满了|满了", out or ""):
        c["level"] = "满"; c["sips"] = 0; c["ts"] = time.time()
    save(d); return c

def on_drink(name, out=""):
    d = load(); k = _key(name)
    c = d.setdefault(k, {})
    if re.search(r"喝太多|灌不下", out or ""): return c
    c["sips"] = int(c.get("sips", 0)) + 1
    c["ts"] = time.time()
    # 只有游戏自己说"空了"才知道空了；否则保持看到的等级
    if re.search(r"不剩|是空的|已经空", out or ""):
        c["level"] = "空"
    save(d); return c

def mark_empty(name="hulu"):
    d = load(); k = _key(name)
    c = d.setdefault(k, {})
    c["level"] = "空"; c["ts"] = time.time()
    save(d); return c

def peek(name=""):
    d = load()
    return d.get(_key(name), {}) if name else d

def best():
    d = load()
    best_level, best_name, best_left = "", "", 0
    for k, c in d.items():
        if c.get("level") in (None, "", "空"): continue
        best_left, best_name, best_level = 1, k, c.get("level")
    return best_left, best_name, best_level

def describe():
    left, name, level = best()
    return f"{name}（{level}）" if name else "壶是空的或不知道"

def learn_sip_gain(before, after, drinks=1):
    """从状态栏变化里学：喝一口大概涨多少水（她自己的经验）。"""
    try:
        b, a = (before or {}).get("water"), (after or {}).get("water")
        if b is None or a is None or a <= b or drinks < 1: return None
        d = runtime.load("sip_gain", {"n": 0, "sum": 0})
        d["n"] += drinks; d["sum"] += (a - b)
        runtime.save("sip_gain", d)
        return round(d["sum"] / d["n"], 1)
    except Exception:
        return None

def sip_gain():
    d = runtime.load("sip_gain", {})
    return round(d.get("sum", 0) / d["n"], 1) if d.get("n") else None

if __name__ == "__main__":
    print(load()); print(describe()); print("一口涨:", sip_gain())
