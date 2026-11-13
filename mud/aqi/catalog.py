"""命令目录：`commands_names.txt` 是真正的命令表。

注意：`help cmds` 是“帮助主题目录”（161 个主题），不是命令表；
不能把主题当命令。命令目录只从 `commands_names.txt` 读，缺失才回退。
"""
import os
import re

MUD = os.environ.get("AQI_MUD") or os.path.join(os.environ.get("AQI_ROOT", "/opt/qqbot"), "mud")
NAMES = os.path.join(MUD, "commands_names.txt")
EXTRA = {"localmaps", "hpbrief"}  # 真机实测存在、commands_names.txt 未列

# 自动探针只跑这些只读命令；其它命令必须由她/LLM 明确选择
READONLY = {
    "look", "lookin", "hp", "hpbrief", "i", "inventory", "score", "sc",
    "skills", "jq", "quest", "time", "date", "localmaps", "maphere", "map",
    "help", "who", "top", "mudage", "uptime", "version", "id", "finger",
    "news", "paihang", "mudlist", "locate", "nick", "title", "describe",
    "check",
}

DANGER = {
    "quit", "suicide", "drop", "give", "sell", "steal", "kill", "killall",
    "fight", "hit", "hitall", "slaughter", "sos", "destroy", "estell",
    "paimai", "passwd", "put", "remove", "wear", "wield", "unwield",
    "team", "follow", "open", "close", "save",
}


def load_text(path=None):
    try:
        return open(path or NAMES, encoding="utf-8").read()
    except Exception:
        return ""


def sections(text=None):
    """返回 {分类: [命令...]}。命令可能和分类头在同一行。"""
    out = {}
    cur = "misc"
    for line in (text if text is not None else load_text()).splitlines():
        m = re.match(r"【([^】]+)】(.*)", line.strip())
        if m:
            cur = m.group(1).strip()
            out.setdefault(cur, [])
            toks = re.findall(r"[a-z][a-z0-9_]+", m.group(2).lower())
            out[cur].extend(toks)
            continue
        if not line.strip():
            continue
        toks = re.findall(r"[a-z][a-z0-9_]+", line.lower())
        if toks:
            out.setdefault(cur, []).extend(toks)
    # 去重保序
    for k in list(out):
        seen, arr = set(), []
        for x in out[k]:
            if x not in seen:
                seen.add(x); arr.append(x)
        out[k] = arr
    return out


def all_commands(text=None):
    return {x for arr in sections(text).values() for x in arr} | EXTRA


def readonly_commands(text=None):
    return all_commands(text) & READONLY


def is_readonly(cmd):
    s = str(cmd or "").strip()
    return bool(s) and s.split()[0].lower() in READONLY


def is_dangerous(cmd):
    s = str(cmd or "").strip()
    return bool(s) and s.split()[0].lower() in DANGER
