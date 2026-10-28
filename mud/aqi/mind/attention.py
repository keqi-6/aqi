"""注意力：给每个候选项打分，排序而不丢弃（对齐 projectBEA 的 gate/rules）。"""
import time

CRITICAL = ("死亡", "受伤", "攻击", "昏迷", "走不动")

def is_addressed(text, owner_names=("柯祁",)):
    if not text: return 0.0
    if any(n in text for n in owner_names): return 1.0
    if any(k in text for k in CRITICAL): return 1.0
    return 0.0

def select_events(events, current="mud", k=3, now=None):
    """全来源事件竞争：按标签/新近打分取 top-k；私聊不跨上下文。

    只选“值得注意”的，不按 source 整类清空；动作候选另由 candidates 决定。
    """
    now = time.time() if now is None else now
    scored = []
    for e in events or []:
        if e.get("visibility") == "private" and current != "qq:private":
            continue
        s = 0.0
        if e.get("addressed"):
            s += 2.0
        if e.get("commitment"):
            s += 1.5
        ch = str(e.get("channel") or "")
        if ch == current:
            s += 0.5
        elif current == "mud" and ch.startswith("qq"):
            s += 0.1
        try:
            age = max(0.0, now - float(e.get("ts") or now))
            s += max(0.0, 1.0 - age / 3600.0) * 0.5
        except Exception:
            pass
        if s > 0:
            scored.append((s, e))
    scored.sort(key=lambda x: -x[0])
    return [e for _, e in scored[:max(1, int(k))]]


def candidates(state, world, qq_msgs, intent=None, owner="柯祁", objectives=None, hp_status=None):
    """返回 [(名字, 分数, 说明)]，按分数降序。"""
    out = []
    hn = state.get("hp_num", {})
    if hp_status and hp_status.get("actions"):
        for name, score in hp_status["actions"]:
            out.append((name, score, f"{hp_status.get('water')}/{hp_status.get('food')}"))
    else:
        w, f = hn.get("water"), hn.get("food")
        if w is not None and w < 20: out.append(("补水", 1.0, f"饮水 {w}/300"))
        if f is not None and f < 20: out.append(("进食", 0.95, f"食物 {f}/300"))
    for o in (objectives or [])[:2]:
        out.append(("objective:" + o["text"], 0.9, "她自己说要做的"))
    if intent:
        out.append((intent, 0.85, "她在聊天里答应了这件事"))
    for m in qq_msgs[-6:]:
        if m.get("visibility") == "private":
            continue
        hot = bool(m.get("addressed") or m.get("commitment"))
        if not hot and is_addressed(m.get("text", ""), (owner,)) < 1.0:
            continue
        out.append(("回应聊天", 1.0, f"{m.get('who','')}: {m.get('text','')[:30]}"))
        break
    # 探索：越久没动越高
    last = world.get("last_move_ts", 0)
    silence = min((time.time() - last) / 600.0, 1.0) if last else 1.0
    exits = state.get("exits") or []
    if exits:
        out.append((f"去{exits[0]}看看", 0.3 + 0.3 * silence, "待了太久，该走走了"))
    out.sort(key=lambda x: -x[1])
    return out
