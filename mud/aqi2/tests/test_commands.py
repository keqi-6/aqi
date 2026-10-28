import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from aqi2.commands import canonical
def test_norm():
    assert canonical("eat Ye guo") == "eat ye guo"
    assert canonical("drink Hulu") == "drink hulu"
    assert canonical("look Hulu") == "look hulu"
if __name__ == "__main__":
    test_norm(); print("aqi2 command tests ok")
