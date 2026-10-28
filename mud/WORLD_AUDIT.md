# 世界模型审查

## 现有实现

- `aqi/core/worlds.py`：有 SELF/QQ/MUD/BRIDGE 文本，`context(surface)` 可生成两套世界说明。
- `selfstate`：同时记录 `mud` 和 `qq` 两块。
- `bus/store`：事件有 source，事实/记忆有 world。
- `surface.py`：事后正则检测“问群友游戏路/水源”。

## 问题

1. **世界说明没有真正进入 QQ 决策**
   - persona 只注入一句「你只有一个自己…」，没有注入完整的“QQ 里只能说话、不能走路/喝水/问 NPC”。
   - 完整 `worlds.context("qq")` 存在，但没被 QQ 使用。

2. **没有结构化的“世界能力”**
   - 代码知道 `source`，但不知道一个动作属于哪个世界。
   - 所以“问群友水源”只能靠事后正则网，不能从行动边界上判断。

3. **自我状态没有显式界面**
   - `selfstate` 有 mud/qq 数据，但没声明“当前界面是 QQ，身体仍在 MUD”。

4. **记忆来源标签不完整**
   - `worlds.source_label` 只用在“群里听说的”上下文，未用于自我回忆。

## 修改原则

- 不新增世界模块；扩展现有 `aqi/core/worlds.py`。
- 世界模型只做**能力/边界/来源**，不做剧情。
- persona 注入完整世界视角；游戏侧继续用 `worlds.context("mud")`。
- 事后 `surface` 正则保留为兜底，不再作为唯一机制。

## 验收

- QQ 上下文明确：身体在 MUD，QQ 只能说话。
- 结构化 `can(action, surface)` 能判断游戏动作不能在 QQ 做。
- 世界说明与 `selfstate` 的 mud/qq 一致。
