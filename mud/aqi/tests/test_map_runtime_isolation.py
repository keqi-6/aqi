"""T7b：world/map 必须跟随 AQI_RUNTIME，测试不得写生产 map.json。"""
import json, os, subprocess, sys, tempfile, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PROD = os.path.join(ROOT, "map.json")


def test_map_follows_runtime():
    tmp = tempfile.mkdtemp(prefix="aqi-map-runtime-")
    env = dict(os.environ, AQI_RUNTIME=tmp, AQI_MUD=ROOT, PYTHONDONTWRITEBYTECODE="1")
    code = ("import sys,json; sys.path.insert(0,%r);"
            "from aqi.world import map as m;"
            "m.save({'rooms':{'TEST':{'exits':[]}},'edges':{},'blocked':{},'edge_meta':{}});"
            "print(m.PATH)") % ROOT
    before = os.path.getmtime(PROD) if os.path.exists(PROD) else None
    out = subprocess.check_output([sys.executable, "-c", code], env=env, text=True).strip()
    assert out == os.path.join(tmp, "map.json"), out
    assert os.path.exists(os.path.join(tmp, "map.json"))
    after = os.path.getmtime(PROD) if os.path.exists(PROD) else None
    assert before == after, f"production map mtime changed: {before} -> {after}"


if __name__ == "__main__":
    test_map_follows_runtime()
    print("map runtime isolation tests ok")
