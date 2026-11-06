"""模型调用的唯一入口：配置、重试、计费都在这里。
任何模块要调模型，只准走 chat()——否则预算统计会漏。
"""
import json, os, time, urllib.request
from urllib.parse import urlsplit
from aqi.core.paths import MODEL_CONFIG, TOKEN_USAGE, INSTANCE
from aqi.core import presence

CFG_PATH = MODEL_CONFIG
USAGE = TOKEN_USAGE

def creds():
    """每次读取实例配置；兼容旧 AstrBot 格式，不缓存失效凭据。"""
    try:
        with open(CFG_PATH, encoding="utf-8-sig") as f:
            cfg = json.load(f)
        if cfg.get("enabled", True) is not True:
            return None
        if "provider_sources" in cfg:
            source = cfg.get("provider_id", "deepseek_source")
            src = {x["id"]: x for x in cfg["provider_sources"]}[source]
            key = src["key"][0] if isinstance(src["key"], list) else src["key"]
            base = src.get("api_base") or "https://api.deepseek.com/v1"
            model = cfg.get("model", "deepseek-chat")
        else:
            source = cfg.get("provider", "chat_completions")
            if source != "chat_completions":
                return None
            key = (os.environ.get(cfg["api_key_env"], "") if cfg.get("api_key_env")
                   else cfg.get("api_key", ""))
            base = cfg["api_base"]
            model = cfg["model"]
        if not isinstance(key, str) or not key.strip():
            return None
        url = urlsplit(base)
        if (url.scheme not in ("http", "https") or not url.hostname
                or url.username or url.password or url.query or url.fragment):
            return None
        if url.scheme == "http" and url.hostname not in ("localhost", "127.0.0.1", "::1"):
            return None
        deep = cfg.get("deep_model") or model
        if any(not isinstance(m, str) or not m.strip() for m in (model, deep)):
            return None
        api = base.rstrip("/")
        if not api.endswith("/chat/completions"):
            api += "/chat/completions"
        return {"key": key, "api": api, "model": model, "deep_model": deep,
                "provider": source, "pricing": cfg.get("pricing", {}),
                "budget": cfg.get("budget", {})}
    except Exception:
        return None

def log_usage(module, usage, side="game", model=None, provider=None):
    """记账一行。side=game（MUD 身体）| chat（QQ 侧），决定它占哪份预算。"""
    try:
        rec = {"t": time.strftime("%m-%d %H:%M"), "mod": module, "side": str(side or "game"),
               "in": (usage or {}).get("prompt_tokens", 0),
               "out": (usage or {}).get("completion_tokens", 0),
               "hit": (usage or {}).get("prompt_cache_hit_tokens") or 0}
        if model is not None:
            rec["model"] = model
        if provider is not None:
            rec["provider"] = provider
        os.makedirs(os.path.dirname(USAGE), exist_ok=True)
        with open(USAGE, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
    except Exception:
        pass

@presence.model_boundary
def chat(messages, temp=0.3, max_tokens=500, module="llm", model=None,
         timeout=60, retries=3, side="game", profile="default", purpose="normal"):
    """统一调用。返回文本；失败抛最后一次异常。"""
    if INSTANCE and side == "chat":
        raise RuntimeError("新角色实例不启用 QQ 模型调用")
    if profile not in ("default", "deep"):
        raise ValueError("未知模型 profile")
    if not isinstance(retries, int) or retries < 1:
        raise ValueError("retries 必须至少为 1")
    c = creds()
    if not c:
        raise RuntimeError("模型配置不可用: " + CFG_PATH)
    model = model if model is not None else c["deep_model" if profile == "deep" else "model"]
    if not isinstance(model, str) or not model.strip():
        raise ValueError("model 不可为空")
    body = json.dumps({"model": model, "messages": messages,
                       "temperature": temp, "max_tokens": max_tokens}).encode()
    last = None
    if INSTANCE:
        import budget as accounting
    for i in range(retries):
        # Commit the reservation before even opening the network connection.
        # Each retry is a different potentially billable request.
        reservation = (accounting.reserve(c, model, module, max_tokens, purpose)
                       if INSTANCE else None)
        try:
            req = urllib.request.Request(c["api"], data=body,
                headers={"Content-Type": "application/json", "Authorization": "Bearer " + c["key"]})
            with urllib.request.urlopen(req, timeout=timeout) as response:
                r = json.load(response)
            if reservation:
                accounting.settle(reservation, r.get("usage"))
            log_usage(module, r.get("usage") or {}, side=side,
                      model=model, provider=c["provider"])
            content = r["choices"][0]["message"]["content"]
            if not isinstance(content, str) or not content.strip():
                raise ValueError("模型未返回有效文本")
            return content.strip()
        except Exception as e:
            if reservation:
                # A settlement error must never become an unmetered retry.
                if isinstance(e, accounting.BudgetError):
                    raise
                accounting.mark_unknown(reservation, type(e).__name__)
            last = e
            if i + 1 < retries:
                time.sleep(2 + i * 2)
    raise last

def ask_system(system, user, **kw):
    return chat([{"role": "system", "content": system},
                 {"role": "user", "content": user}], **kw)

if __name__ == "__main__":
    print("配置可用:", bool(creds()))
