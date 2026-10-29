"""P2：只枚举原始可得，不解释世界。

程序只回答“眼前有哪些原始对象”：出口、地上实体、身上实体、在场的人。
不做食物/容器语义分类、不按 hp 阈值增删、不生成问话/任务/买/睡/路线命令。
语义由心智结合记忆/常识判断。
"""

def stage_retrieve(ctx, state, world):
    def _lst(v, n=40):
        return [str(x) for x in (v or [])][:n]

    world["affordances"] = {
        "exits": _lst(state.get("exits")),
        "items": _lst(state.get("room_items") or state.get("items")),
        "inventory": _lst(state.get("inventory")),
        "npcs": _lst(state.get("npcs")),
    }
    # 兼容旧读者：不再由程序生成命令候选
    world["candidates_raw"] = []
    return 0
