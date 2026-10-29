"""评价：群聊里被接住 / 被晾着，会变成她的情绪与社交需求。"""
import sys, time
sys.path.insert(0, "/opt/qqbot/mud")
from aqi.core import runtime

def check_group(group=""):
    if not str(group or "").strip():
        return None
    try:
        import bus
        from aqi.social import affect
        rows = [m for m in bus.recent(1800, "qq")
                if m.get("kind") in ("in", "out") and m.get("visibility") != "private"
                and str(m.get("group_id") or "") == str(group)]
        outs = [m for m in rows if m.get("kind") == "out"]
        if not outs: return None
        last_out = outs[-1]; after = [m for m in rows if m.get("ts", 0) > last_out.get("ts", 0)]
        flag = runtime.load("appraisal_flag", {})
        now = time.time()
        # 被晾着：她说完，后面几条都没接她
        if len(after) >= 3 and now - last_out.get("ts", 0) > 240 and now - flag.get("ignored", 0) > 1800:
            affect.feel("panic", 0.04, "说完没人接"); flag["ignored"] = now
            runtime.save("appraisal_flag", flag)
        # 被接住：有人接着她的话（提到她/回她最后一句），不是“后面有人说话”就算
        elif after and any(("阿栖" in str(m.get("text") or "")) or ("小栖" in str(m.get("text") or ""))
                           for m in after):
            if now - flag.get("cared", 0) > 600:
                affect.feel("care", 0.03, "有人接话"); flag["cared"] = now
                runtime.save("appraisal_flag", flag)
        return {"after": len(after)}
    except Exception:
        return None

if __name__ == "__main__":
    print(check_group())
