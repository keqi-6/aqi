"""入口：记忆调度（实现在 aqi.memory.memory_os）。"""
import sys
from aqi.memory import memory_os

if __name__ == "__main__":
    memory_os.run(dry="--commit" not in sys.argv, do_llm="--no-llm" not in sys.argv)
