"""CLI Body：让现有 aqi.body.Body 走 cli_service 的 Unix socket。

只替换传输，不替换解析/决策/动作；单身体仍是 cli_service。
"""
import os
from aqi.body import body as gbody
from aqi import cli
from aqi.core import presence


class CLIClient:
    def __init__(self, timeout=20):
        self.timeout = timeout
        self.token = os.environ.get("AQI_DRIVER_TOKEN", "")

    def send(self, cmd, timeout=None):
        presence.boundary()
        presence.transport_event(cmd, "dispatching")
        try:
            r = cli.send(cmd, timeout=timeout or self.timeout, persist=False,
                         token=self.token, parse=False)
        except Exception as e:
            if presence.active():
                presence.transport_event(cmd, "unknown", error=type(e).__name__)
                raise presence.RunStopped("service_fault", type(e).__name__) from e
            raise
        if r.get("error"):
            if presence.active():
                presence.transport_event(cmd, "unknown", error=r["error"])
                reason = "disconnected" if r["error"] == "body_disconnected" else r.get("stop_reason", "service_fault")
                raise presence.RunStopped(reason, r["error"])
            raise RuntimeError(str(r["error"]))
        presence.transport_event(cmd, "received", raw=r.get("raw", ""))
        return str(r.get("raw") or "")


class CLIBody(gbody.Body):
    def __init__(self):
        super().__init__()
        # 不建 MudCLI 物理连接；只保留 aqi.body.Body 的解析/锁/快照
        self._cli = CLIClient()
