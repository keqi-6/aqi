# 北大侠客行 · 游戏底层模型（源码核对）

> 依据：侠客行 mudlib 源码（xkx2001，pkuxkx 的上游）。**所有结论标注出处，不猜。**
> 校对时间：2026-10-27

## 一、状态字段（`cmds/usr/hp.c`）

`hp` 输出的是数值，不是文字状态：

| 字段 | 含义 | 备注 |
|---|---|---|
| jing / eff_jing | 精 / 有效精 | eff_jing 可恢复，jing 是上限内的当前值 |
| jingli / max_jingli | 精力 | 干活、赶路消耗 |
| qi / eff_qi | 气 / 有效气 | 受伤扣 eff_qi，eff_qi<0 即死 |
| neili | 内力 | |
| **food / max_food** | 食物 | **每 tick -1** |
| **water / max_water** | 饮水 | **每 tick -1** |
| potential / combat_exp | 潜能 / 经验 | |

`max_food_capacity() = max_water_capacity() = query_weight() / 200`（`feature/damage.c`）

## 二、生存循环（`feature/damage.c: heal_up`）

```c
if( my["water"] > 0 ) my["water"] -= 1;
if( my["food"]  > 0 ) my["food"]  -= 1;
if( my["water"] < 1 && userp(this_object()) ) return update_flag;  // 提前返回
if( my["food"]  < 1 && userp(this_object()) ) return update_flag;  // 提前返回
... 之后才恢复 jing / qi
```

**结论：food 或 water < 1 时，精和气完全不再恢复。**
这就是“极度疲倦、走不动路”的真正原因——不是累了，是饿着渴着。

## 三、死亡与昏迷（`inherit/char/char.c: heart_beat`）

```c
if( eff_qi < 0 || eff_jing < 0 )  die();          // 死亡
if( qi < 0 || jing < 0 || jingli < 0 ) unconcious();  // 昏迷
```

死亡后：`ghost=1`，移到 `DEATH_ROOM`，`reincarnate()` 才恢复。

## 四、吃喝机制

### 喝（`feature/liquid.c: do_drink`）
- 条件：容器 `liquid/remaining > 0`，且玩家未喝饱（`water < max_water_capacity`）
- 效果：`remaining-1`，`water+30`，`jingli+5`
- 失败提示：`"...已经被喝得一滴也不剩了"` / `"...是空的"`
- 成功提示：`"$N拿起...咕噜噜地喝了几口..."`

### 装水（`feature/liquid.c: do_fill`）
- 条件：**房间** `query("resource/water")` 为真
- 失败提示：`"这里没有地方可以装水"`
- 成功提示：`"$N将...装满清水"`，`remaining = max_liquid`

### 吃（`feature/food.c: feed_ob`）
- 条件：`food_remaining > 0`，且未吃饱
- 效果：`food += food_supply`，`jingli += food_supply/5`
- 失败提示：`"...已经没什么好吃的了"` / `"你已经吃太饱了"`

## 五、睡眠（`cmds/std/sleep.c`）
- 需要房间 `sleep_room`（客栈/丐帮），或丐帮弟子
- 客栈 `hotel` 需先付钱（`rent_paid`）
- `night_room` 要求游戏内是夜晚
- 战斗中不能睡

## 六、会出现的情况清单（新手村可预期）

| 情况 | 触发条件 | 应对 |
|---|---|---|
| 渴 | water 每 tick -1 | `fill` + `drink` |
| 饿 | food 每 tick -1 | `get` 食物 + `eat` |
| 疲倦 | food 或 water < 1 | 先解决饥渴，否则永远不恢复 |
| 昏迷 | qi/jing/jingli < 0 | 等待苏醒，避免再受伤 |
| 死亡 | eff_qi < 0 | 变鬼魂，去 DEATH_ROOM |
| 走不动 | 饥渴叠加 | 同上 |
| 被收费 | 客栈 hotel | 先付 rent |

## 七、对实现的修正（推翻旧设计）

| 旧做法 | 错在哪 | 改成 |
|---|---|---|
| 用文本关键词判断“渴/饿” | 游戏是**数值制**，文本只是提示 | 解析 `hp` 的 food/water 数字 |
| 把“疲倦”当独立状态 | 它是饥渴的**结果** | 饥渴 < 1 时优先补 |
| 用 `咕噜噜` 之类判断成功 | 应该用 `hp` 数值差分 | water/food 上升即成功 |
| 生存任务单步 | 实际是**多步链**：fill→drink / get→eat | 技能宏 |
