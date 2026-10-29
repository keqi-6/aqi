"""世界边界：QQ 是聊天室，MUD 是另一个世界。防止她把群友当成同路的人。"""
import re

DIRECTION = re.compile(r"(怎么走|往哪走|怎么去|带我去|你们在哪|你在哪|哪条路|怎么过去|同路|一起走|一起来|过来吧)")
WATER_Q = re.compile(r"(水源|水|井|河|湖).{0,12}(在哪|哪儿|哪里|哪边|怎么走|怎么去|有吗|有没有|能灌|能打|能喝)|(哪|怎么).{0,12}(灌水|打水|取水|喝水|水源|井|河|湖)|(你那边|你们那边).{0,20}(水|井|河|湖)")
GAME = re.compile(r"(游戏|江湖|谷|镇上|客栈|酒铺|树林|溪|河|湖|井|水源|水快|灌水|打水|取水|喝水|MUD|北侠|任务|副本)")

def asking_group_for_directions(reply, latest_msg=""):
    r = reply or ""
    if not (DIRECTION.search(r) or WATER_Q.search(r)):
        return False
    # 回复里在问路，且当前话题沾游戏 → 判定为"拿群友当同路的人"
    return bool(GAME.search(r) or GAME.search(latest_msg or ""))

# 这些短语来自系统提示/守卫，不是她会说的话；出现在改写结果里就是泄漏
_RULE_LEAK = ("别问群友", "不在你的游戏里", "去游戏里找", "问NPC", "问 NPC",
              "路、水源和任务", "自己去游戏里")


def rewrite_ok(orig, new):
    """改写结果是否可被采用：不能是规则文本、不能仍问路、不能空/过长。"""
    n = str(new or "").strip()
    if not n:
        return False
    if any(p in n for p in _RULE_LEAK):
        return False
    if len(n) > max(80, len(str(orig or "")) * 1.5):
        return False
    if asking_group_for_directions(n):
        return False
    return True


def note(reply, latest_msg="", logger=None):
    """只记录疑似混淆，不改写她的回复。"""
    if asking_group_for_directions(reply, latest_msg):
        if logger: logger.info(f"[worlds] 疑似把群友当同路人: {reply[:60]!r}")
        return True
    return False

if __name__ == "__main__":
    for t in ["你们那边往哪走啊", "酒铺怎么走", "今天吃什么好", "在群里问一下镇上怎么走"]:
        print(t, "->", note(t, "阿栖你在游戏里怎么走"))
