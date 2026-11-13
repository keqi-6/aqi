"""身体只能有一条 MUD 连接通路：CLI 长连接。

历史：曾经有第二条——写 `/tmp/mud_in.txt`、由 `mud/session.py` 转发、再靠
`sleep(0.4)` 轮询 `mud_session.log` 取回显。`boot.sh`/`finish_login2.py`/
`daemon.sh`/`keepalive.sh` 都在维护它，而 ADR-001 明令「不要第二身体」。
生产从不设 `AQI_MUD_CLI`（默认 `1`），所以那条路早就是**不可达的死代码**，
却仍然占着 Body 的一个分支、一个 sleep 轮询、和四个脚本里的条件判断。

R#26 已删除。这条测试防止它长回来。
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
MUD = os.path.join(ROOT, "mud")


def _read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def test_legacy_file_queue_implementation_is_gone():
    for rel in ("mud/session.py", "mud/finish_login2.py", "mud/boot.sh"):
        assert not os.path.exists(os.path.join(ROOT, rel)), \
            f"{rel} 是第二套 MUD 连接通路的一部分，不应存在"


def test_body_has_exactly_one_transport():
    src = _read("mud/aqi/body/body.py")
    # 不允许再有「没有 CLI 时走文件队列」的分支
    assert "_wait_prompt" not in src, "文件队列轮询仍存在"
    assert "mud_in.txt" not in src, "仍引用旧输入队列文件"
    assert 'AQI_MUD_CLI' not in src, "Body 不应再有第二通路的开关"
    # 必须有 CLI
    assert "MudCLI" in src and "self._cli = MudCLI()" in src


def test_no_sleep_polling_in_body():
    """02 §3：禁止 sleep 轮询推进。身体只能阻塞在真实 I/O 上。"""
    src = _read("mud/aqi/body/body.py")
    assert "while time.time() < end" not in src, "body 里仍有 sleep 轮询循环"


def test_shell_scripts_do_not_start_second_connection():
    for rel in ("mud/daemon.sh", "mud/keepalive.sh", "scripts/boot_all.sh", "scripts/ops.sh"):
        src = _read(rel)
        assert "session.py" not in src, f"{rel} 仍在启动旧 session 通路"
        assert "finish_login2" not in src, f"{rel} 仍在调用旧登录脚本"


def test_boot_sh_not_referenced_by_production_code():
    """删掉的文件不能被**生产调用点**留着。

    测试文件可以提到历史文件名（它们正是用来断言它不存在/不该回来），
    所以只扫生产代码与配置。
    """
    offenders = []
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "emb", "docs", "tests")]
        for name in files:
            if not name.endswith((".py", ".sh", ".json", ".yml", ".yaml")):
                continue
            full = os.path.join(base, name)
            try:
                src = open(full, encoding="utf-8").read()
            except Exception:
                continue
            if re.search(r"mud/boot\.sh", src):
                offenders.append(os.path.relpath(full, ROOT))
    assert not offenders, "生产代码仍引用已删除的 mud/boot.sh: " + ", ".join(sorted(offenders))


if __name__ == "__main__":
    test_legacy_file_queue_implementation_is_gone()
    test_body_has_exactly_one_transport()
    test_no_sleep_polling_in_body()
    test_shell_scripts_do_not_start_second_connection()
    test_boot_sh_not_referenced_by_production_code()
    print("单通路守卫 ok")
