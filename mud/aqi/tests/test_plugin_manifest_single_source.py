"""宿主插件清单只有一个真相源：configs/plugins.json。

历史：清单原来硬编码在 `scripts/bootstrap.sh` 的 `EXT` 关联数组里。要做"把宿主副本
同步成仓库状态"时，同步脚本也需要同一份清单——直接抄一份就是第二个真相源，改地址
时必然只改一处。所以抽成 JSON，`bootstrap.sh`（用 python3 读）与
`scripts/sync_plugins.py` 共用。

这条测试守住：
1. configs/plugins.json 是合法 JSON 且有 third_party 段；
2. bootstrap.sh 不再硬编码插件 git 地址（不许退回 `${!EXT[@]}` 那种写法）；
3. 两个消费方都在读这个文件。
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
MANIFEST = os.path.join(ROOT, "configs", "plugins.json")


def test_manifest_is_valid_json():
    assert os.path.exists(MANIFEST), "configs/plugins.json 不见了"
    with open(MANIFEST, encoding="utf-8") as f:
        data = json.load(f)
    third = data.get("third_party")
    assert isinstance(third, dict) and third, "third_party 必须是非空字典"
    for name, url in third.items():
        assert re.match(r"^[A-Za-z0-9_.-]+$", name), f"插件名不合法: {name}"
        assert url.startswith("https://github.com/"), f"{name} 的 URL 不像 GitHub 仓库: {url}"


def test_bootstrap_does_not_hardcode_plugin_urls():
    """bootstrap 只许读清单，不许自己再存一份地址。"""
    src = open(os.path.join(ROOT, "scripts", "bootstrap.sh"), encoding="utf-8").read()
    assert "declare -A EXT" not in src, "bootstrap.sh 又硬编码了 EXT 清单"
    assert "configs/plugins.json" in src, "bootstrap.sh 应该从 configs/plugins.json 读清单"
    urls = re.findall(r"https://github\.com/[\w.-]+/[\w.-]+", src)
    assert not urls, "bootstrap.sh 里出现了写死的插件仓库地址: " + ", ".join(urls)


def test_sync_script_reads_manifest():
    src = open(os.path.join(ROOT, "scripts", "sync_plugins.py"), encoding="utf-8").read()
    assert "configs" in src and "plugins.json" in src
    assert "third_party" in src


if __name__ == "__main__":
    test_manifest_is_valid_json()
    test_bootstrap_does_not_hardcode_plugin_urls()
    test_sync_script_reads_manifest()
    print("插件清单单一真相源 ok")
