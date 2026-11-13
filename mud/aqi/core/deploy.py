"""部署开关：canary / 功能开关落成配置文件，进程环境变量优先。

为什么要有这个文件：2026-10-30 11:22 一次普通重启只传了 TZ，7 个 AQI_* flag 全丢，
真实对话静默走了降级路径（仓库里只有读取方、没有定义处）。配置外置 + "环境优先"
保证：任何启动方式都拿到同一套开关，显式 export 仍然能压过配置。

用法：进程启动时调用一次 `apply_env()`（persona_live 导入时已调用）。
"""
import json
import os

from aqi.core.paths import ROOT

DEFAULT_PATH = os.path.join(ROOT, "configs", "persona_flags.json")


def apply_env(path=None, env=None):
    """把配置里「环境尚未设置」的 AQI_* 键补进 env；返回这次补上的键值。

    只认 AQI_ 前缀；坏文件/缺文件/非 dict 一律当没配（返回空），绝不抛。
    """
    env = os.environ if env is None else env
    path = path or os.environ.get("AQI_FLAGS_PATH") or DEFAULT_PATH
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        return {}
    if not isinstance(data, dict):
        return {}
    applied = {}
    for k, v in data.items():
        if not isinstance(k, str) or not k.startswith("AQI_"):
            continue
        if k in env and str(env.get(k) or "").strip() != "":
            continue
        env[k] = str(v)
        applied[k] = str(v)
    return applied
