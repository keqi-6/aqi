"""工程规则：测试不得用 sleep 轮询获取信息；用事件/重试/假时钟。"""
import os, re, sys

ROOT = os.path.join(os.path.dirname(__file__), "..", "tests")
PAT = re.compile(r"\btime\.sleep\s*\(|\bfrom\s+time\s+import\s+sleep\b")
SELF = os.path.abspath(__file__)


def test_no_sleep_in_tests():
    bad = []
    for d in (ROOT, os.path.dirname(__file__)):
        for fn in os.listdir(d):
            if not fn.endswith(".py"):
                continue
            p = os.path.abspath(os.path.join(d, fn))
            if p == SELF:
                continue
            src = open(p, encoding="utf-8").read()
            if PAT.search(src):
                bad.append(os.path.relpath(p, ROOT))
    assert not bad, "tests use sleep polling: " + ", ".join(bad)


if __name__ == "__main__":
    test_no_sleep_in_tests()
    print("no sleep tests ok")
