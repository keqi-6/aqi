"""认知回路：阶段化的决策管线。参考 CoALA 的 propose→evaluate→select→execute→learn，
和 Cradle 的 information gathering→task inference→skill curation。
内核只按顺序跑阶段；每个阶段是插件。
"""
STAGES = ["stage_perceive", "stage_retrieve", "stage_propose", "stage_select", "stage_learn"]

def run(reg, ctx, state, world, upto="stage_select"):
    """按顺序调度阶段插件；world 是共享黑板，每段往里写自己产出的部分。"""
    trace = []
    for stage in STAGES:
        if stage == "stage_learn":
            continue  # learn 在动作执行后单独跑
        got = reg.dispatch(stage, ctx, state, world)
        trace.append((stage, [name for name, _ in got]))
        if stage == upto: break
    return trace

def learn(reg, ctx, state, world, action, result, ok):
    return reg.dispatch("stage_learn", ctx, state, world, action, result, ok)
