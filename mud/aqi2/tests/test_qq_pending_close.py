"""M20j：她实际回复后，最近一条悬问应关闭。

真实现场（2026-10-30 16:28:46 问“能理解我发图片的心情吗”，16:29:20 她已回
“懂。图上写…”；16:35 selfstate 仍写“还悬着”）。qq_mind.her_said 只追加
her，不置 answered；expire 只按 30 分钟过期。
参考：AIRI send 生命周期、genagents event/thought 分开、Voyager 逐轮 result。
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.social import qq_mind


def _patch():
    mem = {}
    old = (qq_mind._load, qq_mind._save)

    def load():
        return mem.get("d", {})

    def save(d):
        mem["d"] = d

    qq_mind._load, qq_mind._save = load, save
    return old, mem


def test_reply_closes_latest_pending_question():
    old, mem = _patch()
    try:
        now = time.time()
        qq_mind.ingest("g", "柯祁.", "能理解我发图片的心情吗", ts=now)
        qq_mind.her_said("g", "懂。图上写…", ts=now + 1)
        s = qq_mind.summary("g")
        assert "还悬着" not in s, s
    finally:
        qq_mind._load, qq_mind._save = old


def test_reply_without_question_is_safe():
    old, mem = _patch()
    try:
        qq_mind.her_said("g", "随口一句", ts=time.time())
    finally:
        qq_mind._load, qq_mind._save = old


if __name__ == "__main__":
    test_reply_closes_latest_pending_question()
    test_reply_without_question_is_safe()
    print("qq pending close tests ok")
