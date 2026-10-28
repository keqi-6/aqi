"""社交做法（借 Prom Week / Versu 的 social practices）：
先由规则+效用决定"这一轮做什么"，语言模型只负责把它说出口。
不做的事：不生成台词、不判断话题真假。
"""
import sys
sys.path.insert(0, "/opt/qqbot/mud")

MOVES = {
    "回答": "先答他最后问的那件事，答完就停",
    "接话": "接住他最后一句的情绪或事实，别换话题",
    "安慰": "先接住难受，不急着讲道理",
    "打趣": "轻轻损一句或自嘲，别用力过猛",
    "问一句": "顺着话题问一个具体的，不要连问",
    "说说自己": "说一点自己此刻的实况，别编",
    "安静": "这轮不用接",
}

def choose(message="", addressed=False, mood="", valence=0.0, has_question=False, group_mood=""):
    m = str(message or "")
    if not m and not addressed:
        return {"move": "安静", "why": "没有需要接的话"}
    if addressed and has_question:
        return {"move": "回答", "why": "他在问你，先答"}
    if addressed:
        return {"move": "接话", "why": "他在跟你说话"}
    if valence < -0.3 or mood in ("低落", "难受", "烦"):
        return {"move": "安慰", "why": "气氛低，先接住"}
    if group_mood == "轻松":
        return {"move": "打趣", "why": "气氛松，可以损一句"}
    if has_question:
        return {"move": "问一句", "why": "话题还开着，问具体的"}
    return {"move": "说说自己", "why": "没人点名，说点自己的实况"}
