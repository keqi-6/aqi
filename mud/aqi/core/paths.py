"""路径配置：默认 /opt/qqbot，可用 AQI_ROOT / AQI_MUD / AQI_DATA 覆盖。"""
import os

ROOT = os.environ.get("AQI_ROOT", "/opt/qqbot")
MUD = os.environ.get("AQI_MUD", os.path.join(ROOT, "mud"))
DATA = os.environ.get("AQI_DATA", os.path.join(ROOT, "data"))
