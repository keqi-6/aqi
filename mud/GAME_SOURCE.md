# 北大侠客行源码对照（参考）

源码仓库：https://github.com/ly19811105/pkuxkx-utf8

说明：这是公开 mudlib，**不保证与当前服务器完全同版本**。
源码只用于形成假设；实际数值/规则以游戏内 `hp/look/命令反馈` 为准。

## 水

`feature/liquid.c`

```lpc
int do_drink(string arg)
{
    if (!query("liquid/remaining"))
        return notify_fail("...是空的。");
    if (me->query("water") >= me->max_water_capacity())
        return notify_fail("你已经喝太多了...");
    add("liquid/remaining", -1);
    me->add("water", 30);
}
```

要点：

- 每次喝水：`water + 30`，容器 `liquid/remaining - 1`
- 上限是 `max_water_capacity()`
- 容器空：不能喝
- 满了：不能喝

`do_fill`：

```lpc
if (!environment(me)->query("resource/water"))
    return notify_fail("这里没有地方可以装水。");
...
set("liquid/type", "water");
set("liquid/remaining", query("max_liquid"));
```

要点：

- **只有房间 `resource/water` 才能 fill**
- 不是“知道水源”就能在任何地方 fill
- fill 会覆盖容器里原有液体

## 食物

`feature/food.c`

```lpc
if ((int)me->query("food") >= (int)me->max_food_capacity())
    return notify_fail("你已经吃太饱了...");
me->add("food", query("food_supply"));
```

要点：

- 每次吃：`food += food_supply`
- 上限 `max_food_capacity()`
- 食物有 `food_remaining`/`amount`，会吃完
- 吃/喝可能 `start_busy`，战斗中更明显

## 睡眠

`cmds/std/sleep.c`

```lpc
if ((me->query("neili")<0)||(me->query("jingli")<0))
    return notify_fail("你精血不足...");
if ((me->query("jing")<0)||(me->query("qi")<0))
    return notify_fail("你精气不足...");
if (!(where->query("sleep_room")) || where->query("no_sleep_room"))
    return notify_fail("这里不是你能睡的地方！");
if (where->query("hotel") && !me->query_temp("rent_paid"))
    return notify_fail("先付钱后再来睡");
if (me->query_condition("sleep") != 0)
    return notify_fail("你刚在三分钟内睡过一觉...");
```

醒来：

```lpc
me->set("qi", me->query("eff_qi"));
me->set("jing", me->query("eff_jing"));
me->add("neili", ...);
```

要点：

- 睡眠不是“看到床”就够：房间要有 `sleep_room`，且不能 `no_sleep_room`
- 客栈要付租
- 有 `sleep` condition，约 3 分钟冷却
- 睡眠恢复 `qi/jing/neili`，**不恢复 water/food**
- 疲劳/精血不足时甚至不能入睡

## 伤势/异常

`include/condition.h`

条件分三类：

- `poison` 毒
- `disease` 疾病
- `injure` 创伤

`kungfu/condition/bleeding.c`：

```lpc
int damage = 300;
ratio = me->query("pokong/bonus"); // 上限 10
me->receive_wound("qi", damage * ratio, ...);
if (me->query("eff_qi") < 500) me->unconcious();
```

要点：

- 流血是持续 `condition`，每 tick 扣 `qi`
- `eff_qi < 500` 会昏迷
- 毒/病/伤不是同一个“健康”数值，而是不同 condition
- 这些状态会影响能否行动、能否睡、战斗风险

## 对阿栖的直接含义

1. **水/食物是绝对值和容量，不是单纯百分比**
   - 喝水 +30，不是“按比例补满”
   - 容器有 `remaining`
   - 食物有 `supply`

2. **fill 需要房间 `resource/water`**
   - “已知水源”只说明地点，不说明当前房间能 fill
   - 不能用旧地点知识替代当前房间事实

3. **睡眠是房间能力 + 冷却 + 身体条件**
   - `bed_here` 文本判断不够
   - 睡着恢复 qi/jing，不恢复饥渴
   - 刚睡过、精血不足、客栈没付钱都可能失败

4. **伤势/毒/病是持续条件**
   - 不是“血条低”一个数
   - 流血会持续掉 qi
   - 中毒/疾病/创伤有不同处理方式

5. **源码只是假设**
   - 服务器版本可能不同
   - 必须用 `hp/look/命令回显` 验证
   - 失败反馈要写回 belief/effects，而不是硬编码源码数值

## 接下来要改的模型

- `body`：water/food 绝对值 + capacity；container remaining；qi/jing/neili
- `conditions`：poison/disease/injure 的分类、持续时间、每 tick 效果
- `sleep`：房间能力、冷却、付费、恢复 qi/jing
- `effects`：从真实反馈学“动作 → 状态变化”，源码只做初始假设
- `homeostasis`：驱力来自这些真实状态，继续只影响权重，不执行动作
