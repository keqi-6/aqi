"""动作/help 学习：只写可判定的动作；未知成败不写失败。

- `known=False` 的 ActionResult（移动没 look、语义问话、观察命令）直接跳过。
- help 原文存进 actions 的「游戏说明」，供决策上下文检索。
"""
from aqi.memory import actions as _actions


def record_action(result, raw=None):
    if not getattr(result, "known", False):
        return None
    return _actions.note(str(getattr(result, "cmd", "") or ""),
                         bool(getattr(result, "ok", False)),
                         raw if raw is not None else str(getattr(result, "raw", "") or ""),
                         getattr(result, "changes", None) or {})


def record_help(cmd, raw):
    text = str(raw or "").strip()
    if len(text) < 10:
        return None
    c = str(cmd or "").strip()
    topic = c[5:].strip() if c.lower().startswith("help ") else "help"
    return _actions.learn_help(topic, text)


def known_summary(n=5):
    try:
        return _actions.brief(n)
    except Exception:
        return ""
