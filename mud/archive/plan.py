"""任务分解：把大目标拆成有序子目标（对齐 Voyager 的 decompose_task）。"""
import json
from aqi.core import llmcfg
SYS = """把一个大目标拆成按顺序能完成的子目标。
输出 JSON 数组：["子目标1", "子目标2", ...]
要求：
- 每个子目标都能用一条 MUD 命令或很短的动作序列完成
- 顺序要合理：先解决生存和障碍，再推进
- 不超过 5 条
- 只输出数组"""

def decompose(task, state, knowledge=""):
    ctx = {"目标": task, "当前状态": state, "游戏知识": knowledge[:600]}
    out = llmcfg.ask_system(SYS, json.dumps(ctx, ensure_ascii=False),
                            temp=0.6, max_tokens=300, module="plan", timeout=45)
    try:
        arr = json.loads(out[out.find("["):out.rfind("]") + 1])
        return [str(x)[:60] for x in arr][:5]
    except Exception:
        return []
