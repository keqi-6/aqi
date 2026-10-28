"""任务提示：jq 的输出本身就是任务，不再靠固定句式。
- 整段保留
- 抽出可执行动作（ask X about Y / 去某处 / 杀 X / 找 X）
- 只有明确写着"未接受任务"且没有别的内容，才算没任务
"""
import re

CMDS = [
    (re.compile(r"\bask\s+([A-Za-z][A-Za-z0-9_ ]{0,24}?)\s+about\s+([^\s，。；,;]+)", re.I), lambda m: f"ask {m.group(1)} about {m.group(2)}"),
    (re.compile(r"向\s*([^\s，。；]{1,12})\s*询问有关[“\"]([^”\"]+)[”\"]"), lambda m: None),
    (re.compile(r"(?:去|到)([\u4e00-\u9fa5A-Za-z0-9]{1,12})(?:看看|一趟|找他|找她|打听)"), lambda m: None),
]

def _action(text):
    t = str(text or "")
    m = re.search(r"\bask\s+([A-Za-z][A-Za-z0-9_ ]{0,24}?)\s+about\s+([^\s，。；,;]+)", t, re.I)
    if m: return f"ask {m.group(1)} about {m.group(2)}"
    # 游戏把可执行动作写在括号里，例如 (knock gate)
    m = re.search(r"\(([a-z][a-z ]{1,24})\)", t)
    if m: return m.group(1).strip()
    # follow a shu 这类可能出现在中文句子里
    m = re.search(r"(follow)\s+([a-z][a-z ]*?)(?=命令|[，,。；;]|$)", t, re.I)
    if m: return f"follow {m.group(2).strip()}"
    # 句子中间也可能有英文命令：尚武堂找武师比武，fight wushi
    m = re.search(r"\b(give|kill|fight|knock|enter|climb|go)\s+([a-z][a-z0-9 ]*)", t, re.I)
    if m: return (m.group(1) + " " + m.group(2).strip())[:40]
    # 英文命令前缀：give hulu to you kunyi / kill xxx / knock gate
    m = re.search(r"\b((?:give|kill|fight|buy|sell|get|fill|drink|eat|knock|enter|climb|go)\b[^，,。；;]*)", t, re.I)
    if m: return m.group(1).strip()
    m = re.search(r"(?:去|到)([\u4e00-\u9fa5A-Za-z0-9]{1,10})", t)
    if m and any(k in t for k in ("找", "打听", "看看", "一趟", "救", "送")): return None
    return None

def ask_topics(text):
    t = str(text or "")
    m = re.search(r"(?:依次打听|分别打听|打听)[，,、：:]?\s*(.+)", t)
    if not m: return []
    parts = re.split(r"[、，,；;\s]+", m.group(1))
    out = []
    for x in parts:
        x = x.strip()
        if not x or len(x) > 8: continue
        if any(k in x for k in ("【", "】", "QQ", "图片", "群", "：", ":")): continue
        if x not in out: out.append(x)
    return out[:8]

def parse(text):
    t = str(text or "")
    lines = [l.strip() for l in t.splitlines() if l.strip()]
    body = [l for l in lines if not l.startswith((">>>", ">"))]
    raw = " ".join(body)[:400]
    has = bool(raw) and not (raw.count("未接受任务") and len(raw) < 30)
    out = {"has_task": has, "finished": False, "name": "", "kind": "", "remaining": "",
           "raw": raw, "action": "", "topics": ask_topics(raw), "tags": [], "lines": body[:6]}
    if not has: return out
    # 完成/复命
    if "复命" in raw or "任务完成" in raw or "已经完成" in raw:
        out["finished"] = True
    # 可执行动作（目前最可靠的是 ask 形式）
    out["action"] = _action(raw) or ""
    _a = out["action"].lower()
    _tagmap = {"bath": "wash", "remove": "dress", "wear": "dress", "fight": "fight",
               "kill": "fight", "follow": "follow", "ask": "ask", "give": "give", "buy": "buy"}
    out["tags"] = [v for k, v in _tagmap.items() if _a.startswith(k)]
    # 名字：尽量从“有关X”或任务描述里取
    m = re.search(r"有关[“\"]([^”\"]+)[”\"]", raw)
    if m: out["name"] = m.group(1)
    if not out["name"]:
        m = re.search(r"『([^』]+)』", raw)
        if m: out["name"] = m.group(1)
    m = re.search(r"你还有([^来]+?)完成", raw)
    if m: out["remaining"] = m.group(1).strip()
    # 类型：只做粗分，不依赖它
    for k, w in (("送信", "送信"), ("杀", "杀"), ("找", "找"), ("问", "询问")):
        if w in raw: out["kind"] = k; break
    return out

def completed(prev, cur):
    """这一轮是不是刚把任务做完：前有任务、现在复命/完成。"""
    prev = prev or {}; cur = cur or {}
    if not (cur.get("finished") and prev.get("has_task") and not prev.get("finished")):
        return False
    a, b = str(prev.get("name") or ""), str(cur.get("name") or "")
    return (not a) or (not b) or a == b

if __name__ == "__main__":
    for s in ["ask yahuan about 葫芦，向丫鬟询问有关“葫芦”的事情",
              "未接受任务。",
              "你的任务是杀了『野狗』。", "你已经杀了『野狗』,赶快回去复命吧。"]:
        print(s, "->", parse(s))
