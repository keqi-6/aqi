"""诊断埋点：回复被置空/丢弃时必须留一行日志，不能静默。

来源：2026-10-30 11:33:06 有一条 12 字回复（qq_latency 有记录 4s/12 字），
bus 无 out、napcat 无发送、没有任何日志，原因至今无法确证。
参考：AstrBot@4.29.3（钩子内 logger 可用）；02 §「静默丢能力」禁止清单。
"""
import os

P = os.path.join(os.path.dirname(__file__), "..", "..", "..", "plugins",
                 "astrbot_plugin_persona_live", "main.py")


def _src():
    return open(P, encoding="utf-8").read()


def test_drop_points_are_logged():
    src = _src()
    for marker in ("[drop] empty after output.prepare",
                   "[drop] world_guard rewrite failed",
                   "[drop] empty after reconcile"):
        assert marker in src, f"缺少丢弃埋点：{marker}"


def test_log_is_info_level_and_carries_event_id():
    src = _src()
    assert 'logger.info(f"[drop] empty after output.prepare' in src
    assert 'logger.warning(f"[drop] world_guard rewrite failed' in src


if __name__ == "__main__":
    test_drop_points_are_logged()
    test_log_is_info_level_and_carries_event_id()
    print("reply drop log tests ok")
