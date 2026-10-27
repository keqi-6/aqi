"""中文动作词 → 游戏命令的映射（她检索技能时用，避免中英对不上）。"""
MAP = {
    "东": ["east", "go east"], "西": ["west"], "南": ["south"], "北": ["north"],
    "东北": ["northeast"], "西北": ["northwest"], "东南": ["southeast"], "西南": ["southwest"],
    "上": ["up", "climb up"], "下": ["down", "climb down"], "爬": ["climb up", "climb down"],
    "看": ["look"], "查看": ["look"], "瞧": ["look"],
    "喝": ["drink"], "喝水": ["drink"], "解渴": ["drink", "fill"],
    "吃": ["eat"], "充饥": ["eat", "get"], "饿": ["eat", "get"],
    "捡": ["get"], "拿": ["get"], "拾": ["get"], "果子": ["ye guo", "get ye guo"],
    "装水": ["fill"], "灌": ["fill"], "打水": ["fill"],
    "问": ["ask"], "打听": ["ask"],
    "睡": ["sleep"], "买": ["buy", "list"], "卖": ["sell"], "任务": ["jq"],
    "状态": ["hp", "i"], "背包": ["i"], "地图": ["look"],
}

def expand(text):
    """把中文思路扩成可能的命令关键词。"""
    out = set()
    for k, cmds in MAP.items():
        if k in (text or ""):
            out |= {c.split()[0] for c in cmds} | set(cmds)
    return out
