"""linxi 更新后重打补丁（幂等）：
1) 相关性门（本地嵌入）
2) 冷热插话因子 + 观察模式 + 主动限流
3) 所有发送路径硬限流（含点名）
配置快照见 patches/linxi_config.json。
"""
import os
P = "/opt/astrbot/data/plugins/linxi/main.py"

REL = '''    def _relevance_factor(self, text: str) -> float:
        """本地嵌入：这条消息跟她有多相关，乘进接话概率（失败即 1.0）。"""
        t = (text or "").strip()
        if not t:
            return 1.0
        cache = getattr(self, "_rel_cache", None)
        if cache is None:
            self._rel_cache = {}
            cache = self._rel_cache
        if t in cache:
            return cache[t]
        try:
            import sys, math, os as _o
            _mud = _o.environ.get("AQI_MUD") or "/opt/qqbot/mud"
            if _mud not in sys.path:
                sys.path.insert(0, _mud)
            from aqi.core import store as _S
            if getattr(self, "_interest_vecs", None) is None:
                anchors = ["阿栖你现在在干嘛，游戏里怎么样", "你在江湖里饿不饿、渴不渴，有没有地方睡",
                           "群里的聊天和记忆，你记得我们说过什么吗", "任务、拜师、挣钱、吃东西这些事",
                           "柯祁和群友在聊什么，你怎么看"]
                self._interest_vecs = [v for v in (_S.embed(a, timeout=1) for a in anchors) if v]
            v = _S.embed(t[:200], timeout=0.4)
            if not self._interest_vecs or not v:
                cache[t] = 1.0; return 1.0
            nb = math.sqrt(sum(b * b for b in v))
            cos = 0.0
            for iv in self._interest_vecs:
                na = math.sqrt(sum(a * a for a in iv))
                cos = max(cos, sum(a * b for a, b in zip(iv, v)) / (na * nb + 1e-9))
            f = max(0.6, min(1.6, 0.6 + 1.2 * cos))
            try:
                import json as _j, os as _os, time as _t
                _wp = "/opt/qqbot/mud/world.json"
                if _t.time() - getattr(self, "_avail_at", 0) > 30:
                    self._avail_at = _t.time()
                    self._avail = (_j.load(open(_wp, encoding="utf-8")).get("chat_availability") or 1.0) if _os.path.exists(_wp) else 1.0
                f = max(0.4, min(1.6, f * float(getattr(self, "_avail", 1.0))))
            except Exception:
                pass
            if len(cache) > 200: cache.clear()
            cache[t] = f
            return f
        except Exception:
            return 1.0

    def _calc_dynamic_probability(self, group_id: str, text: str = "") -> float:'''

SCHEMA = "/opt/astrbot/data/plugins/linxi/_conf_schema.json"

