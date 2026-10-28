"""共享工作空间：同一时刻只有一个焦点。
游戏、QQ、内心都往这里写；决策前读这里，而不是各模块各喊各的。
"""
import sys, time
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

KEY = "workspace"
TTL = 120          # 普通焦点保持时间
HYST = 0.15        # 切换阈值：新焦点要明显更强

def load():
    return runtime.load(KEY, {})

def save(d):
    d["updated"] = time.time()
    runtime.save(KEY, d)

def focus():
    d = load()
    f = d.get("focus") or {}
    if not f: return {}
    if time.time() - float(f.get("since") or 0) > f.get("ttl", TTL):
        return {}
    return f

def offer(kind, text, score=0.5, source="", ttl=TTL):
    """外部直接投递一个焦点候选（QQ 消息、内心想法）。"""
    d = load()
    f = d.get("focus") or {}
    now = time.time()
    cand = {"kind": kind, "text": str(text)[:80], "score": float(score), "source": source, "since": now, "ttl": ttl}
    if not f or score >= float(f.get("score", 0)) + HYST or now - float(f.get("since", 0)) > f.get("ttl", TTL):
        d["focus"] = cand
        save(d)
    return d["focus"]

def tick(state, world, qq=None):
    """每个决策周期调用：汇总候选，选出唯一焦点。"""
    from aqi.mind import attention, intentions, plan, info
    now = time.time()
    cands = []
    if qq is None:
        try:
            import bus
            qq = bus.unread_qq(600)
        except Exception:
            qq = []
    try:
        cands += [{"kind": "attention", "text": n, "score": s, "why": w}
                  for n, s, w in attention.candidates(state, world, qq,
                     intent=(intentions.current() or {}).get("goal"),
                     objectives=__import__("aqi.mind.objectives", fromlist=["pending"]).pending(),
                     hp_status=None)]
    except Exception:
        pass
    try:
        if plan.active(world):
            cands.append({"kind": "plan", "text": "按计划：" + str((world.get("plan") or {}).get("goal", ""))[:30],
                          "score": 1.1, "why": "已经承诺的路线"})
    except Exception:
        pass
    try:
        g = info.gaps()
        for k, v in g.items():
            if not v.get("known") and not v.get("closed"):
                cands.append({"kind": "info", "text": "补信息：" + str(v.get("question") or k)[:30],
                              "score": 0.7, "why": "不知道才要找"})
    except Exception:
        pass
    cands.sort(key=lambda x: -x.get("score", 0))
    best = cands[0] if cands else {"kind": "idle", "text": "没什么非做不可的", "score": 0.1}
    cur = focus()
    if cur and cur.get("kind") != best.get("kind"):
        if float(best.get("score", 0)) < float(cur.get("score", 0)) + HYST:
            best = cur  # 保持，避免每轮抖
    out = {"focus": {**best, "since": (cur.get("since") if cur and cur.get("kind") == best.get("kind") else now),
                     "ttl": TTL},
           "candidates": cands[:5], "updated": now}
    runtime.save(KEY, out)
    return out

def release(kind=""):
    d = load()
    f = d.get("focus") or {}
    if f and (not kind or f.get("kind") == kind):
        d["focus"] = {}
        save(d)

def brief():
    f = focus()
    if not f: return ""
    return f"{f.get('text','')}（{f.get('why','') or f.get('source','')}）"
