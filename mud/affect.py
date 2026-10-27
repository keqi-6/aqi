"""情绪状态：与"需求"分开的独立变量（效价 / 唤醒度），事件驱动、自然衰减。
参考：认知架构里 affect 与 drive 是两个系统。
"""
import json, math, os, time

PATH = "/opt/qqbot/mud/affect.json"
HALF_LIFE_MIN = 45.0     # 情绪半衰期约 45 分钟
NEUTRAL = 0.0

def _load():
    try:
        d = json.load(open(PATH, encoding="utf-8"))
    except Exception:
        d = {}
    return {"valence": d.get("valence", 0.0), "arousal": d.get("arousal", 0.3),
            "ts": d.get("ts", time.time()), "why": d.get("why", "")}

def _save(d):
    json.dump(d, open(PATH, "w", encoding="utf-8"), ensure_ascii=False)

def current():
    d = _load()
    age_min = max(0.0, (time.time() - d["ts"]) / 60.0)
    k = 0.5 ** (age_min / HALF_LIFE_MIN)
    return {"valence": round(d["valence"] * k, 2),
            "arousal": round(0.3 + (d["arousal"] - 0.3) * k, 2),
            "why": d.get("why", "")}

def apply(dv=0.0, da=0.0, why=""):
    """给情绪一个冲量。dv 正=愉悦，负=不快；da 正=激动。"""
    d = current()
    d["valence"] = max(-1.0, min(1.0, d["valence"] + dv))
    d["arousal"] = max(0.0, min(1.0, d["arousal"] + da))
    d["ts"] = time.time()
    if why: d["why"] = why[:40]
    _save(d)
    return d

def tone():
    """把情绪翻译成语气指令（给聊天注入用）。"""
    c = current(); v, a = c["valence"], c["arousal"]
    if v < -0.35:  t = "有点闷，话更少，不想解释"
    elif v < -0.1: t = "不太起劲，回得短"
    elif v > 0.4:  t = "心情不错，愿意多说两句"
    elif v > 0.15: t = "还算轻快"
    else:          t = "平平的"
    if a > 0.7:    t += "，有点兴奋"
    elif a < 0.2:  t += "，懒懒的"
    return t

if __name__ == "__main__":
    print("现在:", current())
    apply(0.2, 0.1, "test")
    print("施加后:", current(), "| 语气:", tone())
