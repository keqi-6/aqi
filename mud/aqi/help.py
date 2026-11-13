"""解析游戏 help 输出：主题、命令目录。"""
import re

def topics(raw):
    return sorted(set(re.findall(r"(?m)^\s*([a-z][a-z0-9_-]{2,})\s*[：:]", str(raw or ""))))

def commands(raw):
    """从 help cmds 抽命令词；按帮助页出现的分类粗分。"""
    t = str(raw or "")
    out = {}
    section = "misc"
    for line in t.splitlines():
        s = line.strip()
        if s.endswith("命令：") or s in ("标准命令", "玩家命令", "功夫相关"):
            section = s.rstrip("：")
        # 逗号分隔的命令行
        if re.search(r"[a-z_]{3,}", s) and ("，" in s or "," in s):
            toks = re.findall(r"\b[a-z][a-z0-9_]{1,}\b", s)
            if toks:
                out.setdefault(section, [])
                for x in toks:
                    if len(x) >= 2 and x not in out[section]:
                        out[section].append(x)
    return out

def clean(raw):
    return re.sub(r"==\s*未完继续[^=]*==", "", str(raw or "")).strip()
