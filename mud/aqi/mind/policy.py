"""策略层：规则放 JSON，引擎统一求值。新增情况只改数据，不改代码。"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import MUD
import json

from aqi.core.paths import rt
PATH = rt("policy.json")
# 仓库自带的默认策略：`mud/*.json` 是运行态（gitignore），干净部署/CI 里没有 policy.json。
# 没有它 → aims() 返回空 → 口渴/饿/没钱这些本能全都不存在（CI 抓到的真问题）。
DEFAULT_PATH = _os.path.join(_os.path.dirname(MUD), "configs", "policy.default.json")


def _rules():
    for p in (PATH, DEFAULT_PATH):
        try:
            rules = json.load(open(p, encoding="utf-8"))
            if isinstance(rules, list) and rules:
                return rules
        except Exception:
            continue
    return []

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
    rules = _rules()
    if not rules:
        return []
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
