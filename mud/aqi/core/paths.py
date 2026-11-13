"""路径配置：默认 /opt/qqbot，可用 AQI_ROOT / AQI_MUD / AQI_DATA 覆盖。"""
import os
import sys as _sys
import tempfile as _tempfile

INSTANCE = os.environ.get("AQI_INSTANCE", "")
if INSTANCE:
    if not os.path.isabs(INSTANCE):
        raise ValueError("AQI_INSTANCE 必须是绝对路径")
    INSTANCE = os.path.realpath(INSTANCE)
    os.environ["AQI_INSTANCE"] = INSTANCE
    os.environ.setdefault("AQI_DATA", os.path.join(INSTANCE, "data"))
    os.environ.setdefault("AQI_RUNTIME", os.path.join(INSTANCE, "runtime"))
    os.environ.setdefault("AQI_EMBED_DISABLED", "1")

# 测试进程（python3 .../tests/xxx.py）默认落到临时目录：宁可重复建，也不读本机运行态。
# 生产进程的 argv 不含 /tests/，行为不变；CI 显式 export 的优先。
if "/tests/" in (_sys.argv[0] or "").replace("\\", "/"):
    os.environ.setdefault("AQI_RUNTIME", _tempfile.mkdtemp(prefix="aqi-test-rt-"))
    os.environ.setdefault("AQI_DATA", _tempfile.mkdtemp(prefix="aqi-test-data-"))
    os.environ.setdefault("AQI_EMBED_DISABLED", "1")

ROOT = os.environ.get("AQI_ROOT", "/opt/qqbot")
MUD = os.environ.get("AQI_MUD", os.path.join(ROOT, "mud"))
DATA = os.environ.get("AQI_DATA", os.path.join(ROOT, "data"))


def instance_path(path):
    """新实例资源不得逃出目录；检查真实路径，拒绝指向旧实例的软链接。"""
    if INSTANCE:
        resolved = os.path.realpath(path)
        if not os.path.isabs(path) or os.path.commonpath([INSTANCE, resolved]) != INSTANCE or resolved == INSTANCE:
            raise ValueError("实例资源路径越界: " + str(path))
    return path


if INSTANCE:
    if INSTANCE in (os.path.realpath(ROOT), os.path.realpath(MUD), os.path.realpath(os.path.join(ROOT, "data"))):
        raise ValueError("新实例不能复用代码或旧数据根目录")
    instance_path(DATA)
    instance_path(os.environ["AQI_RUNTIME"])
    _data, _runtime = os.path.realpath(DATA), os.path.realpath(os.environ["AQI_RUNTIME"])
    if os.path.commonpath([_data, _runtime]) in (_data, _runtime):
        raise ValueError("实例 data 与 runtime 目录必须相互独立")


def rt(name):
    """运行态文件路径：AQI_RUNTIME 优先，未设置时退回 mud/。

    生产不设 AQI_RUNTIME → 仍是 mud/xxx.json；测试/CI 设了就全在临时目录，
    不会读到本机运行态（以前 explore/bus/self.md/notes 各写死 MUD，CI 与本地行为分叉）。
    """
    import os as _os
    return instance_path(_os.path.join(_os.environ.get("AQI_RUNTIME") or MUD, name))


def resource(env, name, legacy):
    """显式覆盖 > 实例运行目录 > 旧默认；读写两端共用同一解析规则。"""
    value = os.environ.get(env) or (rt(name) if os.environ.get("AQI_RUNTIME") else legacy)
    return instance_path(value)


def credential_paths():
    explicit = os.environ.get("AQI_MUD_CREDS")
    if explicit:
        return (instance_path(explicit),)
    if INSTANCE:
        return (instance_path(os.path.join(INSTANCE, "config", "mud.json")),)
    if os.environ.get("AQI_RUNTIME"):
        return (rt("mud_creds.json"),)
    return (os.path.join(MUD, "_creds.json"), os.path.join(ROOT, "mud_creds.json"))


CLI_SOCK = resource("AQI_CLI_SOCK", "aqi_cli.sock", "/tmp/aqi_cli.sock")
CLI_LOCK = resource("AQI_CLI_LOCK", "aqi_cli.lock", "/tmp/aqi_cli.lock")
MUD_LOG = resource("AQI_MUD_LOG", "mud_session.log", "/tmp/mud_session.log")
TOKEN_USAGE = resource("AQI_USAGE_LOG", "token_usage.jsonl", "/tmp/token_usage.jsonl")
MODEL_CONFIG = instance_path(os.environ.get("AQI_MODEL_CONFIG") or (
    os.path.join(INSTANCE, "config", "model.json") if INSTANCE else
    rt("model_config.json") if os.environ.get("AQI_RUNTIME") else "/opt/astrbot/data/cmd_config.json"))


def initialize_instance():
    """离线创建空实例；不复制旧数据、不获取凭据、不启动服务。"""
    import json
    import shlex
    if not INSTANCE:
        raise ValueError("请设置 AQI_INSTANCE")
    if len(os.fsencode(CLI_SOCK)) > 103:
        raise ValueError("Unix socket 路径过长，请使用更短的实例目录")
    os.mkdir(INSTANCE, 0o700)  # 已存在则拒绝，避免重置角色人生。
    for directory in (DATA, os.environ["AQI_RUNTIME"], os.path.join(INSTANCE, "config")):
        os.makedirs(directory, mode=0o700, exist_ok=True)
    templates = {
        "mud.json.example": {"english": "", "password": ""},
        "model.json.example": {"enabled": False, "provider": "chat_completions",
                               "api_base": "https://api.deepseek.com/v1",
                               "api_key_env": "AQI_MODEL_API_KEY",
                               "model": "deepseek-chat", "deep_model": "deepseek-chat",
                               "budget": {"target_cny": 20, "wind_down_cny": 24, "hard_cny": 30},
                               "pricing": {}},
    }
    for name, value in templates.items():
        path = os.path.join(INSTANCE, "config", name)
        with open(path, "x", encoding="utf-8") as f:
            json.dump(value, f, ensure_ascii=False, indent=2)
        os.chmod(path, 0o600)
    with open(os.path.join(INSTANCE, "env.sh"), "x", encoding="utf-8") as f:
        for key, value in {"AQI_INSTANCE": INSTANCE, "AQI_ROOT": ROOT, "AQI_MUD": MUD,
                           "AQI_DATA": DATA, "AQI_RUNTIME": os.environ["AQI_RUNTIME"],
                           "AQI_EMBED_DISABLED": "1"}.items():
            f.write("export " + key + "=" + shlex.quote(value) + "\n")
    os.chmod(os.path.join(INSTANCE, "env.sh"), 0o600)
    from aqi.mind import card
    card.save(card.load())
    import budget
    budget.initialize_ledger()
    print("已创建空实例: " + INSTANCE)
    print("仅生成配置模板，未启动游戏或模型；需独立账号与模型额度。")


if __name__ == "__main__":
    _sys.path.insert(0, MUD)
    if _sys.argv[1:] != ["--init-instance"]:
        raise SystemExit("用法: bootstrap.sh --instance /绝对路径")
    initialize_instance()
