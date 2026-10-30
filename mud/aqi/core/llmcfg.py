"""模型调用的唯一入口：配置、重试、计费都在这里。
任何模块要调模型，只准走 chat()——否则预算统计会漏。
"""
import json, time, urllib.request

CFG_PATH = "/opt/astrbot/data/cmd_config.json"
USAGE = "/tmp/token_usage.jsonl"
_cache = {"cfg": None, "ts": 0}

def creds():
    """懒加载配置；AstrBot 还没起来时返回 None，调用方自行降级。"""
    now = time.time()
    if _cache["cfg"] and now - _cache["ts"] < 300:
        return _cache["cfg"]
    try:
        cfg = json.load(open(CFG_PATH, encoding="utf-8-sig"))
        src = {x["id"]: x for x in cfg["provider_sources"]}["deepseek_source"]
        key = src["key"][0] if isinstance(src["key"], list) else src["key"]
        api = (src.get("api_base") or "https://api.deepseek.com/v1").rstrip("/") + "/chat/completions"
        _cache["cfg"] = {"key": key, "api": api}; _cache["ts"] = now
        return _cache["cfg"]
    except Exception:
        return None

def log_usage(module, usage, side="game"):
    """记账一行。side=game（MUD 身体）| chat（QQ 侧），决定它占哪份预算。"""
    try:
        rec = {"t": time.strftime("%m-%d %H:%M"), "mod": module, "side": str(side or "game"),
               "in": (usage or {}).get("prompt_tokens", 0),
               "out": (usage or {}).get("completion_tokens", 0),
               "hit": (usage or {}).get("prompt_cache_hit_tokens") or 0}
        with open(USAGE, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
    except Exception:
        pass

def chat(messages, temp=0.3, max_tokens=500, module="llm", model="deepseek-chat",
         timeout=60, retries=3, side="game"):
    """统一调用。返回文本；失败抛最后一次异常。"""
    c = creds()
    if not c:
        raise RuntimeError("模型配置不可用（AstrBot 未启动？）")
    body = json.dumps({"model": model, "messages": messages,
                       "temperature": temp, "max_tokens": max_tokens}).encode()
    last = None
    for i in range(retries):
        try:
            req = urllib.request.Request(c["api"], data=body,
                headers={"Content-Type": "application/json", "Authorization": "Bearer " + c["key"]})
            r = json.load(urllib.request.urlopen(req, timeout=timeout))
            log_usage(module, r.get("usage") or {}, side=side)
            return r["choices"][0]["message"]["content"].strip()
        except Exception as e:
            last = e; time.sleep(2 + i * 2)
    raise last

def ask_system(system, user, **kw):
    return chat([{"role": "system", "content": system},
                 {"role": "user", "content": user}], **kw)

if __name__ == "__main__":
    print("配置可用:", bool(creds()))
