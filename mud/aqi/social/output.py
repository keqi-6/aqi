"""QQ 输出契约：所有主动/被动发言最终都经过这里。

- 群聊最多 3 段、无空行（宿主分段不可靠）
- 私聊不压段数（用户明确不限）
- 单句末尾的句号去掉；多句保留
"""
from aqi.social import humanize


def prepare(text, group=False):
    t = str(text or "").strip()
    if not t:
        return ""
    if t.endswith("。") and "。" not in t[:-1]:
        t = t[:-1]
    return humanize.shape(t, 3 if group else 0)
