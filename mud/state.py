"""状态契约：字段类型固定，None 非法。
任何模块读状态前先 validate()，坏数据进不来。"""
from typing import Any

SCHEMA = {
    "location": str, "exits": list, "items": list, "npcs": list,
    "inventory": list, "hp_num": dict, "status_text": str, "screen": str,
}

def validate(st: dict) -> dict:
    """把不合规的字段修正成合法默认值，并返回副本。"""
    out = dict(st or {})
    for k, t in SCHEMA.items():
        v = out.get(k)
        if not isinstance(v, t):
            if t is str: out[k] = "" if v is None else str(v)
            elif t is list: out[k] = []
            elif t is dict: out[k] = {}
    hp = out.get("hp_num") or {}
    for k in ("food", "max_food", "water", "max_water", "qi", "max_qi", "jing", "jingli"):
        if hp.get(k) is not None and not isinstance(hp[k], int):
            try: hp[k] = int(hp[k])
            except Exception: hp.pop(k, None)
    out["hp_num"] = hp
    return out
