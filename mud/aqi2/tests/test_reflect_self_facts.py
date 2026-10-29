"""reflect3 的自我认识带 LLM 给的 importance；兼容旧字符串格式。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-r3-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-r3-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
import importlib.util, os as _os
spec = importlib.util.spec_from_file_location("reflect3_mod", _os.path.join(_os.path.dirname(__file__), "..", "..", "reflect3.py"))
r3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(r3)


def test_dict_format_keeps_importance():
    out = r3._self_facts({"self_facts": [
        {"text": "渴了会先找水", "importance": 0.9},
        {"text": "问路一次问全", "importance": 2.0}]})
    assert out[0] == ("渴了会先找水", 0.9)
    assert out[1][1] == 1.0


def test_legacy_string_format_defaults():
    out = r3._self_facts({"self_facts": ["渴了会先找水"]})
    assert out == [("渴了会先找水", 0.7)]


if __name__ == "__main__":
    test_dict_format_keeps_importance()
    test_legacy_string_format_defaults()
    print("reflect self_facts tests ok")
