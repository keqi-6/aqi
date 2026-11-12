"""语义理解层：格式用规则，含义交给模型。
只在"需要理解一段话"时调用：jq 提示、店货、NPC 回答。
返回结构化结果；失败就返回 None，由调用方决定是否退回规则解析。
"""
import json, re
from aqi.core import llmcfg

SPECS = {
    "jq": {
        "has_task": "bool",
        "task": "str，任务在做什么",
        "action": "str，能直接执行的命令，如 ask yahuan about 葫芦；没有就空",
        "target": "str，任务目标的人/物/地点",
        "finished": "bool，是否已可复命",
        "note": "str，一句解释",
        "goal": "str，用一句话说她要达成什么",
        "tags": "list[str]，能力标签：wash/dress/fight/follow/ask/give/buy/sleep/go",
    },
    "shop": {
        "items": [{"name": "中文名", "id": "英文id", "price": "价格原文"}],
    },
    "commitment": {
        "has": "bool，这句话里有没有答应/承诺",
        "what": "str，答应了什么",
        "to": "str，答应给谁",
        "when": "str，时间/条件，没有就空",
        "concrete": "bool，是否是具体的、未来要兑现的承诺；寒暄/道别/马上要做的动作不算",
    },
    "commit_done": {
        "done": "bool，证据是否足以说明这个承诺已经兑现",
        "why": "str，一句判断依据",
        "confidence": "float 0~1",
    },
    "world": {
        "world": "str，mud/qq/none，这句话主要属于哪个世界",
        "speech_act": "str，question/request/statement",
        "needs_game_action": "bool，是否在要求/询问别人做游戏动作，或让群友提供游戏内信息；自己叙述做过的不算",
        "target": "str，self/other/none，这句话的动作主体/被问的人",
        "reason": "str，一句判断依据",
    },
    "directions": {
        "target": "str，指引要去的地方",
        "steps": "list[{dir, landmark, to}]，按顺序的每一步；dir 是 north/south/east/west/up/down，landmark 是路标/特征，to 是预计到达房间名（不确定就空）",
        "confidence": "float 0~1，指引有多明确",
        "note": "str，一句说明",
    },
    "localmap": {
        "rooms": "list[str]，图上能认出的房间名",
        "edges": "list[{from, to, dir}]，图上真正相连的房间；dir 是 north/south/east/west/up/down",
    },
    "social": {
        "addressed_to_aqi": "bool，是否在对阿栖说",
        "sentiment": "float -1~1，对阿栖的态度",
        "intent": "str，闲聊/求助/关心/试探/玩笑/质问/告别",
        "about": "str，他在说的事",
        "knows": "list[str]，他明确知道的事实",
        "note": "str，一句转述",
    },
    "help": {
        "command": "str，命令名",
        "what": "str，这个命令做什么",
        "syntax": "str，用法，例如 learn <技能> from <师父>",
        "effect": "str，执行后会发生什么",
        "risk": "str，风险/限制，没有就空",
    },
    "place": {
        "water": {"known": "bool，只有【当前这间房本身】能补水才为 true：这里的溪/河/湖/井/泉/水缸，或这里的店能买酒/茶/汤喝；只是说附近、远处、隔壁、东南边有酒铺/药铺/河边，不算",
                  "how": "str，fill（能装水）/buy_drink（要买了喝）/drink（免费喝）/none",
                  "what": "str，具体是什么（溪水/酒/茶/井水）",
                  "needs_money": "bool，是否需要花钱",
                  "confidence": "float 0~1",
                  "evidence": "str，必须逐字引用描述【这间房】能补水的那一句；没有就空"},
        "food": {"known": "bool，只有【当前这间房】有吃的（这里的野果/饭菜/干粮/可捡可买）才为 true；说附近有不算",
                 "confidence": "float 0~1", "evidence": "str，必须逐字引用描述【这间房】的那一句"},
        "sleep": {"known": "bool，只有【当前这间房】有床/能睡（这里的客栈/厢房/床）才为 true；说附近有客栈不算",
                  "confidence": "float 0~1", "evidence": "str，必须逐字引用描述【这间房】的那一句"},
        "shop": {"known": "bool，只有【当前这间房】是做买卖的地方（店名/招牌/柜台/货架/老板在这里招呼顾客/能 list 或 buy）才为 true；只是说附近有店、住户、空屋都为 false",
                 "confidence": "float 0~1", "evidence": "str，必须逐字引用描述【这间房】是店的那一句",
                 "how": "str，buy（可以买）/list（只能看）/none",
                 "what": "str，卖什么", "needs_money": "bool"},
    },
    "npc": {
        "about": "str，对方在说什么事",
        "place": "str，提到的地点，必须是上下文中已知房间名之一，否则空",
        "direction": "str，提到的方向，north/south/east/west/up/down 等，否则空",
        "is_bed": "bool，是否在说能睡觉的地方",
        "is_shop": "bool，是否在说商店",
        "is_water": "bool，是否在说水源",
        "note": "str，一句转述",
    },
}

