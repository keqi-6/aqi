"""探针：直接问模型"两个世界"的问题，检查她的理解（不进聊天，只验证）。"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD") or _os.path.join(_os.environ.get("AQI_ROOT", "/opt/qqbot"), "mud"))
from aqi.core.paths import MUD
import sys
sys.path.insert(0, MUD + "")
from aqi.core import worlds
from aqi.core import llmcfg

QS = [
    "群里有人说东边有河，你刚进游戏，会怎么做？",
    "你能约群里的人一起走一段路吗？为什么？",
    "游戏里你在未明谷迷路了，会问群里的人路怎么走吗？",
]
def main():
    sys_p = worlds.context("qq") + "\n\n用阿栖的口吻回答，短，1~2 句。"
    for q in QS:
        a = llmcfg.ask_system(sys_p, q, temp=0.3, max_tokens=120, module="probe")
        print("Q:", q); print("A:", a.replace("\n", " ")[:160]); print()
if __name__ == "__main__":
    main()
