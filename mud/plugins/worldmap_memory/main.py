from aqi.mind import worldmap
def on_observe(ctx, state, world):
    m = worldmap.load()
    prev = (world.get("last_state") or {}).get("location")
    cur = state.get("location")
    m = worldmap.see_room(m, cur, state.get("desc") or state.get("room_desc") or "",
                          state.get("exits"), state.get("room_items"), state.get("npcs"))
    if prev and cur and prev != cur:
        worldmap.record_move(m, prev, world.get("last_dir") or "", cur, True)
    worldmap.save(m)
    return {"rooms": len(m.get("rooms", {}))}
