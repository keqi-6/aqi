"""状态契约：字段类型固定，None 非法。
任何模块读状态前先 validate()，坏数据进不来。"""

SCHEMA = {
    "location": str, "exits": list, "items": list, "npcs": list,
    "inventory": list, "hp_num": dict, "status_text": str, "screen": str,
}


def stamp(st, now, *, look_ok=False, body_at=None, body_fresh=False,
          inv_ok=False, success=False):
    """唯一的“事实时间”契约：每个字段只标最近一次成功观测。

    - look_ok → look_at=now
    - body_fresh → body_at=now；只有旧 hp 时 body_at 保留旧值
    - inv_ok → inventory_at=now
    - 任一成功 → observed_at=now；失败只推进 last_attempt_at
    """
    out = dict(st or {})
    if look_ok:
        out["look_at"] = now
    if body_at:
        out["body_at"] = body_at
    if body_fresh:
        out["body_at"] = now
    if inv_ok:
        out["inventory_at"] = now
    if success or look_ok or body_fresh or inv_ok:
        out["observed_at"] = now
    out["last_attempt_at"] = now
    return out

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
