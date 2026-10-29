"""捕获层：把会话日志切成"每条命令一段"。
边界就是 session.py 写的 `>>> 命令` 标记，每段只属于那条命令。
不碰基础设施，纯读取、纯函数。
"""
import os, re

LOG = os.environ.get("AQI_MUD_LOG") or "/tmp/mud_session.log"
SEG = re.compile(r"^>>> (.+)$", re.M)
ANSI = re.compile(r"\x1b\[[0-9;]*[a-zA-Z]|\x1b\[[0-9]*z|<[^>]+>")

def clean(t: str) -> str:
    return ANSI.sub("", t or "")

def segments(path: str = LOG, tail_chars: int = 20000):
    """返回 [(cmd, raw)]，按时间顺序。只读日志尾部，避免大文件全量扫描。"""
    try:
        size = os.path.getsize(path)
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            f.seek(max(0, size - tail_chars))
            text = f.read()
    except FileNotFoundError:
        return []
    marks = list(SEG.finditer(text))
    out = []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        out.append((m.group(1).strip(), clean(text[m.end():end])))
    return out

def last(path: str = LOG):
    segs = segments(path)
    return segs[-1] if segs else (None, "")

def for_cmd(cmd: str, path: str = LOG, within: int = 6):
    """最近一次该命令的输出段（用于拿"上一条 look 的结果"）。"""
    segs = [s for c, s in segments(path) if c.lower() == cmd.lower()]
    return segs[-1] if segs else ""

if __name__ == "__main__":
    segs = segments()
    print("段数:", len(segs))
    for c, r in segs[-3:]:
        print(f"[{c}] {r.strip()[:80]!r}")
