"""QQ 资料只读投影：从 card/常驻状态给出建议，不写账号。"""

STATUS = {"online": "在线", "partial": "离开", "offline": "隐身"}


def desired(card=None, presence=None):
    card = card or {}
    presence = presence or {}
    chapter = str(card.get("chapter") or "").strip()
    trait = ((card.get("grown") or {}).get("traits") or [])
    signature = ("在" + chapter) if chapter else ("；".join(trait[-1:]) or "江湖里讨生活")
    return {"nickname": "阿栖", "signature": signature[:40],
            "status": STATUS.get(presence.get("state"), "在线")}


def diff(current, want):
    cur = current or {}
    out = []
    for k in ("nickname", "signature", "status"):
        if str(cur.get(k) or "") != str(want.get(k) or ""):
            out.append(f"{k}: {cur.get(k)!r} -> {want.get(k)!r}")
    return out
