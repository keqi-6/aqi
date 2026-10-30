"""Observation → `world.last_state` 的持久化。

原则：
- 只合并本次观测里**存在**的字段；不推断、不清空、不回填旧值。
- 所有写入走 `aqi.core.runtime.update("world", ...)`，复用原子写/文件锁。
- 这是 P1 的“观测层”，不做决策，不执行动作。
"""
import time

from aqi.core import runtime
from aqi.body import state as gstate

SOURCE = "aqi2.cli"
BODY_KEYS = ("water", "max_water", "food", "max_food", "qi", "max_qi",
             "jing", "max_jing", "jingli", "max_jingli", "neili", "max_neili")
BRIEF_KEYS = ("exp", "potential", "max_neili", "neili", "max_jingli", "jingli",
              "max_qi", "eff_qi", "qi", "max_jing", "eff_jing", "jing")


def _ints(parsed, keys):
    out = {}
    for k in keys:
        v = (parsed or {}).get(k)
        if isinstance(v, (int, float)):
            out[k] = int(v)
    return out


def _merge_last_state(st, obs):
    """把一条 Observation 合并进 last_state；返回新 dict。"""
    cmd = str(getattr(obs, "cmd", "") or "").strip().lower()
    p = getattr(obs, "parsed", None) or {}
    raw = str(getattr(obs, "raw", "") or "")
    at = float(getattr(obs, "at", 0) or time.time())

    if cmd == "look":
        if p.get("room"):
            st["look_ok"] = True
            st["room"] = p["room"]
            st["location"] = p["room"]
            # look 已成功解析出房间：此时“没有出口/人/物品”是事实，不是未知
            st["exits"] = list(p.get("exits") or [])
            st["npcs"] = list(p.get("npcs") or [])
            st["items"] = list(p.get("items") or [])
            st["room_items"] = list(p.get("items") or [])
            if "desc" in p:
                st["desc"] = str(p.get("desc") or "")
            if "weather" in p:
                st["weather"] = dict(p.get("weather") or {})
            st["screen"] = raw[-600:]
            st["raw"] = raw

    elif cmd == "hp":
        nums = _ints(p, BODY_KEYS)
        if nums:
            hp = dict(st.get("hp_num") or {})
            hp.update(nums)
            st["hp_num"] = hp
            st.update(nums)
        if p.get("status_text"):
            st["status_text"] = str(p["status_text"])

    elif cmd == "hpbrief":
        nums = _ints(p, BRIEF_KEYS)
        if nums:
            vit = dict(st.get("vitals") or {})
            vit.update(nums)
            st["vitals"] = vit
            st["vitals_at"] = at

    elif cmd in ("i", "inventory"):
        if "inventory" in p:
            st["inventory"] = list(p.get("inventory") or [])
            st["inventory_count"] = len(st["inventory"])
            # 数量一起落盘：raw 的 ×N；没有 ×N 的就是 1，别留上一次的旧数量
            counts = p.get("counts")
            st["inventory_counts"] = ({str(k): int(v) for k, v in counts.items()}
                                      if isinstance(counts, dict) else {})
        if "equipment" in p:
            st["equipment"] = list(p.get("equipment") or [])
        if "carry" in p:
            st["carry"] = str(p.get("carry") or "")

    elif cmd == "skills":
        st["skills"] = list(p.get("skills") or [])
        st["skills_none"] = bool(p.get("none"))
        st["skills_at"] = at

    elif cmd == "localmaps":
        st["localmaps"] = {"rooms": len(p.get("rooms") or {}),
                           "edges": len(p.get("edges") or {}),
                           "ascii": str(p.get("ascii") or "")}
        st["localmaps_at"] = at

    elif cmd == "help" or cmd.startswith("help "):
        st["help"] = {"topic": p.get("topic") or ("cmds" if cmd == "help" else cmd[5:].strip()),
                      "topics": list(p.get("topics") or []),
                      "empty": bool(p.get("empty")),
                      "text": str(p.get("text") or "")[:2000]}
        st["help_at"] = at

    elif cmd == "list":
        st["shop"] = list(p.get("shop") or [])
        st["shop_at"] = at

    elif cmd.startswith("ask "):
        st["dialog"] = {"npc": p.get("npc") or "", "topic": p.get("topic") or "",
                        "text": str(p.get("text") or "")[:2000]}
        st["dialog_at"] = at

    elif cmd == "date":
        st["date_text"] = str(p.get("text") or "")[:300]
        st["date_at"] = at

    elif cmd in ("jq", "quest"):
        if p.get("task"):
            st["jq"] = str(p["task"])
            st["jq_at"] = at

    elif cmd in ("score", "sc"):
        st["score"] = dict(p)

    elif cmd == "time":
        st["game_time"] = dict(p)

    elif cmd.startswith("look "):
        st["item"] = {"id": cmd[5:].strip(), **(p or {})}
        if p.get("target"):
            st["look_target"] = p["target"]

    status = _status(obs)
    ok, reason = _success(cmd, p, obs, status, raw)
    look_ok = cmd == "look" and bool(p.get("room"))
    body_fresh = cmd == "hp" and bool(_ints(p, BODY_KEYS))
    inv_ok = cmd in ("i", "inventory") and "inventory" in p
    st = gstate.stamp(st, at, look_ok=look_ok,
                      body_at=(at if body_fresh else st.get("body_at")),
                      body_fresh=body_fresh, inv_ok=inv_ok, success=bool(ok))
    st["last_attempt_status"] = status
    st["last_attempt_ok"] = bool(ok)
    st["observation_source"] = SOURCE
    st["last_cmd"] = cmd
    st["last_raw"] = raw[-4000:]
    st["parse_status"] = status
    if ok:
        st["last_observation_error"] = ""
    else:
        # 空回显/半截回显不是观测：保留旧 observed_at，只记录失败尝试
        st["last_observation_error"] = str(getattr(obs, "error", "") or "") or reason
    return st


