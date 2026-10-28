"""兼容层：旧 import 路径。新代码用 aqi.transport.mud。"""
from aqi.transport.mud import MudCLI

__all__ = ["MudCLI"]
