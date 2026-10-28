"""受控机制实验：CLI raw 记录；默认只读，--actions 才试 fill/drink/sleep。"""
import argparse, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from aqi2.transport import MudCLI
from aqi2.observe import parse

OBSERVE = ["look", "hpbrief", "hp", "i", "score", "jq", "time", "look Hulu", "look Ye guo"]
ACTIONS = ["fill Hulu", "drink Hulu", "sleep"]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--actions", action="store_true")
    ap.add_argument("--gap", type=float, default=2.0)
    args = ap.parse_args()
    outdir = "/opt/qqbot/data/mechanics"; os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, time.strftime("%Y%m%d-%H%M%S") + ".jsonl")
    cli = MudCLI(); rows = []
    try:
        cli.connect()
        for cmd in OBSERVE + (ACTIONS if args.actions else []):
            raw = cli.send(cmd, timeout=15)
            o = parse(cmd, raw)
            rows.append({"cmd": cmd, "raw": raw, "parsed": o.to_dict().get("parsed")})
            with open(path, "a", encoding="utf-8") as f:
                f.write(json.dumps(rows[-1], ensure_ascii=False) + "\n")
            print(f"{cmd:12s} raw={len(raw):4d} parsed={o.parsed}")
            time.sleep(args.gap)
    finally:
        try: cli.close()
        except Exception: pass
    print("saved:", path)

if __name__ == "__main__":
    main()
