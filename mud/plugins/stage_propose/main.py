def stage_propose(ctx, state, world):
    plans = []
    for c in (world.get("candidates_raw") or []):
        if not c.get("cmd"): continue
        plans.append({"cmd": c["cmd"], "why": c.get("why", ""), "kind": c.get("kind", ""), "need": c.get("need", "")})
    world["plans_draft"] = plans
    return len(plans)
