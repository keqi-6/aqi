"""干净部署/CI 里也要有默认策略：`mud/*.json` 是运行态，policy.json 不进仓库。

来源：GitHub Actions `tests` 在 155c42b 失败（test_policy_broke）。
现场：`mud/policy.json` 被 .gitignore 忽略 → 干净 checkout 没有它 →
`policy.aims()` 直接 return [] → 口渴/饿/没钱/睡/满状态这些本能全都不存在。
（同样的三条测试在 c9a9708 也失败，说明 CI 早就红了，不是本次代码引入。）
参考：12-factor config —— 随代码发布的默认值 + 运行态覆盖。
"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.mind import policy


def test_default_rules_ship_with_repo():
    assert os.path.exists(policy.DEFAULT_PATH), policy.DEFAULT_PATH
    rules = json.load(open(policy.DEFAULT_PATH, encoding="utf-8"))
    ids = {r["id"] for r in rules}
    assert {"water", "food", "sleep", "full", "broke"} <= ids, ids


def test_aims_falls_back_when_runtime_policy_missing():
    old = policy.PATH
    policy.PATH = os.path.join(tempfile.mkdtemp(), "policy.json")   # 不存在
    try:
        a = policy.aims({"hp_num": {"food": 10}}, {"困": 0.2}, {"broke": True})
        assert any(x["id"] == "broke" for x in a), a
        a2 = policy.aims({"hp_num": {"water": 5}}, {}, {})
        assert any(x["id"] == "water" for x in a2), a2
    finally:
        policy.PATH = old


def test_runtime_policy_still_wins(tmp_path=None):
    d = tempfile.mkdtemp(prefix="aqi-pol-")
    p = os.path.join(d, "policy.json")
    json.dump([{"id": "only_mine", "when": {"water_lt": 99}, "aim": "自定义"}],
              open(p, "w", encoding="utf-8"))
    old = policy.PATH
    policy.PATH = p
    try:
        a = policy.aims({"hp_num": {"water": 1}}, {}, {})
        assert [x["id"] for x in a] == ["only_mine"], a
    finally:
        policy.PATH = old


if __name__ == "__main__":
    test_default_rules_ship_with_repo()
    test_aims_falls_back_when_runtime_policy_missing()
    test_runtime_policy_still_wins()
    print("policy default tests ok")
