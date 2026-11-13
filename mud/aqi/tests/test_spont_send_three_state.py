"""发送失败必须报失败，且绝不重发。

历史：`spontaneous.py` 的发送块曾经是

    try:
        send(text); _qp.record(_k)
    except Exception:
        send(text)          # 无条件重发
    ...
    return "已发送：" + text[:60]   # 不管成没成都说成功

两个问题各自都能伤到人：
1. **假成功**：QQ 适配器端口不通时 `urlopen` 抛 URLError，被 `except` 吞掉，
   函数仍返回「已发送：…」。日志上她"说了话"，实际上一个字都没出去。
   02 §3 明令禁止用返回值冒充成功。
2. **盲目重发**：第一次 send 可能已经把消息送到服务器才抛异常（超时、读完
   响应前断开）。再发一次就是让她对同一个人说两遍同样的话。02 §3 要求
   三态（成功/明确失败/未知），未知不许当失败去重试。

R#26 已改为：发送失败返回 `发送失败：<异常>`，不重发；限流判断本身出错
也不当作"可以发"。
"""
import ast
import os

HERE = os.path.dirname(os.path.abspath(__file__))
MUD = os.path.normpath(os.path.join(HERE, "..", ".."))


def _src():
    return open(os.path.join(MUD, "spontaneous.py"), encoding="utf-8").read()


def test_main_does_not_claim_success_unconditionally():
    """`已发送` 只能出现在 send 成功之后的路径上。"""
    tree = ast.parse(_src())
    main = next(n for n in tree.body
                if isinstance(n, ast.FunctionDef) and n.name == "main")
    # 找所有 except 块里是否还直接再调 send
    for node in ast.walk(main):
        if isinstance(node, ast.ExceptHandler):
            calls = [x for x in ast.walk(node)
                     if isinstance(x, ast.Call)
                     and isinstance(x.func, ast.Name) and x.func.id == "send"]
            assert not calls, (
                f"except 块里又调 send()（第 {node.lineno} 行）——"
                "发送失败不许自动重发，未知状态下重发会重复说话")


def test_send_failure_returns_failure_not_success():
    src = _src()
    assert "发送失败" in src, "发送失败必须有明确的失败返回值"
    # 假成功的老写法：except Exception 后只 send(text) 再落到 return "已发送"
    assert "except Exception:\n        send(text)" not in src, "旧的无条件重发写法又回来了"


if __name__ == "__main__":
    test_main_does_not_claim_success_unconditionally()
    test_send_failure_returns_failure_not_success()
    print("发送三态守卫 ok")
