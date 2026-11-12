"""评测：她能不能活。跑一段，记录关键指标，作为改动的对照基线。
用法：python3 eval.py [steps]
输出一行 JSON 到 /tmp/eval.jsonl，并打印摘要。
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD") or _os.path.join(_os.environ.get("AQI_ROOT", "/opt/qqbot"), "mud"))
from aqi.core.paths import MUD
import json, os, subprocess, sys, time

WORLD = MUD + "/world.json"

def spend_today():
    try:
        out = subprocess.run([sys.executable, MUD + "/budget.py"], capture_output=True, text=True, timeout=30).stdout
        for line in out.splitlines():
            if line.startswith("合计"): return line.split()[1]
    except Exception:
        pass
    return "?"

def main(steps=3):
    t0 = time.time()
    r = subprocess.run([sys.executable, MUD + "/aqi2/cli_brain.py", "--steps", str(steps)],
                       capture_output=True, text=True,
                       timeout=max(120, steps * 150), env=dict(os.environ))
    try:
        w = json.load(open(WORLD, encoding="utf-8"))
    except Exception:
        w = {}
    st = w.get("last_state", {})
    hp = st.get("hp_num") or {}
    log = w.get("log", [])
    def kind(task):
        t = str(task or "").lower()
        if t.startswith(("eat", "drink", "fill", "get")) or "睡" in t: return "survival"
        if t.startswith(("say", "ask")) or "问" in t: return "social"
        if t.startswith(("north", "south", "east", "west", "up", "down", "climb", "look", "jq")): return "explore"
        return "other"
    recent = log[-10:]
    ks = [kind(e.get("task")) for e in recent]
    autonomy_ratio = round(sum(1 for k in ks if k in ("social", "explore", "other")) / max(1, len(ks)), 2)
    ok = sum(1 for e in log if e.get("ok"))
    rec = {"ts": time.strftime("%m-%d %H:%M"), "steps": steps,
           "location": st.get("location"), "food": hp.get("food"), "water": hp.get("water"),
           "tired": (w.get("drives") or {}).get("疲惫"), "thirst": (w.get("drives") or {}).get("口渴"),
           "rooms": len(json.load(open(MUD + "/map.json", encoding="utf-8")).get("rooms", {})) if os.path.exists(MUD + "/map.json") else 0,
           "ok_recent": ok, "deaths": bool(w.get("dead")),
           "cand_used": w.get("cand_used"), "override": bool(w.get("cand_override")),
           "autonomy_ratio": autonomy_ratio,
           "spend_today": spend_today(), "secs": round(time.time() - t0)}
    with open("/tmp/eval.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print("本轮:", json.dumps(rec, ensure_ascii=False))
    print("输出尾部:", r.stdout.strip().splitlines()[-2:])
    return rec

if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 3)
