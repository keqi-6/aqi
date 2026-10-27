from aqi.social import anomaly, affect

def on_tick(ctx, world, state):
    notes = anomaly.detect(world, state)
    if not notes: return None
    anomaly.record(notes)
    affect.apply(-0.03, 0.02, "注意到自己不对劲")
    return [n["note"] for n in notes]
