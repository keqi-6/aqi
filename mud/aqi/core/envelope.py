"""出站 envelope：一个心智的每条输出都带目标/类型/可见性。

TAG2 只定义合约与校验；真正路由在 ROUTE1。
纯文本 fallback 到当前频道，但 confidence 低，便于上层决定是否重问。
"""
import json
import re
from dataclasses import dataclass, field

TARGETS = {"mud", "qq:group", "qq:private", "inner"}
KINDS = {"action", "say", "reply", "thought"}
VISIBILITIES = {"public", "private"}


@dataclass
class Envelope:
    target: str = "qq:group"
    kind: str = "reply"
    text: str = ""
    responds_to: list = field(default_factory=list)
    commitment: str = ""
    visibility: str = "public"
    confidence: float = 0.3


def _norm_target(x):
    s = str(x or "").strip().lower()
    return {"group": "qq:group", "private": "qq:private",
            "qq": "qq:group", "game": "mud"}.get(s, s)


def _as_list(x):
    if x is None:
        return []
    if isinstance(x, (list, tuple, set)):
        return [str(i) for i in x if str(i)]
    return [str(x)]


def parse(raw, default_target="qq:group", default_visibility="public"):
    """JSON envelope 或纯文本 fallback；不靠语义猜 target。"""
    d = raw if isinstance(raw, dict) else None
    if d is None:
        s = str(raw or "").strip()
        s = re.sub(r"^```(?:json)?\s*|\s*```$", "", s, flags=re.I).strip()
        try:
            j = json.loads(s)
            if isinstance(j, dict):
                d = j
        except Exception:
            d = None
    if d is None:
        return Envelope(target=_norm_target(default_target), kind="reply",
                        text=str(raw or ""), visibility=default_visibility,
                        confidence=0.3)

    target = _norm_target(d.get("target") or default_target)
    kind = str(d.get("kind") or "reply").strip().lower()
    visibility = str(d.get("visibility") or
                     ("private" if target == "qq:private" else default_visibility)).strip().lower()
    try:
        conf = float(d.get("confidence", 0.5))
    except Exception:
        conf = 0.5
    conf = max(0.0, min(1.0, conf))
    return Envelope(target=target, kind=kind, text=str(d.get("text") or ""),
                    responds_to=_as_list(d.get("responds_to")),
                    commitment=str(d.get("commitment") or ""),
                    visibility=visibility, confidence=conf)


def validate(env, allowed=None, private_refs=()):
    """返回错误列表；空列表=可路由。只做结构/隐私校验，不改写内容。"""
    errs = []
    if not isinstance(env, Envelope):
        return ["not_envelope"]
    if env.target not in TARGETS:
        errs.append(f"bad_target:{env.target}")
    if allowed is not None and env.target not in set(allowed):
        errs.append(f"target_not_allowed:{env.target}")
    if env.kind not in KINDS:
        errs.append(f"bad_kind:{env.kind}")
    if env.visibility not in VISIBILITIES:
        errs.append(f"bad_visibility:{env.visibility}")
    if not str(env.text or "").strip():
        errs.append("empty_text")
    if env.target == "qq:group" and env.visibility == "private":
        errs.append("private_visibility_on_group")
    if env.kind == "action" and env.target != "mud":
        errs.append("action_outside_mud")
    if env.kind == "reply" and env.target == "mud":
        errs.append("reply_on_mud")
    if env.target.startswith("qq") and env.kind == "action":
        errs.append("qq_action")
    if env.target == "qq:group" and set(env.responds_to) & set(private_refs or ()):
        errs.append("private_ref_to_group")
    if not (0.0 <= float(env.confidence) <= 1.0):
        errs.append("bad_confidence")
    return errs
