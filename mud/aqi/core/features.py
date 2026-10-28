"""功能清单：只读 AstrBot 配置/插件目录，报告静默关闭与部署漂移。

不修改配置、不 reload；check() 只返回问题。
"""
import hashlib
import json
import os

LINXI = "/opt/astrbot/data/config/linxi_config.json"
CMD = "/opt/astrbot/data/cmd_config.json"
PLUGINS = "/opt/astrbot/data/plugins"
REPO = "/opt/qqbot/plugins/astrbot_plugin_persona_live/main.py"
HOST = "/opt/astrbot/data/plugins/astrbot_plugin_persona_live/main.py"


def _md5(path):
    try:
        return hashlib.md5(open(path, "rb").read()).hexdigest()
    except Exception:
        return ""


def inventory(linxi_path=LINXI, cmd_path=CMD, plugins_dir=PLUGINS,
              repo_path=REPO, host_path=HOST):
    try:
        basic = (json.load(open(linxi_path, encoding="utf-8-sig")).get("basic") or {})
    except Exception:
        basic = {}
    try:
        plugin_set = json.load(open(cmd_path, encoding="utf-8-sig")).get("plugin_set") or []
    except Exception:
        plugin_set = []
    try:
        plugins = sorted(os.listdir(plugins_dir))
    except Exception:
        plugins = []
    names = [p.lower() for p in plugins]
    return {
        "probability_wakeup": basic.get("probability_wakeup"),
        "private_chat": basic.get("enable_private_chat"),
        "plugin_set": plugin_set,
        "persona_live": any("persona_live" in p for p in names),
        "angelheart": any("angelheart" in p or "angel_heart" in p for p in names),
        "livingmemory": any("livingmemory" in p or "living_memory" in p for p in names),
        "repo_md5": _md5(repo_path), "host_md5": _md5(host_path),
        "host_sync": bool(_md5(repo_path) and _md5(repo_path) == _md5(host_path)),
        "plugins": plugins,
    }


def check(linxi_path=LINXI, cmd_path=CMD, plugins_dir=PLUGINS,
          repo_path=REPO, host_path=HOST):
    inv = inventory(linxi_path, cmd_path, plugins_dir, repo_path, host_path)
    issues = []
    if inv["probability_wakeup"] is not True:
        issues.append("probability_wakeup is not true")
    if not inv["persona_live"]:
        issues.append("persona_live plugin missing")
    if not inv["host_sync"]:
        issues.append("host persona_live differs from repo")
    if inv["angelheart"]:
        issues.append("angelheart present (expected disabled/absent)")
    if inv["livingmemory"]:
        issues.append("livingmemory present (expected disabled/absent)")
    return issues


if __name__ == "__main__":
    import sys
    inv = inventory()
    print(json.dumps(inv, ensure_ascii=False, indent=1))
    bad = check()
    for x in bad:
        print("ISSUE:", x)
    sys.exit(1 if bad else 0)
