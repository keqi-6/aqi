"""观察：CLI raw → 结构化状态；只在这一处决定字段回填规则。"""
from aqi.core import runtime
from aqi.body import state as gstate

class Observer:
    def __init__(self, body):
        self.body = body

    def observe(self, full=None):
        st = self.body.snapshot(full)
        prev = runtime.load("world", {}).get("last_state", {}) or {}
        _prev_loc = prev.get("location") or ""
        _look_ok = bool(st.get("look_ok"))
        for k in ("exits", "items", "npcs", "status_text"):
            if not st.get(k):
                # look 成功时，空就是空；只有解析失败才回填旧值
                if k == "status_text" or not _look_ok:
                    st[k] = prev.get(k)
                else:
                    st[k] = []
        if not st.get("location"):
            st["location"] = _prev_loc or runtime.load("world", {}).get("last_known_location") or "未知"
        # 背包跨房间保留
        if not st.get("inventory"):
            st["inventory"] = prev.get("inventory") or []
        st["hp_num"] = st.get("hp_num") or (prev.get("hp_num") or {})
        # hp_num 是权威观测；顶层水食不能因 hp 限速/空回显变 None
        for _k in ("water", "food", "max_water", "max_food", "qi", "max_qi",
                   "jing", "max_jing", "jingli", "max_jingli", "neili", "max_neili"):
            if st.get(_k) is None and st["hp_num"].get(_k) is not None:
                st[_k] = st["hp_num"][_k]
        st["inventory_count"] = len(st.get("inventory") or [])
        st = gstate.validate(st)
        return st, st.get("raw", "")
