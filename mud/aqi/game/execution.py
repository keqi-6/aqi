"""执行层：把一条游戏命令交给 CLI 身体，只返回原始回显。"""
class Executor:
    def __init__(self, body):
        self.body = body

    def send(self, cmd, timeout=12):
        r = self.body.act(cmd, timeout) or {}
        return r.get("raw") or ""

def send_wait(body, cmd, timeout=12):
    return Executor(body).send(cmd, timeout)
