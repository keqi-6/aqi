"""任务状态：解析游戏自己的 jq 输出（源码 cmds/usr/jobquery.c），不自己猜。
信号：你的任务是… / 你已经…赶快回去复命 / 你还有…完成它 / 未接受任务
"""
import re

def parse(text):
    t = str(text or "")
    out = {"has_task": False, "finished": False, "name": "", "kind": "", "remaining": "", "raw": t.strip()[:120]}
    if not t.strip(): return out
    m = re.search(r"你的任务是(找回|杀了|打扫|送|战胜)『([^』]+)』", t)
    if m:
        out.update(has_task=True, kind=m.group(1), name=m.group(2))
    m2 = re.search(r"你已经(?:杀了|把)『([^』]+)』[^。]*复命", t)
    if m2:
        out.update(has_task=True, finished=True, name=out["name"] or m2.group(1))
    m3 = re.search(r"你还有([^来]+?)来完成它", t)
    if m3: out["remaining"] = m3.group(1).strip()
    if "未接受任务" in t:
        out.update(has_task=False, finished=False)
    return out

def completed(before, after):
    """游戏自己说"可以复命"= 这一步做完了。"""
    return bool(after.get("has_task") and after.get("finished") and not before.get("finished"))

if __name__ == "__main__":
    for s in ["你的任务是杀了『野狗』。", "你已经杀了『野狗』,赶快回去复命吧。", "未接受任务。"]:
        print(s, "->", parse(s))
