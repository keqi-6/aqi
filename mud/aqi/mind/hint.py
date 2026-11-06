"""从 jq 回显里只取任务指令，不把房间描述当任务。"""
import re

DROP = ("【北侠QQ群】", "【闲聊】", "【图片", "【表情", "【动画表情",
        "明显的出口", "这里明显的出口", "你可以看看", "你可以用jobquery", "jobquery",
        "※", "｜", "|", "你走进", "这里明显", "兵器架", "八仙桌", "梅花桩")

def query_text(raw):
    """复用原read_jq展示过滤；来源验证也从持久化raw走同一入口。"""
    if any(k in raw for k in ("请输入密码", "英文名字", "Input 1 for GBK", "编码已改为")):
        return ""
    keep = []
    for line in raw.splitlines():
        text = line.strip()
        if not text or text.startswith((">>>", ">")):
            continue
        if any(k in text for k in ("【北侠QQ群】", "【闲聊】", "【图片", "【表情", "【动画表情")):
            continue
        keep.append(text)
    return clean("\n".join(keep)) if keep else ""


def clean(raw):
    lines = [l.strip() for l in str(raw or "").splitlines() if l.strip()]
    out = []
    for l in lines:
        if l.startswith((">>>", ">")): continue
        if any(k in l for k in DROP): continue
        # 纯物品/NPC 行：以数量或英文名结尾
        if re.match(r"^[一二三四五六七八九十百两0-9]+[枚个把件张]", l): continue
        out.append(l)
    if not out: return ""
    # 任务通常最后一行；若最后一行太短/是提示，往前找
    for l in reversed(out):
        if len(l) >= 4 and not l.startswith(("你", "他", "她")) or "回到" in l or "去" in l or "ask" in l.lower() or "follow" in l.lower():
            return l[:400]
    return out[-1][:400]
