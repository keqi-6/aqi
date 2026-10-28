"""确定性路由：envelope.target 必须等于当前频道；绝不跨频道投递。

只做结构/隐私路由，不改写内容；失败返回明确 drop，不猜、不换频道。
"""
from aqi.core.envelope import Envelope, validate


def route(env, current, private_refs=()):
    if not isinstance(env, Envelope):
        return {"ok": False, "action": "drop", "reason": "not_envelope"}
    errs = validate(env, private_refs=private_refs)
    if errs:
        return {"ok": False, "action": "drop", "reason": ";".join(errs)}
    if env.target != current:
        return {"ok": False, "action": "drop",
                "reason": f"target_mismatch:{env.target}!={current}"}
    return {"ok": True, "action": "deliver", "reason": ""}
