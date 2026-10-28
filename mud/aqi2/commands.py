"""命令规范化：游戏物品 id 通常是小写；显示名保留大写。"""
import re
VERBS = {"eat", "drink", "fill", "get", "look", "lookin", "wield", "wear", "remove", "drop", "give", "put"}

def canonical(cmd):
    parts = str(cmd or "").strip().split()
    if not parts:
        return ""
    v = parts[0].lower()
    if v in VERBS and len(parts) > 1:
        return v + " " + " ".join(parts[1:]).lower()
    return " ".join([v] + parts[1:])
