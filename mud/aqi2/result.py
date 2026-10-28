"""兼容层：动作结果契约的唯一实现位于 `aqi.game.result`。

brain/turn/action_runner 与 aqi2/cli_service/loop 必须用同一份判据，
避免“同一条 raw 在 CLI 判成功、在 brain 判失败”。
"""
from aqi.game.result import (  # noqa: F401
    ERROR, OBSERVE, OBSERVE_ONLY, DIRS, SUCCESS, ActionResult, error_of, judge,
)

__all__ = ["ERROR", "OBSERVE", "OBSERVE_ONLY", "DIRS", "SUCCESS",
           "ActionResult", "error_of", "judge"]