def ensure_schema():
    """让 AstrBot 不再把 private_max_segments 当成未知键删掉。"""
    import json
    try:
        d = json.load(open(SCHEMA, encoding="utf-8"))
        items = d["advanced"]["items"]["splitter_advanced"]["items"]
        items.setdefault("private_max_segments", {
            "description": "💬 私聊最多气泡数", "type": "int", "default": 0,
            "hint": "0=不限制；私聊不套用群聊气泡上限。"})
        json.dump(d, open(SCHEMA, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    except Exception as e:
        print("schema 跳过:", e)

def main():
    s = open(P, encoding="utf-8").read()
    if "_relevance_factor" not in s:
        s = s.replace("    def _calc_dynamic_probability(self, group_id: str) -> float:", REL)
        s = s.replace("        prob = base_prob * energy_factor * timing_factor",
                      "        rel = self._relevance_factor(text)\n        prob = base_prob * energy_factor * timing_factor * rel")
        s = s.replace("        prob = self._calc_dynamic_probability(group_id) * user_prob",
                      "        prob = self._calc_dynamic_probability(group_id, getattr(event, \"message_str\", \"\") or \"\") * user_prob")
    if "qq_policy" not in s:
        s = s.replace("    def _calc_dynamic_probability(self, group_id: str, text: str = \"\") -> float:",
'''    def _calc_dynamic_probability(self, group_id: str, text: str = "") -> float:
        try:
            import sys as _sys, os as _o
            _mud = _o.environ.get("AQI_MUD") or "/opt/qqbot/mud"
            if _mud not in _sys.path: _sys.path.insert(0, _mud)
            from aqi.social import qq_policy as _qp
            _ok, _why = _qp.allow(group_id, proactive=True)
            if not _ok:
                self._debug(f"策略拦截 | 群={group_id} 原因={_why}")
                return 0.0
            self._interject_factor = _qp.interject_factor(group_id)
        except Exception:
            self._interject_factor = 1.0''')
        s = s.replace("        return min(prob, 1.0)  # 上限为1",
                      "        try:\n            prob *= float(getattr(self, \"_interject_factor\", 1.0))\n        except Exception:\n            pass\n        return min(prob, 1.0)")
    if "私聊也要分段" not in s:
        s = s.replace("        # 仅处理唤醒触发的消息\n        if not event.get_extra(\"smart_wakeup_triggered\"):\n            return",
                      "        # 群聊仅处理唤醒触发的消息；私聊也要分段，否则三段会带空行挤在一个气泡里\n"
                      "        try:\n"
                      "            _is_private_evt = bool(event.is_private_chat())\n"
                      "        except Exception:\n"
                      "            _is_private_evt = not bool(event.get_group_id())\n"
                      "        if not event.get_extra(\"smart_wakeup_triggered\") and not _is_private_evt:\n"
                      "            return")
    if "private_split_invoke" not in s:
        s = s.replace("        if self.splitter_enabled and event.is_at_or_wake_command:\n            await self._splitter_process(event)",
                      "        try:\n"
                      "            _priv_split = bool(event.is_private_chat())\n"
                      "        except Exception:\n"
                      "            _priv_split = not bool(event.get_group_id())\n"
                      "        if self.splitter_enabled and (event.is_at_or_wake_command or _priv_split):\n"
                      "            await self._splitter_process(event)")
    if "outer private gate" not in s:
        s = s.replace("        if not event.get_extra(\"smart_wakeup_triggered\"):\n            return\n\n"
                      "        # 清除 LLM 执行中标志",
                      "        try:\n"
                      "            _is_private_evt0 = bool(event.is_private_chat())\n"
                      "        except Exception:\n"
                      "            _is_private_evt0 = not bool(getattr(event.message_obj, \"group_id\", \"\"))\n"
                      "        # 群聊只处理主动唤醒；私聊是直接对话，也要进入发送前处理/分段\n"
                      "        if not event.get_extra(\"smart_wakeup_triggered\") and not _is_private_evt0:\n"
                      "            return\n\n"
                      "        # 清除 LLM 执行中标志")
    if "private_max_segments" not in s:
        s = s.replace("        self.max_segments = splitter_adv.get(\"max_segments\", splitter_config.get(\"max_segments\", 7))",
                      "        self.max_segments = splitter_adv.get(\"max_segments\", splitter_config.get(\"max_segments\", 7))\n"
                      "        # 私聊不受群聊气泡上限约束；0 表示不额外限制\n"
                      "        self.private_max_segments = int(splitter_adv.get(\"private_max_segments\", 0) or 0)")
        s = s.replace("        segments = self._merge_orphan_segments(segments)",
                      "        segments = self._merge_orphan_segments(segments)\n"
                      "        # 群聊硬上限；私聊不套用群限制\n"
                      "        try:\n"
                      "            _is_private = bool(event.is_private_chat())\n"
                      "        except Exception:\n"
                      "            _is_private = not bool(event.get_group_id())\n"
                      "        _cap = self.private_max_segments if _is_private else int(self.max_segments or 0)\n"
                      "        if _cap and len(segments) > _cap:\n"
                      "            _head = segments[:_cap - 1]\n"
                      "            _merged = []\n"
                      "            for _seg in segments[_cap - 1:]: _merged.extend(_seg)\n"
                      "            segments = _head + [_merged]")
    if "限流拦截" not in s:
        s = s.replace("        group_id = event.message_obj.group_id\n        if group_id and group_id in self._llm_running_groups:",
'''        group_id = event.message_obj.group_id
        try:
            import sys as _s
            if "/opt/qqbot/mud" not in _s.path: _s.path.insert(0, "/opt/qqbot/mud")
            from aqi.social import qq_policy as _qp
            if group_id:
                _ok, _why = _qp.allow(group_id, proactive=False)
                if _ok: _qp.mark_reply(group_id)
                if not _ok:
                    _r = event.get_result()
                    if _r and _r.chain: _r.chain.clear()
                    event.set_extra("smart_wakeup_suppressed", True)
                    self._debug(f"限流拦截 | 群={group_id} 原因={_why}")
                    return
        except Exception:
            pass
        if group_id and group_id in self._llm_running_groups:''')
    open(P, "w", encoding="utf-8").write(s)
    ensure_schema()
    print("linxi 补丁已检查/应用")

if __name__ == "__main__":
    main()
