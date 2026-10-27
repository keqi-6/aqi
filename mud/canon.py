"""命令归一化：唯一的收口。任何要发给游戏的东西都必须过这里。
- 物品名一律小写（游戏区分大小写）
- 方向限定在 n/s/e/w/u/d 与全称
- 去掉多余空白、中英文标点混用
"""
import re

DIR_ALIAS = {"n": "north", "s": "south", "e": "east", "w": "west",
             "u": "up", "d": "down", "north": "north", "south": "south",
             "east": "east", "west": "west", "up": "up", "down": "down",
             "ne": "northeast", "nw": "northwest", "se": "southeast", "sw": "southwest",
             "northeast": "northeast", "northwest": "northwest",
             "southeast": "southeast", "southwest": "southwest"}
ITEM_VERBS = ("get", "drink", "eat", "fill", "buy", "sell", "give", "put", "drop", "wield", "wear", "remove")
TARGET_VERBS = ("look", "l", "ask", "examine", "check")   # 这些的目标也是英文 id，要小写

def canon(cmd: str) -> str:
    c = re.sub(r"\s+", " ", (cmd or "").strip())
    if not c: return ""
    parts = c.split(" ")
    verb = parts[0].lower()
    if verb in DIR_ALIAS:
        return DIR_ALIAS[verb]
    parts[0] = verb
    if verb in TARGET_VERBS and len(parts) > 1:
        parts[1] = parts[1].lower()
        return " ".join(parts)
    if verb in ITEM_VERBS and len(parts) > 1:
        # 只把"物品名"部分小写，保留数量等
        parts[1] = parts[1].lower()
        if len(parts) > 2 and parts[2].isdigit():
            pass
        elif len(parts) > 2:
            parts[2] = parts[2].lower()
    return " ".join(parts)

def is_direction(cmd: str) -> bool:
    return (cmd or "").lower() in DIR_ALIAS

if __name__ == "__main__":
    for c in ["Eat Ye guo", "DRINK Hulu", "  N ", "buy Jitui", "look RIVER"]:
        print(f"{c!r} -> {canon(c)!r}")
