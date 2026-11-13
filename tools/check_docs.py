#!/usr/bin/env python3
"""文档检查：断链、孤儿文档、快照标注、根目录脚本、正文里引用的仓库路径。

退出码 1 表示有错误；警告只打印，不影响退出码。
用法：python3 tools/check_docs.py
"""
import os
import re
import subprocess
import sys
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCHIVE = "docs/archive/"
SEEDS = ["README.md", "AGENTS.md", "CONTRIBUTING.md", "docs/README.md"]
SNAPSHOT_WORDS = ("不再维护", "已归档", "已冻结", "快照")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
CODE_RE = re.compile(r"`([A-Za-z0-9_./-]+\.(?:py|sh|md|json|ya?ml))`")
CMD_RE = re.compile(r"`(?:bash|sh|python3?)\s+([A-Za-z0-9_./-]+\.(?:sh|py))`")
TOP_LEVEL = ("mud/", "docs/", "scripts/", "plugins/", "configs/", "docker/",
             "skills/", "patches/", "emb/", "tools/")


def tracked(pattern):
    out = subprocess.run(["git", "-c", "core.quotepath=false", "-C", ROOT, "ls-files", pattern],
                         capture_output=True, text=True, check=True).stdout
    return [line for line in out.splitlines() if line]


def is_archive(path):
    return path.startswith(ARCHIVE)


def resolve(doc, link):
    link = link.split("#", 1)[0].split(" ", 1)[0].strip()
    if not link or link.startswith(("http://", "https://", "mailto:", "<")):
        return None
    if link.startswith("/"):
        return None
    return os.path.normpath(os.path.join(os.path.dirname(doc), urllib.parse.unquote(link)))


def main():
    docs = tracked("*.md")
    errors, warnings = [], []
    edges = {}

    for doc in docs:
        try:
            text = open(os.path.join(ROOT, doc), encoding="utf-8").read()
        except OSError as exc:
            errors.append(f"{doc}: 读不出来（{exc}）")
            continue

        edges[doc] = set()
        for raw in LINK_RE.findall(text):
            target = resolve(doc, raw)
            if target is None:
                continue
            if not os.path.exists(os.path.join(ROOT, target)):
                msg = f"{doc}: 断链 -> {raw}"
                (warnings if is_archive(doc) else errors).append(msg)
            elif os.path.isfile(os.path.join(ROOT, target, "README.md")):
                edges[doc].add(os.path.join(target, "README.md"))
            elif target.endswith(".md") and os.path.isfile(os.path.join(ROOT, target)):
                edges[doc].add(target)

        if is_archive(doc):
            head = text[:800]
            if not any(word in head for word in SNAPSHOT_WORDS):
                if doc.rstrip("/").endswith("README.md") or doc.count("/") == 2:
                    errors.append(f"{doc}: 快照缺少“不再维护/已归档/已冻结”标注（前 800 字）")

        if not is_archive(doc):
            # reference/ 里的 dossier 会引用上游仓库路径，只校验我们自己的代码目录
            prefixes = ("mud/", "tools/") if doc.startswith("docs/reference/") else TOP_LEVEL
            # decisions/ 是决策记录：docs/decisions/README.md 规定「只追加，不改旧条目」。
            # ADR 里必须能写「当时那个文件在哪」，哪怕它后来被删/被合并——那是历史事实，
            # 改成现状路径反而是伪造历史。所以 ADR 只要求路径在历史上存在过，
            # 不要求此刻存在。
            if doc.startswith("docs/decisions/"):
                continue
            for token in CODE_RE.findall(text):
                if token.startswith(prefixes) and not os.path.exists(os.path.join(ROOT, token)):
                    errors.append(f"{doc}: 引用的路径不存在 -> {token}")
            for token in CMD_RE.findall(text):
                if not token.startswith("/") and not os.path.exists(os.path.join(ROOT, token)):
                    errors.append(f"{doc}: 命令里的脚本不存在 -> {token}")

    # 可达性：活文档必须能从四个入口走到
    reachable = set(SEEDS)
    queue = [seed for seed in SEEDS if seed in edges]
    while queue:
        cur = queue.pop()
        for nxt in edges.get(cur, ()):
            if nxt not in reachable:
                reachable.add(nxt)
                queue.append(nxt)
    for doc in docs:
        if is_archive(doc) or not doc.startswith("docs/") or doc in reachable:
            continue
        errors.append(f"{doc}: 孤儿文档（从 README/AGENTS/CONTRIBUTING/docs/README 走不到）")

    # 根目录不许放脚本
    for path in tracked("*"):
        if "/" in path:
            continue
        if path.endswith((".py", ".sh")):
            errors.append(f"{path}: 根目录不放可执行脚本，移到 scripts/")

    for line in errors:
        print(f"ERROR {line}")
    for line in warnings:
        print(f"WARN  {line}")
    print(f"\n检查 {len(docs)} 篇 md：{len(errors)} 个错误，{len(warnings)} 个警告")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
