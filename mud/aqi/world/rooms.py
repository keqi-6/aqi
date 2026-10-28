"""房间只读查询：map.json 的结构只在这里解释。"""
from aqi.world import map as worldmap

def all_rooms(map_data=None):
    return (map_data or worldmap.load()).get("rooms") or {}

def get(name, map_data=None):
    return all_rooms(map_data).get(str(name or "")) or {}

def exists(name, map_data=None):
    return str(name or "") in all_rooms(map_data)

def exits(name, map_data=None):
    return list(get(name, map_data).get("exits") or [])

def items(name, map_data=None):
    return list(get(name, map_data).get("items") or [])

def npcs(name, map_data=None):
    return list(get(name, map_data).get("npcs") or [])

def has_item(name, item, map_data=None):
    item = str(item or "").strip().lower()
    return any(item == str(x).strip().lower() for x in items(name, map_data))
