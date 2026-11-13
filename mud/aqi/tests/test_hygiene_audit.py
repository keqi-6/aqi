"""M17：夜间只读审计先跑 deterministic 检查，不改状态。"""
import os
import sys
import tempfile

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-ha-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-ha-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from aqi.core import store as S
S.DB = os.path.join(tempfile.mkdtemp(prefix="aqi-ha-db-"), "store.db")
S._conn().close()
from aqi.memory import hygiene, facade


def test_audit_reports_conflicts_without_writing():
    facade.put("facts", "甲房：能装水（溪水）", kind="place:water",
               meta={"room": "甲房", "what": "溪水", "evidence": "小溪",
                     "source": "confirmed"}, world="mud")
    facade.put("facts", "甲房：不能补水", kind="place:water",
               meta={"room": "甲房", "status": "denied"}, source="denied", world="mud")
    facade.put("facts", "乙房：有水", kind="place:water",
               meta={"room": "乙房", "source": "observed"}, world="mud")
    facade.put("events", "1234567890 说你好", world="mud")
    facade.put("facts", "重复文本", world="mud")
    facade.put("events", "重复文本", world="mud")
    before = S.stats()
    out = hygiene.audit()
    assert "甲房" in out["water_conflicts"], out
    assert any(x["room"] == "乙房" for x in out["water_no_evidence"]), out
    assert out["numeric_active"] >= 1, out
    assert out["duplicate_text_groups"] >= 1, out
    assert S.stats() == before, (S.stats(), before)


if __name__ == "__main__":
    test_audit_reports_conflicts_without_writing()
    print("hygiene audit tests ok")
