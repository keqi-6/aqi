"""事件驱动的双世界试点：群里有人说话才唤醒一次，超预算就不跑。
不发送任何消息（观察阶段）。
"""
import json, os, subprocess, sys, time

BUS = "/opt/qqbot/mud/bus.jsonl"
PATCH = "/opt/qqbot/mud/dsh_both_mcp.yml"
LOCK = "/tmp/aqi_pilot.lock"
LOG = "/tmp/pilot.log"
CFG = "/opt/astrbot/data/cmd_config.json"

def _key():
    c = json.load(open(CFG, encoding="utf-8-sig"))
    src = {x["id"]: x for x in c["provider_sources"]}["deepseek_source"]
    return src["key"][0] if isinstance(src["key"], list) else src["key"]

def _new_qq(seconds=180):
    now = time.time()
    try:
        for line in open(BUS, encoding="utf-8"):
            try: r = json.loads(line)
            except Exception: continue
            if r.get("source") == "qq" and r.get("kind") == "in" and now - r.get("ts", 0) < seconds:
                return True
    except FileNotFoundError:
        pass
    return False

def _budget_ok():
    r = subprocess.run([sys.executable, "/opt/qqbot/mud/budget.py", "--check"], capture_output=True)
    return r.returncode == 0

def _locked():
    import fcntl
    f = open(LOCK, "w")
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return f
    except OSError:
        f.close(); return None

PROMpt = ("先调 persona_get 读她的人格和处境，再调 qq_recent 看最近三分钟群里在聊什么，"
          "调 mud_perceive 看她在游戏里缺什么。\n"
          "如果游戏里确实缺、而且一步能解决（fill/drink/get/eat），用 mud_act 做一到两步，别多做；\n"
          "然后判断她此刻该不该在群里说话、该说什么：该说就写一两句，该沉默给理由。\n"
          "绝对不要发送 QQ 消息。")

def main(force=False):
    f = _locked()
    if not f:
        print("已有试点在跑"); return
    try:
        if not force and not _new_qq():
            print("群里没新消息，跳过"); return
        if not _budget_ok():
            print("超预算，跳过"); return
        env = dict(os.environ, DEEPSEEK_API_KEY=_key())
        r = subprocess.run(["dsh", "--profile", "headless", "--patch", PATCH, "--json", PROMpt],
                           capture_output=True, text=True, timeout=240, cwd="/tmp", env=env)
        final, usage, acts = "", None, 0
        for line in (r.stdout or "").splitlines():
            try: ev = json.loads(line)
            except Exception: continue
            if ev.get("type") == "final": final = ev.get("text") or final
            if ev.get("type") == "status" and ev.get("phase") == "step_end":
                u = ev.get("usage") or {}
                usage = {"in": int(u.get("inputTokens") or 0) + int(u.get("cacheReadTokens") or 0),
                         "hit": int(u.get("cacheReadTokens") or 0),
                         "out": int(u.get("outputTokens") or 0)}
            if ev.get("type") == "tool" or ev.get("type") == "tool_call": acts += 1
        with open(LOG, "a", encoding="utf-8") as fp:
            fp.write(f"\n===== {time.strftime('%m-%d %H:%M')} =====\n{final[:1200]}\n")
        subprocess.run([sys.executable, "/opt/qqbot/mud/pilot_usage.py"], capture_output=True)
        print((final or "空输出")[:600])
    finally:
        import fcntl
        try: fcntl.flock(f, fcntl.LOCK_UN)
        except Exception: pass
        try: f.close()
        except Exception: pass

if __name__ == "__main__":
    main(force="--force" in sys.argv)
