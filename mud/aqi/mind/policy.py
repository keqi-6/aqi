"""策略层：规则放 JSON，引擎统一求值。新增情况只改数据，不改代码。"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import ROOT, MUD, DATA
import json

PATH = MUD + "/policy.json"

def _val(state, drv, key, world=None):
    if key == "broke":
        return True if (world or {}).get("broke") else None
    if key.endswith("_lt") or key.endswith("_gt"):
        base, op = key.rsplit("_", 1)
        if base in ("food", "water"):
            return (state.get("hp_num") or {}).get(base)
        if base == "tired":
            return (drv or {}).get("困")
        if base == "broke":
            return True if (world or {}).get("broke") else None
        return None
    return None

def aims(state, drv, world=None):
    try: rules = json.load(open(PATH, encoding="utf-8"))
    except Exception: return []
    out = []
    for r in rules:
        ok = True
        for k, v in (r.get("when") or {}).items():
            cur = _val(state, drv, k, world)
            if cur is None: ok = False; break
            if k.endswith("_lt") and not cur < v: ok = False; break
            if k.endswith("_gt") and not cur > v: ok = False; break
        if ok: out.append({"id": r["id"], "aim": r["aim"]})
    return out

if __name__ == "__main__":
    st = {"hp_num": {"food": 10, "water": 300}}
    print(aims(st, {"困": 0.2}))
