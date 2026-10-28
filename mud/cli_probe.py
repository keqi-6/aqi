"""CLI 观测能力探针：只读命令，保存原始回显与解析结果。
不执行战斗/买卖/丢弃/使用等会改变世界的命令。
"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aqi.transport.mud import MudCLI
from aqi.body import parse as P

SAFE = [
    "look", "hp", "i", "score", "skills", "jq",
    "time", "date", "localmaps", "look hulu",
    "look ye guo", "help", "help drink", "help sleep",
]

def main():
    outdir = "/opt/qqbot/data/cli_capture"
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, time.strftime("%Y%m%d-%H%M%S") + ".jsonl")
    cli = MudCLI()
    rows = []
    try:
        cli.connect()
        for cmd in SAFE:
            raw = cli.send(cmd, timeout=12)
            row = {"cmd": cmd, "raw": raw}
            if cmd == "look":
                row["parsed"] = P.look(raw)
            elif cmd == "hp":
                row["parsed"] = P.hp(raw)
            elif cmd == "i":
                row["parsed"] = {"inventory": P.inventory(raw)}
            elif cmd == "score":
                row["parsed"] = {"money": P.money_flags(raw)}
            rows.append(row)
            with open(path, "a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
            print(f"{cmd:12s} raw={len(raw):4d} parsed={bool(row.get('parsed'))}")
    finally:
        try: cli.close()
        except Exception: pass
    print("saved:", path)
    # 能力汇总
    for r in rows:
        p = r.get("parsed") or {}
        if r["cmd"] == "look":
            print("look fields:", sorted(p.keys()), p)
        if r["cmd"] == "hp":
            print("hp fields:", sorted(p.keys()), p)
        if r["cmd"] == "i":
            print("inventory:", p)
        if r["cmd"] == "score":
            print("money:", p)

if __name__ == "__main__":
    main()
