"""价值观由 LLM 给；程序只在没给时做兜底。"""
import os, sys, tempfile
os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-nar-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-nar-d-"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi.mind import narrative


def test_llm_values_win():
    narrative.update("找水的这一章", traits=["渴了先找水"], values=["好奇", "自立"])
    assert narrative.load()["values"] == ["好奇", "自立"]


def test_fallback_wordlist_when_values_none():
    narrative.update("", traits=["她很谨慎，先看再走"], insights=[], values=None)
    assert "谨慎" in narrative.load()["values"]


def test_chapter_no_longer_word_filtered():
    narrative.update("修好了插件", values=[])
    titles = [c["title"] for c in narrative.load()["chapters"]]
    assert "修好了插件" in titles


if __name__ == "__main__":
    test_llm_values_win()
    test_fallback_wordlist_when_values_none()
    test_chapter_no_longer_word_filtered()
    print("narrative values tests ok")