def _success(cmd, p, obs, status, raw):
    """一次观测是否足以称为“看到了”。空 raw / 只有噪声都不算。"""
    if getattr(obs, "error", ""):
        return False, "error"
    if not str(raw or "").strip():
        return False, "empty_raw"
    if cmd == "look":
        return (True, "") if p.get("room") else (False, "no_room")
    if cmd == "hp":
        return (True, "") if _ints(p, BODY_KEYS) else (False, "no_body")
    if cmd in ("i", "inventory"):
        return (True, "") if "inventory" in p else (False, "no_inventory")
    if cmd in ("jq", "quest"):
        return (True, "") if p.get("task") else (False, "no_task")
    if cmd in ("score", "sc"):
        return (True, "") if p else (False, "no_score")
    return (True, "") if status != "unknown" else (False, "unknown")


def _status(obs):
    if getattr(obs, "error", ""):
        return "error"
    p = getattr(obs, "parsed", None) or {}
    if set(p) - {"text", "direction", "target"}:
        return "parsed"
    if p.get("text"):
        return "raw"
    return "unknown"


def current():
    """当前 world.last_state（只读）；动作前后对比用。"""
    try:
        return dict((runtime.load("world", {}) or {}).get("last_state") or {})
    except Exception:
        return {}


def record(obs, source=SOURCE, merge_map=False):
    """把一条 Observation 写入 world；返回更新后的 world。

    失败时向上抛，由调用方决定如何报告；不在这里静默吞异常。
    """
    cmd = str(getattr(obs, "cmd", "") or "").strip().lower()
    if not cmd:
        return None
    at = float(getattr(obs, "at", 0) or time.time())

    def _fn(world):
        st = dict((world or {}).get("last_state") or {})
        st = _merge_last_state(st, obs)
        world["last_state"] = st
        if st.get("last_attempt_ok"):
            world["last_observed_at"] = at
            world["last_observation_source"] = source
        # 经验日志：只记“试过什么/看到什么”，不判断成功；成功判定在动作层
        log = dict(world.get("command_log") or {})
        ent = dict(log.get(cmd) or {})
        ent["n"] = int(ent.get("n", 0)) + 1
        ent["last_raw"] = str(getattr(obs, "raw", "") or "")[-1200:]
        ent["parse_status"] = st.get("parse_status")
        ent["ok"] = bool(st.get("last_attempt_ok"))
        ent["parsed_keys"] = sorted((getattr(obs, "parsed", None) or {}).keys())[:20]
        ent["at"] = at
        log[cmd] = ent
        world["command_log"] = dict(list(log.items())[-80:])
        if cmd == "help" or cmd.startswith("help "):
            topic = "top" if cmd == "help" else cmd[5:].strip()
            cache = dict(world.get("help_cache") or {})
            cache[topic] = {"text": str(getattr(obs, "raw", "") or "")[-2000:],
                            "topics": list((getattr(obs, "parsed", None) or {}).get("topics") or []),
                            "at": at}
            world["help_cache"] = dict(list(cache.items())[-80:])
        if cmd in ("jq", "quest"):
            txt = str((getattr(obs, "parsed", None) or {}).get("task") or "").strip()
            if txt:
                world["jq_hint"] = txt
                world["jq_ts"] = at
        elif cmd in ("score", "sc"):
            world["last_score"] = dict(getattr(obs, "parsed", None) or {})
        elif cmd == "time":
            world["game_time"] = dict(getattr(obs, "parsed", None) or {})
        if cmd == "localmaps" and merge_map:
            try:
                from aqi.world.map import merge_localmap
                world["localmap_merge"] = merge_localmap(str(getattr(obs, "raw", "") or ""))
            except Exception as e:
                world["localmap_merge_error"] = f"{type(e).__name__}: {e}"
        return world

    return runtime.update("world", _fn)
