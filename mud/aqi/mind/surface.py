"""世界边界：QQ 是聊天室，MUD 是另一个世界。防止她把群友当成同路的人。"""
import re

DIRECTION = re.compile(r"(怎么走|往哪走|怎么去|带我去|你们在哪|你在哪|哪条路|怎么过去|同路|一起走|一起来|过来吧)")
GAME = re.compile(r"(游戏|江湖|谷|镇上|客栈|酒铺|树林|溪|河|MUD|北侠|任务|副本)")

SAFE = "这个得我自己摸，问你们也没用"

def asking_group_for_directions(reply, latest_msg=""):
    r = reply or ""
    if not DIRECTION.search(r):
        return False
    # 回复里在问路，且当前话题沾游戏 → 判定为"拿群友当同路的人"
    return bool(GAME.search(r) or GAME.search(latest_msg or ""))

def sanitize(reply, latest_msg=""):
    if asking_group_for_directions(reply, latest_msg):
        return SAFE
    return reply

if __name__ == "__main__":
    for t in ["你们那边往哪走啊", "酒铺怎么走", "今天吃什么好", "在群里问一下镇上怎么走"]:
        print(t, "->", sanitize(t, "阿栖你在游戏里怎么走"))
