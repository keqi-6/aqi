"""风格锚点：从她自己说过的话里取 2-3 条，作为她"说话的样子"。"""
import re

def recent_own(n=3):
    try:
        import bus
        outs = [m for m in bus.recent(7 * 86400, "qq")
                if m.get("kind") == "out" and m.get("visibility") != "private"]
        texts = [(str(m.get("text") or "").strip().splitlines() or [""])[0][:40] for m in outs]
        # 去掉 @、太长、纯表情的
        texts = [t for t in texts if 2 <= len(t) <= 60 and not t.startswith("@") and "[" not in t]
        out = []
        for t in reversed(texts):
            if re.search(r"[。？！?!…]$", t) is None and t not in out:
                out.append(t)
            if len(out) >= n: break
        return out[:n]
    except Exception:
        return []

def block(n=3):
    ex = recent_own(n)
    if ex:
        return "；".join(f"「{x}」" for x in ex)
    try:
        from aqi.mind import card
        return card.examples()
    except Exception:
        return ""