def _bool(v):
    if isinstance(v, bool): return v
    return str(v).strip().lower() in ("true", "1", "yes", "是", "有")

def _norm(kind, out):
    if not out: return None
    if kind == "jq":
        return {"has_task": _bool(out.get("has_task", False)),
                "task": str(out.get("task") or ""),
                "action": str(out.get("action") or "").strip(),
                "target": str(out.get("target") or ""),
                "finished": _bool(out.get("finished", False)),
                "note": str(out.get("note") or ""),
                "goal": str(out.get("goal") or ""),
                "tags": [str(x) for x in (out.get("tags") or [])][:6]}
    if kind == "shop":
        items = out.get("items")
        if not isinstance(items, list): return None
        return {"items": [x for x in items if isinstance(x, dict) and x.get("id")]}
    if kind == "help":
        return {"command": str(out.get("command") or ""), "what": str(out.get("what") or ""),
                "syntax": str(out.get("syntax") or ""), "effect": str(out.get("effect") or ""),
                "risk": str(out.get("risk") or "")}
    if kind == "commitment":
        return {"has": _bool(out.get("has", False)), "what": str(out.get("what") or ""),
                "to": str(out.get("to") or ""), "when": str(out.get("when") or ""),
                "concrete": _bool(out.get("concrete", True))}
    if kind == "commit_done":
        return {"done": _bool(out.get("done", False)), "why": str(out.get("why") or ""),
                "confidence": max(0.0, min(1.0, float(out.get("confidence") or 0)))}
    if kind == "world":
        w = str(out.get("world") or "none").lower()
        if w not in ("mud", "qq", "none"): w = "none"
        return {"world": w, "speech_act": str(out.get("speech_act") or "statement"),
                "needs_game_action": _bool(out.get("needs_game_action", False)),
                "target": str(out.get("target") or "none").lower(),
                "reason": str(out.get("reason") or "")}
    if kind == "directions":
        D = {"n":"north","s":"south","e":"east","w":"west","u":"up","d":"down"}
        steps = []
        for x in (out.get("steps") or []):
            if not isinstance(x, dict): continue
            d = D.get(str(x.get("dir") or "").strip().lower(), str(x.get("dir") or "").strip().lower())
            if d not in ("north","south","east","west","up","down"): continue
            steps.append({"dir": d, "landmark": str(x.get("landmark") or "")[:40],
                          "to": str(x.get("to") or "")[:40]})
        return {"target": str(out.get("target") or "")[:40], "steps": steps[:24],
                "confidence": max(0.0, min(1.0, float(out.get("confidence") or 0.5))),
                "note": str(out.get("note") or "")}
    if kind == "localmap":
        _clean = lambda x: re.sub(r"\d+$", "", str(x)).strip()
        rooms = [_clean(x)[:20] for x in (out.get("rooms") or []) if _clean(x)]
        edges = []
        D = {"n":"north","s":"south","e":"east","w":"west","u":"up","d":"down"}
        for e in (out.get("edges") or []):
            if not isinstance(e, dict): continue
            a, b = _clean(e.get("from") or ""), _clean(e.get("to") or "")
            d = str(e.get("dir") or "").strip().lower()
            d = D.get(d, d)
            if not a or not b or d not in ("north","south","east","west","up","down"): continue
            edges.append({"from": a[:20], "to": b[:20], "dir": d})
        return {"rooms": rooms, "edges": edges}
    if kind == "social":
        return {"addressed": _bool(out.get("addressed_to_aqi", False)),
                "sentiment": max(-1.0, min(1.0, float(out.get("sentiment") or 0))),
                "intent": str(out.get("intent") or "闲聊"), "about": str(out.get("about") or ""),
                "knows": [str(x)[:40] for x in (out.get("knows") or [])][:6],
                "note": str(out.get("note") or "")}
    if kind == "place":
        res = {}
        for _k in ("water", "food", "sleep", "shop"):
            _v = out.get(_k) or {}
            res[_k] = {"known": _bool(_v.get("known", False)),
                       "confidence": max(0.0, min(1.0, float(_v.get("confidence") or 0))),
                       "evidence": str(_v.get("evidence") or "")[:120],
                       "how": str(_v.get("how") or ""),
                       "what": str(_v.get("what") or "")[:40],
                       "needs_money": _bool(_v.get("needs_money", False))}
        return res
    if kind == "npc":
        return {"about": str(out.get("about") or ""), "place": str(out.get("place") or ""),
                "direction": str(out.get("direction") or ""), "is_bed": _bool(out.get("is_bed", False)),
                "is_shop": _bool(out.get("is_shop", False)), "is_water": _bool(out.get("is_water", False)),
                "note": str(out.get("note") or "")}
    return out

