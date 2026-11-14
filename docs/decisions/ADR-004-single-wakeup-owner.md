# ADR-004：群聊时机只由一个唤醒器负责；AngelHeart 已移除，不再装回

- **状态**：已采纳
- **日期**：2026-11-14
- **来源**：用户 11-14 原话「最后那个需要我定的差异，可能被删了，你去查查」；台账
  `docs/archive/2026-11-03-ledger.md` §86（2026-10-29）；commit `b43aa7d`。

## 背景

2026-10-27 `b43aa7d`「接入 AngelHeart 接管群聊时机」把第三方插件 AngelHeart
（`astrbot_plugin_angel_heart`）接成群聊发言时机的唯一判断者，同时把
`persona_live.group_live` 停成空实现，避免两套抢话。

宿主侧确实装过并调过参：`/opt/astrbot/data/config/astrbot_plugin_angel_heart_config.json`
（2026-10-27 12:44）里的 `waiting_time=5`、`secretary_debounce_time=1.0` 与仓库快照
`patches/angel_heart_config.json` 的 `20`／`20` 不同，说明它当时在真用。

但到 2026-10-29，台账 §86 已记「AngelHeart/livingmemory **不在插件目录**」，且当时的
漂移检查把「AngelHeart/livingmemory 意外存在」列为异常——即预期就是不存在。
**没有任何 commit、ADR 或台账条目记录过这个删除决定**，它是在宿主侧静默发生的。

同期实际生效的唤醒器是 `linxi`（`astrbot_plugin_smart_wakeup`）的概率唤醒：
宿主 `linxi_config.json` 里 `basic.probability_wakeup = true`，其
`_check_probability_wakeup` 在消息处理链上被调用。

仓库侧留下了半截残留：`scripts/bootstrap.sh` 的 `EXT` 仍会克隆 AngelHeart、
`patches/apply_angel_heart_fixes.py` 与 `patches/angel_heart_config.json` 仍指向它、
`scripts/install_plugins.sh` 的唯一职责就是装它。

## 选项

**A. 装回 AngelHeart，按 `b43aa7d` 的原设计接管群聊时机。**
风险明确：`scripts/install_plugins.sh` 最后一版自己写着「不要同时开 linxi 的概率唤醒和
本插件，会重复回复」。而宿主 linxi 的概率唤醒当前是开的，装回即构成重复回复。
且 `bootstrap.sh` 会在新机器上自动克隆它——不装回这个决定，等于把重复回复预置进部署流程。

**B. 保持删除，把"只有一个唤醒器"写成不变量，并清掉仓库残留。**
群聊时机由宿主 linxi 的概率唤醒决定；`persona_live` 只做记录、人格注入与后处理，
`group_live` 保持空实现。

## 决定与后果

选 **B**。

- **不变量**：同一时刻只能有一个组件决定「这条要不要接话」。两个唤醒器并存 =
  重复回复（`b43aa7d` 与 `install_plugins.sh` 的警告都指向同一件事）。换唤醒器必须
  先关掉旧的，不能"先开新的再看看"。
- `persona_live.group_live` 继续是空实现，并在 docstring 里写清现在由谁触发，
  避免下一个人照着旧注释去找 AngelHeart。
- 清掉仓库残留：`scripts/bootstrap.sh` 的 `EXT` 条目、`patches/apply_angel_heart_fixes.py`、
  `patches/angel_heart_config.json`、`scripts/install_plugins.sh`。
- 宿主上那份 `astrbot_plugin_angel_heart_config.json` 不再被任何插件读取，属运行态残留，
  不删也不迁移；要恢复 AngelHeart 应按新 ADR 重来，不是复用旧配置。
- 本 ADR 只记录"不装回"，不评价 AngelHeart 本身好不好。`docs/reference/ecosystem.md`
  仍把它列为候选参考（`77ee3aa`，4 状态机 + 轻重双模型核），读它做设计参考不受影响。
