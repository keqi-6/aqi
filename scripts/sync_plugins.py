#!/usr/bin/env python3
"""把 AstrBot 宿主插件同步成仓库状态：备份 → 只覆盖有差异的文件 → md5 校验。

为什么需要它：宿主插件是**复制件不是 symlink**（02 §6），而 bootstrap 用的是
`[ -d 目标 ] || cp -r`——目标一旦存在就永不更新。于是宿主副本会停在某个旧版本：
实例：宿主 persona_live 曾长期指向已删除的 mud/aqi2/cli_brain.py，而仓库早已改成
mud/aqi/cli_brain.py。本脚本就是那个"更新"入口。

做法与取舍：
- **不删宿主的文件**。宿主多出来的文件只报告、不删除：既避开 01 §7 的 `rm -rf` 禁令，
  也避免把宿主现场的运行期文件（日志、缓存、账号态）当成仓库残留删掉。
- **覆盖前备份**到 `<ASTRBOT>/data/plugin_backups/<插件>-<时间戳>/`，只备份要覆盖的文件。
- **只写有差异的文件**：md5 相同就不动，避免无谓改 mtime（AstrBot 会按 mtime 决定要不要重载）。
- 第三方插件**缺失才 clone**，已存在的只报告"未受控"——上游要升版是另一个决定，
  不在这里悄悄覆盖。

用法：
    python3 scripts/sync_plugins.py            # 同步
    python3 scripts/sync_plugins.py --check    # 只报告，不改任何文件；有差异时退出码 1
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

SKIP_DIRS = {"__pycache__", ".git", ".pytest_cache", "node_modules"}
SKIP_SUFFIX = (".pyc", ".pyo")


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def iter_files(base):
    """返回 base 下所有文件（相对路径），跳过缓存与版本库目录。"""
    out = []
    for cur, dirs, files in os.walk(base):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if f.endswith(SKIP_SUFFIX):
                continue
            full = os.path.join(cur, f)
            out.append(os.path.relpath(full, base))
    return sorted(out)


def backup(host_plugin_dir, name, rel, backup_root, stamp):
    """把要被覆盖的文件备份一份；返回备份路径（失败返回 None）。"""
    src = os.path.join(host_plugin_dir, rel)
    if not os.path.exists(src):
        return None
    dst = os.path.join(backup_root, f"{name}-{stamp}", rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)
    return dst


def sync_plugin(name, src_dir, host_dir, backup_root, stamp, check):
    """把 src_dir 同步到 host_dir。返回 (变更列表, 多余文件, 失败列表)。"""
    changed, extras, failures = [], [], []
    wanted = set(iter_files(src_dir))

    host_plugin = os.path.join(host_dir, name)
    for rel in sorted(wanted):
        s = os.path.join(src_dir, rel)
        d = os.path.join(host_plugin, rel)
        need = True
        if os.path.exists(d):
            try:
                need = md5(s) != md5(d)
            except OSError as e:
                failures.append(f"{name}/{rel}: 读不了（{e}）")
                continue
        if not need:
            continue
        changed.append(rel)
        if check:
            continue
        os.makedirs(os.path.dirname(d) or host_plugin, exist_ok=True)
        if os.path.exists(d):
            backup(host_plugin, name, rel, backup_root, stamp)
        shutil.copy2(s, d)
        if md5(s) != md5(d):
            failures.append(f"{name}/{rel}: 写入后 md5 不一致")

    if os.path.isdir(host_plugin):
        extras = sorted(set(iter_files(host_plugin)) - wanted)
    return changed, extras, failures


def load_third_party(root):
    path = os.path.join(root, "configs", "plugins.json")
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return dict(data.get("third_party") or {})


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    check = "--check" in argv or "-n" in argv
    unknown = [a for a in argv if a not in ("--check", "-n")]
    if unknown:
        print(f"未知参数: {' '.join(unknown)}", file=sys.stderr)
        print("用法: sync_plugins.py [--check]", file=sys.stderr)
        return 2

    root = os.environ.get("AQI_ROOT") or os.path.dirname(
        os.path.dirname(os.path.abspath(__file__)))
    host = os.environ.get("ASTRBOT_DIR", "/opt/astrbot")
    host_dir = os.path.join(host, "data", "plugins")
    backup_root = os.path.join(host, "data", "plugin_backups")
    stamp = time.strftime("%Y%m%d-%H%M%S")

    repo_plugins_dir = os.path.join(root, "plugins")
    if not os.path.isdir(repo_plugins_dir):
        print(f"找不到仓库插件目录: {repo_plugins_dir}", file=sys.stderr)
        return 1
    if not os.path.isdir(host_dir):
        if check:
            print(f"⚠ 宿主插件目录不存在: {host_dir}")
            return 1
        os.makedirs(host_dir, exist_ok=True)

    names = sorted(d for d in os.listdir(repo_plugins_dir)
                   if os.path.isdir(os.path.join(repo_plugins_dir, d)))

    total_changed, total_extra, all_failures = 0, 0, []
    print(f"{'[检查] ' if check else ''}仓库插件 → {host_dir}")
    for name in names:
        changed, extras, failures = sync_plugin(
            name, os.path.join(repo_plugins_dir, name), host_dir,
            backup_root, stamp, check)
        total_changed += len(changed)
        total_extra += len(extras)
        all_failures.extend(failures)
        if not changed and not extras and not failures:
            print(f"  {name:34s} 已一致")
            continue
        print(f"  {name:34s} 需更新 {len(changed)} 个文件"
              + (f"，宿主多出 {len(extras)} 个（保留未删）" if extras else ""))
        for rel in changed:
            print(f"      {'差异' if check else '覆盖'}: {rel}")
        for rel in extras[:5]:
            print(f"      仅宿主有（未删）: {rel}")
        if len(extras) > 5:
            print(f"      …另有 {len(extras) - 5} 个仅宿主有的文件")
        for f in failures:
            print(f"      ❌ {f}")

    third = load_third_party(root)
    missing = []
    if third:
        print("第三方插件（缺失才 clone，已存在的受上游版本控制、这里不覆盖）")
        for name, url in sorted(third.items()):
            target = os.path.join(host_dir, name)
            if os.path.isdir(target):
                print(f"  {name:34s} 已安装")
            else:
                missing.append(name)
                print(f"  {name:34s} 缺失"
                      + ("" if check else " → 克隆中…"))
                if not check:
                    r = subprocess.run(["git", "clone", "-q", "--depth", "1", url, target],
                                       capture_output=True, text=True)
                    if r.returncode == 0:
                        print(f"      已克隆 {url}")
                    else:
                        all_failures.append(f"{name}: clone 失败 {r.stderr.strip()[:120]}")
                        print(f"      ❌ clone 失败")

    patcher = os.path.join(root, "patches", "apply_linxi_fixes.py")
    if missing and os.path.exists(patcher) and not check:
        # 刚 clone 的上游是干净的，仓库补丁要重打（脚本幂等）。
        subprocess.run([sys.executable, patcher], capture_output=True, text=True)
        print("  已重打 linxi 补丁")

    if all_failures:
        print(f"\n失败 {len(all_failures)} 项：")
        for f in all_failures:
            print(f"  {f}")
        return 1
    if check:
        if total_changed:
            print(f"\n有 {total_changed} 个文件与仓库不一致（未改动）。运行不带 --check 以同步。")
            return 1
        print("\n全部一致。")
        return 0
    if total_changed:
        print(f"\n已同步 {total_changed} 个文件；备份在 {backup_root}/<插件>-<时间戳>/")
    else:
        print("\n无需改动。")
    if total_extra:
        print(f"宿主另有 {total_extra} 个文件不在仓库里，已保留未删（想清理请手工确认）。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
