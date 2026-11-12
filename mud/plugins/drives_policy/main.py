from aqi.mind import drives, policy

def on_observe(ctx, state, world):
    """只写有读者的两个键：drives（context.py 的「内在需求」块）、aims（同处）。

    曾经还算一份 means（chain.means 的返回值）塞进 world，但全库没有读者：
    真正读手段的是 chain.describe/aims 的调用方，world 里这份纯属白算白存
    （R#14）。
    """
    d = drives.compute(state, world)
    world["drives"] = d
    world["aims"] = policy.aims(state, d, world)
    return d
