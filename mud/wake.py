"""事件唤醒：外界事件（QQ 消息 / 游戏内 tell）请求她提前醒来一轮。

- 单循环 daemon 每 20 秒检查一次；不新增进程/服务
- 节流：距上一轮不足 THROTTLE 秒不唤醒（防 LLM 预算爆炸）
- flag 文件：AQI_WAKE 或 /tmp/aqi_wake
"""
import json
import os
import sys
import time

PATH = os.environ.get("AQI_WAKE") or "/tmp/aqi_wake"
THROTTLE = 300


def request(reason=""):
    try:
        with open(PATH, "w", encoding="utf-8") as f:
            json.dump({"ts": time.time(), "reason": str(reason)[:40]}, f)
        return True
    except Exception:
        return False


def peek():
    try:
        with open(PATH, encoding="utf-8") as f:
            return json.load(f) or {}
    except Exception:
        return {}


def consume(last_cycle_ts=None, now=None):
    """取走唤醒请求；距上一轮不足 THROTTLE 秒则保留，返回 False。"""
    now = time.time() if now is None else now
    if not peek():
        return False
    try:
        if last_cycle_ts and now - float(last_cycle_ts) < THROTTLE:
            return False
    except Exception:
        pass
    try:
        os.unlink(PATH)
    except Exception:
        pass
    return True


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--request" in args:
        reason = args[args.index("--request") + 1] if len(args) > args.index("--request") + 1 else ""
        print("ok" if request(reason) else "fail")
        sys.exit(0)
    if "--consume" in args:
        last = 0.0
        if "--last" in args:
            try:
                last = float(args[args.index("--last") + 1])
            except Exception:
                last = 0.0
        sys.exit(0 if consume(last) else 1)
    d = peek()
    print(json.dumps(d, ensure_ascii=False))
