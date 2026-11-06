# CLI 观测能力清单

> **历史探针（14 条命令），不是全量。** 完整审计见 `REQUIREMENTS_LEDGER.md` §11；  
> 命令表以 `commands_names.txt` 为准（139 个，另有 `localmaps`/`hpbrief` 实测补充），  
> `help cmds` 是 161 个帮助主题，不是命令表。

探针：`cli_probe.py`（只读安全命令）
原始数据：`/opt/qqbot/data/cli_capture/20261028-084448.jsonl`

## 已抓到

| 命令 | 回显长度 | 能拿到的 |
|---|---:|---|
| `look` | 576 | 房间名、描述、出口、NPC、地上物、天气/季节 |
| `hp` | 540 | 水/食物/气血/精神/精力/上限、状态文字 |
| `i` | 1074 | 背包物品、装备槽、负重、食物/容器 |
| `score` | 1064 | 存款、属性、经验、杀生/死亡、门派、年龄、性别等 |
| `skills` | 16 | “没有学会技能”或技能列表 |
| `jq` | 13 | 当前任务文本 |
| `time` | 640 | 北京时间、修炼周 buff、天干地支 |
| `localmaps` | 2100 | 游戏画的 ASCII 地图 |
| `look hulu` | 125 | 容器类型/用途；**空的时候没有容量行** |
| `look ye guo` | 100 | 食物类型；没有精确 food_supply |
| `help drink` | 30 | `drink <容器id>` 机制 |
| `help sleep` | 2 | 空（没有帮助文本） |

## 关键结论

### 能直接知道

- 房间：名称、描述、出口、NPC、地上物、天气
- 身体：水/食物/气血/精神/精力/上限
- 背包/装备/负重
- 存款、经验、属性、门派、年龄
- 任务文本
- 游戏时间/修炼 buff
- 地图 ASCII
- 容器/食物类型与用途

### 只能通过动作反馈知道

- 喝水：`hp` 水值变化 + `drink` 回显
- 吃饭：`hp` 食物变化 + `eat` 回显
- 装水：`这里没有地方可以装水` / `装满清水`
- 睡觉：`一觉醒来` / `这里不是你能睡的地方` / `三分钟内睡过`
- 容器剩余：空容器 `look` 不显示容量行；满/半满才显示
- 毒/病/伤：`hp` 状态文字、战斗/持续掉血回显
- 冷却：失败文本

### 仍然抓不到

- 精确 `food_supply`、`max_food_capacity`（只能从吃前后学）
- 房间 `resource/water` / `sleep_room` 标志（只能从 fill/sleep 成败学）
- 睡眠精确冷却/时长
- 所有 condition 的完整列表/严重度（`hp` 只给“健康/疲倦”）
- NPC 意图、关系、记忆
- 服务器实际源码版本

## 对重建的含义

1. **CLI raw 是事实入口**
   - 保留原始回显
   - 每条命令单独解析
   - before/after `hp` 作为状态变化

2. **不要用源码常量替代反馈**
   - 源码只给 `drink +30`、`sleep_room`、`condition` 类型等假设
   - 实际以 `hp` delta、命令回显为准

3. **观察层要扩展**
   - `look`：desc/weather/items/npcs
   - `score`：存款/属性/经验
   - `i`：装备/负重/食物/容器
   - `time`：游戏时间/buff
   - `look item`：类型/用途/容量

4. **动作结果统一结构**
```
{
  cmd, raw, ok, error,
  before, after, changes,
  parsed_before, parsed_after
}
```

5. **重建顺序**
   - CLI capture/probe 完整化
   - body observation schema
   - world facts (room/fill/sleep/conditions)
   - mind needs from actual state
   - game loop only consumes facts
