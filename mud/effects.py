"""效果判定：只比较"前一次观测"和"这一次观测"的差异。
不匹配文案、不猜语义——状态变了就是变了。"""
import json

def diff(before, after):
    """返回真正发生变化的字段。"""
    ch = {}
    if not before or not after:
        return ch
    if before.get("location") and after.get("location") and before["location"] != after["location"]:
        ch["location"] = (before["location"], after["location"])
    if sorted(before.get("exits") or []) != sorted(after.get("exits") or []):
        ch["exits"] = True
    b, a = set(before.get("inventory") or []), set(after.get("inventory") or [])
    if a - b: ch["gained"] = sorted(a - b)
    if b - a: ch["lost"] = sorted(b - a)
    bn, an = before.get("hp_num") or {}, after.get("hp_num") or {}
    for k in ("food", "water", "qi", "jing", "jingli"):
        if bn.get(k) is not None and an.get(k) is not None and bn[k] != an[k]:
            ch[k] = (bn[k], an[k])
    if before.get("status_text") != after.get("status_text") and after.get("status_text"):
        ch["status"] = after["status_text"]
    return ch

def verdict(before, after, output=""):
    """成功 = 有任何字段变化；报错关键词 = 失败；其余算中性。"""
    ch = diff(before, after)
    if ch:
        return {"success": True, "changes": ch, "evidence": json.dumps(ch, ensure_ascii=False)[:80]}
    if output and any(k in output for k in ("什么？", "你不能", "没有这样", "走不动", "一滴也不剩", "是空的", "没有地方")):
        return {"success": False, "changes": {}, "evidence": "没有产生任何变化，且游戏不认这个做法"}
    return {"success": False, "changes": {}, "neutral": True, "evidence": "无变化（中性，不算成功）"}

if __name__ == "__main__":
    b = {"location": "杂货铺", "hp_num": {"food": 0, "water": 10}, "inventory": ["Hulu"]}
    a = {"location": "集镇小道", "hp_num": {"food": 100, "water": 10}, "inventory": ["Hulu", "Ye guo"]}
    print(diff(b, a)); print(verdict(b, a, "你捡起一颗野果"))
