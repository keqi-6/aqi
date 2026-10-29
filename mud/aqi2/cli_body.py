"""CLI Body：让现有 aqi.body.Body 走 aqi2 的 Unix socket。

只替换传输，不替换解析/决策/动作；单身体仍是 cli_service。
"""
import os
from aqi.body import body as gbody
from aqi2 import cli


class CLIClient:
    def __init__(self, timeout=20):
        self.timeout = timeout
        self.token = os.environ.get("AQI_DRIVER_TOKEN", "")

    def send(self, cmd, timeout=None):
        r = cli.send(cmd, timeout=timeout or self.timeout, persist=False,
                     token=self.token, parse=False)
        if r.get("error"):
            raise RuntimeError(str(r["error"]))
        return str(r.get("raw") or "")


class CLIBody(gbody.Body):
    def __init__(self):
        super().__init__()
        # 不建 MudCLI 物理连接；只保留 aqi.body.Body 的解析/锁/快照
        self._cli = CLIClient()
