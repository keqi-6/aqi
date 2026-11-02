# 阿栖

一个在《北大侠客行》里活着、同时在 QQ 群里说话的 AI。

> **代码与运行态是事实，文档只是索引。** 这里不记"现在跑到哪、有几项测试"——那些会过期。
> 想知道现状：看代码、`git log`、`python3 mud/svc.py status`。

## 跑起来（本机）

```bash
bash boot_all.sh        # 全量拉起
bash ops.sh status      # 体检
bash ops.sh restart     # 重启
```

启动顺序与依赖都在脚本里，别照文档猜。

## 在电脑上写代码

```bash
git clone git@github.com:keqi-6/aqi.git   # 私有库，需要权限
cd aqi
export AQI_ROOT=$PWD AQI_MUD=$PWD/mud
export AQI_DATA=$(mktemp -d) AQI_EMBED_DISABLED=1

python3 mud/tests/test_core.py
for t in mud/aqi2/tests/test_*.py; do python3 "$t"; done
```

通过标准就是**全绿**；不写数量，数字会过期。CI 跑的是同一组命令（`.github/workflows/test.yml`）。

跑 MUD 身体需要自己的 `mud_creds.json`（不入库），入口看 `mud/svc.py` 与 `v2/README.md`。
全栈（QQ + 游戏）依赖 Linux QQ / NapCat / AstrBot / Xvfb，都不在仓库里；怎么接线看 `boot_all.sh` 和 `/opt/astrbot`。

## 目录

| 路径 | 是什么 |
|---|---|
| `mud/aqi/` | 旧内核：身体 / 记忆 / 心智 / 社交 |
| `mud/aqi2/` | CLI 身体：观察 → 解析 → 动作 → 学习 |
| `v2/` | 干净的独立重写（身体 + CLI），见 `v2/README.md` |
| `plugins/`、`patches/` | AstrBot 插件与第三方补丁 |
| `configs/` | AstrBot 配置模板 |
| `data/`、`mud/*.json` | 运行态，不入库 |

端口、日志、配置项一律以代码和配置为准，本文不抄。

## 文档

| 文件 | 用途 |
|---|---|
| `AGENTS.md` | 改代码前的规则（学习门槛、真相源、禁止项），**先读这个** |
| `mud/REQUIREMENTS_LEDGER.md` | 需求、历史、决策与实验记录 |
| `DEV.md` | 跨设备与依赖：什么能跑、什么不入库 |
| `TAKEOVER.md` | 2026-10-28 的接手快照，只作历史参考，不要当现状 |