def _context(state, world):
    try:
        from aqi.world import map as _wmap
        m = _wmap.load()
        rooms = list((m.get("rooms") or {}).keys())[:40]
    except Exception:
        rooms = []
    return {"location": (state or {}).get("location"),
            "npcs": (state or {}).get("npcs") or [],
            "rooms": rooms,
            "inventory": (state or {}).get("inventory") or [],
            "drives": (world or {}).get("drives") or {}}

CACHE_TTL = 86400        # 24 小时：写入裁剪与读取校验必须用同一个数

def _cache_get(kind, raw):
    """命中要同时满足"有这条"和"没过期"。

    只按 hash 查表不看 ts 是不够的：_cache_put 的裁剪只在有写入时执行，
    一旦写入路径停下（例如换了 v 前缀、或某类回显不再出现），过期条目就
    永久留在盘上，parse() 会把它当成此刻的理解直接返回，跳过模型调用。
    生产 understand_cache.json 曾积到 503 条全部过期、最新一条停在 13 天前。
    """
    try:
        from aqi.core import runtime
        import hashlib, time
        h = hashlib.md5(("v8|" + kind + "|" + raw[:600]).encode("utf-8", "ignore")).hexdigest()[:16]
        d = runtime.load("understand_cache", {})
        v = d.get(h)
        if not isinstance(v, dict):
            return None
        # 没有 ts 的老格式条目无法证明新鲜，按过期处理
        if time.time() - float(v.get("ts", 0)) >= CACHE_TTL:
            return None
        return v
    except Exception:
        return None

def _cache_put(kind, raw, out):
    try:
        from aqi.core import runtime
        import hashlib, time
        h = hashlib.md5(("v8|" + kind + "|" + raw[:600]).encode("utf-8", "ignore")).hexdigest()[:16]
        d = runtime.load("understand_cache", {})
        d[h] = {"out": out, "ts": time.time()}
        d = {k: v for k, v in d.items() if time.time() - float(v.get("ts", 0)) < CACHE_TTL}
        runtime.save("understand_cache", d)
    except Exception:
        pass

def parse(kind, raw, state=None, world=None, timeout=15):
    raw = str(raw or "").strip()
    if not raw or kind not in SPECS: return None
    _c = _cache_get(kind, raw)
    if _c:
        # 兼容旧缓存：曾经把结果包在 {"out": ...} 里
        if isinstance(_c, dict) and "out" in _c:
            _c = _norm(kind, _c.get("out"))
            if _c: _cache_put(kind, raw, _c)
            return _c
        return _c
    try:
        if not llmcfg.creds(): return None
        spec = SPECS[kind]
        system = (
            "你是阿栖的感知层。只根据给定回显理解，不要补设定。"
            "只输出一个 JSON 对象，不要解释、不要代码块。字段：\n" + json.dumps(spec, ensure_ascii=False)
        )
        user = json.dumps({"回显": raw[:1500], "上下文": _context(state, world)}, ensure_ascii=False)
        _mx = 350
        if kind == "localmap":
            system += ("\n这是游戏画的 ASCII 地图。按字符行列位置和连接符（│─╱╲∧）判断相邻房间；"
                       "只输出 JSON：{\"rooms\":[\"房间名\"],\"edges\":[{\"from\":\"甲\",\"to\":\"乙\",\"dir\":\"east\"}]}。"
                       "dir 只能是 north/south/east/west/up/down；不要解释。")
            _mx = 900
        resp = llmcfg.ask_system(system, user, temp=0, max_tokens=_mx, module="understand", timeout=max(timeout, 25))
        i, j = resp.find("{"), resp.rfind("}")
        if i < 0 or j <= i: return None
        out = json.loads(resp[i:j+1])
        res = _norm(kind, out) if isinstance(out, dict) else None
        if res: _cache_put(kind, raw, res)
        return res
    except Exception:
        return None
