from aqi.mind import drives, policy, chain

def on_observe(ctx, state, world):
    d = drives.compute(state, world)
    world["drives"] = d
    world["aims"] = policy.aims(state, d, world)
    gmap = {"water": "water", "food": "food", "sleep": "sleep", "broke": "money", "full": "explore"}
    goal = gmap.get((world["aims"] or [{}])[0].get("id", ""), "")
    world["means"] = chain.means(goal, world) if goal else []
    return d
