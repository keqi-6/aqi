"""野外生存习惯：定期看状态、身上留余量、见水/食物就补。
阈值来自她自己的经验（状态栏可见），不是源码常数。
"""
import sys, time
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

CHECK_EVERY = 600        # 每 10 分钟看一次 hp/i
FOOD_ITEMS = ("ye guo", "yeguo", "ganliang", "gunfu", "mantou", "jiaozi", "rou")

def food_count(state):
    inv = [str(x).lower() for x in (state.get("inventory") or [])]
    return sum(1 for x in inv if any(k in x for k in FOOD_ITEMS))

def containers_count(state):
    inv = [str(x).lower() for x in (state.get("inventory") or [])]
    return sum(1 for x in inv if "hulu" in x or "葫芦" in x or "jiudai" in x or "酒袋" in x)

def stock(state):
    hp = state.get("hp_num") or {}
    def ratio(k):
        v, m = hp.get(k), hp.get("max_" + k)
        return (v / m) if (v is not None and m) else None
    return {"water": ratio("water"), "food": ratio("food"),
            "food_items": food_count(state), "containers": containers_count(state)}

def needs_restock(st):
    w, f = st.get("water"), st.get("food")
    low = (w is not None and w < 0.6) or (f is not None and f < 0.6)
    lacking = st.get("food_items", 0) < 2 or st.get("containers", 0) < 2
    return bool(low or lacking)

def check_due(world):
    return time.time() - float(world.get("last_check") or 0) > CHECK_EVERY
