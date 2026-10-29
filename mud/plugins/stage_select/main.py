"""P2：选择阶段不再用效用/软随机筛候选。

候选只由心智从原始可得集合里决定；这里保留阶段钩子，清空旧的程序候选，
避免任何 top-k/排序继续影响决策。
"""

def stage_select(ctx, state, world):
    world["candidates"] = []
    return 0
