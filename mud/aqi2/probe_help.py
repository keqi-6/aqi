"""抓取游戏 help 体系，支持分页。"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from aqi2.transport import MudCLI

CMDS = ["help list", "help cmds", "help userlife", "help tasks", "help kungfu", "help maps", "help mimi", "help menpai"]

def page(cli, cmd, limit=12):
    raw = cli.send(cmd, timeout=20)
    for _ in range(limit):
        if "未完继续" not in raw and "下一页" not in raw:
            break
        try:
            cli._send_raw("")
            chunk = cli.read_until(lambda b: ">" in b or "未完继续" in b or "下一页" in b, 6)
            raw += chunk
        except Exception:
            break
    return raw

def main():
    outdir = "/opt/qqbot/data/mechanics"; os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, time.strftime("%Y%m%d-%H%M%S") + "-help.jsonl")
    cli = MudCLI()
    try:
        cli.connect()
        for c in CMDS:
            raw = page(cli, c)
            with open(path, "a", encoding="utf-8") as f:
                f.write(json.dumps({"cmd": c, "raw": raw}, ensure_ascii=False) + "\n")
            print(f"{c:12s} raw={len(raw):5d} pages={raw.count('未完继续')+1} head={(raw or '').strip()[:100]!r}")
            time.sleep(1)
    finally:
        try: cli.close()
        except Exception: pass
    print("saved", path)

if __name__ == "__main__": main()
