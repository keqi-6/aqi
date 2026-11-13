"""M20a：体检状态必须是 bool，且写入不能破坏旧快照。

真实现场（2026-10-30 17:01）：MUD周期失败时 healthcheck 的 `ok` 变成空 set，
`json.dump` 抛 TypeError，`status.json` 被 open(...,"w") 截成 9 字节；
watchdog 读坏 JSON 直接 return，CLI 不再自动恢复。

来源：用户 10-30 16:31「重测了，你看看」；6cbaad7e 16:24 同一异常；
02 §5（测试绿≠行为正确）、01 §5（进程在≠身体可用）。
参考：redis@7.2 src/rdb.c:1521-1534（temp + rename）、
      systemd@v255 src/core/service.c:1945（失败是明确状态）。
"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.core import presence


def test_overall_ok_is_bool_false_when_no_allowlist():
    # 有检查失败、没有启动宽限：必须是 False，不能是空 set。
    ok = presence.overall_ok({"AstrBot": True, "MUD周期": False}, allowed=())
    assert ok is False, type(ok)


def test_overall_ok_respects_starting_allowlist():
    # 语义保持：被允许的启动项失败，其余全真 → 整体为真。
    assert presence.overall_ok(
        {"AstrBot": False, "适配器": True, "MUD周期": True},
        allowed={"AstrBot"}) is True


def test_overall_ok_true_when_all_green():
    assert presence.overall_ok({"AstrBot": True, "MUD周期": True}) is True


def test_write_json_keeps_old_file_when_serialize_fails():
    d = tempfile.mkdtemp(prefix="aqi-health-")
    path = os.path.join(d, "status.json")
    old = '{"ok": true, "time_epoch": 1}'
    with open(path, "w", encoding="utf-8") as f:
        f.write(old)
    try:
        presence.write_json(path, {"ok": {1}})
    except TypeError:
        pass
    else:
        raise AssertionError("set 必须触发 TypeError")
    with open(path, encoding="utf-8") as f:
        assert f.read() == old
    for name in os.listdir(d):
        assert name == "status.json", name


def test_write_json_roundtrip_is_valid_json():
    d = tempfile.mkdtemp(prefix="aqi-health-")
    path = os.path.join(d, "status.json")
    presence.write_json(path, {"ok": False, "checks": {"MUD周期": False}})
    with open(path, encoding="utf-8") as f:
        assert json.load(f) == {"ok": False, "checks": {"MUD周期": False}}


if __name__ == "__main__":
    test_overall_ok_is_bool_false_when_no_allowlist()
    test_overall_ok_respects_starting_allowlist()
    test_overall_ok_true_when_all_green()
    test_write_json_keeps_old_file_when_serialize_fails()
    test_write_json_roundtrip_is_valid_json()
    print("health status tests ok")
