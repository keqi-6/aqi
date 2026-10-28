"""ask 协议：先发现话题，再问；回答分类，不把噪声/未知当信息。

只做“信息动作”的协议层：目标校验、ask all 发现、5 秒节流、
回答提取/分类、按 NPC/topic 存经验。不直接改 loop。
"""
import re
import time

COOLDOWN = 5.0
SPECIAL = {"here", "name", "rumors", "all", "猪头", "家门不幸", "修理"}
DUNNO = (
    "没听说过", "从没听说过", "问别人", "不知道", "不清楚", "无可奉告",
    "没有印象", "正忙着", "不感兴趣", "对不起", "啥也不知道",
    "听不懂人话", "耸了耸肩", "睁大眼睛望着", "摇摇头", "不耐烦",
    "你问的事我实在没有印象",
)
TOO_FAST = "你说话太快"
ABSENT = ("这里没有这个人", "没有这个人", "此人不在")
INFO_CLUES = (
    "clamber", "leap", "fill", "drink", "eat", "ask ", "look ", "go ",
    "give", "kill", "buy", "sell", "sleep", "bai ", "follow",
    "票号", "客栈", "水源", "树林", "尚武堂", "药铺", "柳秀",
    "東", "东", "南", "西", "北", "north", "south", "east", "west",
    "需要", "只有", "先", "再", "才能", "要",
)


def parse_command(cmd):
    m = re.match(r"^ask\s+(.+?)\s+about\s+(.+)$", str(cmd or "").strip(), re.I)
    if not m:
        return None
    npc, topic = m.group(1).strip(), m.group(2).strip()
    if not npc or not topic:
        return None
    return {"npc": npc, "topic": topic, "all": topic.lower() == "all"}


def _clean(raw):
    out = []
    for l in str(raw or "").splitlines():
        t = l.strip()
        if not t or t.startswith(">"):
            continue
        if t.startswith("【") or any(k in t for k in ("【谣言】", "【北侠QQ群】", "【闲聊】")):
            continue
        if t.startswith(("你向", "你问", "你对着", "你朝")):
            continue
        out.append(t)
    return out


def parse_all(raw):
    lines = _clean(raw)
    start = None
    for i, l in enumerate(lines):
        if "你可以向我打听" in l or "可以向我打听以下" in l:
            start = i
            break
    if start is None:
        return []
    out = []
    for l in lines[start + 1:]:
        for x in re.split(r"[、，,\s]+", l):
            x = x.strip().strip("：:。")
            if x and x not in out and x not in ("内容", "以下"):
                out.append(x)
    return out


def _answer_lines(raw):
    return _clean(raw)


def extract_answer(raw):
    lines = _answer_lines(raw)
    keep = []
    for l in lines:
        if any(k in l for k in ("说道", "说道：", "道：", "道「", "问道", "看了看",
                                "摇摇头", "耸了耸肩", "抱拳", "睁大眼睛", "不耐烦",
                                "说道:「", "说道：『")):
            keep.append(l)
        elif "你可以向我打听" in l:
            keep.append(l)
    return "\n".join(keep).strip()


def classify(cmd, raw, topics=None):
    text = str(raw or "")
    p = parse_command(cmd) or {}
    topic = str(p.get("topic") or "")
    topics = list(topics or [])

    if not p:
        return {"status": "invalid", "answer": "", "topics": []}
    if any(k in text for k in ABSENT):
        return {"status": "absent", "answer": "", "topics": []}
    if TOO_FAST in text:
        return {"status": "too_fast", "answer": "", "topics": []}
    if "你可以向我打听" in text:
        ts = parse_all(text)
        return {"status": "all_list", "answer": text.strip(), "topics": ts}
    if any(k in text for k in DUNNO):
        return {"status": "no_info", "answer": extract_answer(text), "topics": []}

    ans = extract_answer(text)
    if not ans:
        return {"status": "unknown", "answer": "", "topics": []}
    if topic in ("here", "name"):
        return {"status": "valid_trivial", "answer": ans, "topics": []}
    if topic in ("葫芦", "闯荡江湖") and not any(k in ans for k in INFO_CLUES):
        return {"status": "state_mismatch", "answer": ans, "topics": []}
    if any(k in ans for k in ("没有", "从未", "没见", "不在", "其他城市", "别的")):
        return {"status": "valid_negative", "answer": ans, "topics": []}
    if len(ans) >= 6 and any(k in ans for k in INFO_CLUES):
        return {"status": "valid_info", "answer": ans, "topics": []}
    if topic in topics:
        return {"status": "weak_answer", "answer": ans, "topics": []}
    return {"status": "valid_trivial" if len(ans) < 20 else "weak_answer",
            "answer": ans, "topics": []}


def target_in_state(state, npc):
    want = str(npc or "").strip().lower()
    if not want:
        return False
    for x in (state or {}).get("npcs") or []:
        if str(x).strip().lower() == want:
            return True
    return False


def should_wait(last_ts, now=None):
    if not last_ts:
        return 0.0
    now = time.time() if now is None else float(now)
    return max(0.0, COOLDOWN - (now - float(last_ts)))


def _send(send, cmd):
    try:
        return send(cmd, timeout=20)
    except Exception as e:
        return {"error": f"{type(e).__name__}: {e}", "raw": ""}


def _record(world, npc, topic, res, raw):
    key = str(npc)
    topics = list(res.get("topics") or [])
    if topics:
        world.setdefault("npc_topics", {})
        world["npc_topics"][key] = {"topics": topics,
                                    "quest": str((world or {}).get("jq_hint") or ""),
                                    "at": time.time()}
    att = world.setdefault("npc_ask_attempts", {}).setdefault(key, {})
    att[topic] = {"status": res.get("status"), "listed": res.get("listed"),
                  "raw": str(raw or "")[-800:],
                  "answer": str(res.get("answer") or "")[:500], "at": time.time()}


def run(cmd, state, world, send, sleep=None, now=None):
    """执行一次 ask；不替 LLM 决定 topic 是否“允许”。

    动作层只负责节流、执行、分类、记录；topic 列表/问过结果/代价由
    ContextPack 交给 LLM，让她自己判断值不值得试。
    """
    p = parse_command(cmd)
    if not p:
        return {"status": "invalid", "cmd": cmd}
    npc, topic = p["npc"], p["topic"]
    sleep = sleep or time.sleep
    last = float(world.get("ask_last_at") or 0)
    wait = should_wait(last, now)
    if wait > 0:
        sleep(wait)
    world["ask_last_at"] = time.time() if now is None else now

    topics = ((world.get("npc_topics") or {}).get(npc) or {}).get("topics")
    r = _send(send, cmd)
    raw = str(r.get("raw") or "")
    res = classify(cmd, raw, topics=topics)
    res.update({"cmd": cmd, "npc": npc, "topic": topic,
                "listed": (topic == "all" or topic in (topics or []))})
    _record(world, npc, topic, res, raw)
    return res
