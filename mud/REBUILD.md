# 阿栖重建章程

## 起点

**v1（`mud/aqi/`）不归档，是重构对象。** 它承载身体、记忆、心智、社交，生产链仍在用它。

重建从 MUD CLI 的**原始回显**开始：用 CLI 取代 MCP，因为 CLI 拿到的是完整 raw，信息不丢。

**已否决**：把 DSH 会话当作她的心智（`v2/`，成本过高），以及在 `aqi2/` 里自建一整套能力层（世界/身体/记忆/心智）——后者产生了 1360 行无人调用的死层。

## raw 与解析的边界（硬规则）

- **游戏 raw 必须进决策上下文**：她读游戏自己说的话，读的是散文，不是解析器摘要。`aqi/mind/mind.py:110`「不把 raw 全灌进 prompt」是**错误**的，要改。
- **解析层只做三件事**：①回包边界（提示符框定）②三态（成功 / 明确失败 / 未知）③会被判分的数字（气血、水、食、钱、背包件数）。
- **解析层不做语义猜测**：不从散文推断房间名、出口、物品身份、NPC 意图。`aqi/world/map.py:305-322` 的停用词表 + 正则房间名推断属于**越界**，退役。

依据：`v2/parse.py:21` 的 Frame 保留 `raw`（正确做法）；`airi@927d1fa` 的 `status.ts:29-36` 是 formatter 不是 parser，且 Minecraft 只有协议没有 raw，不能拿来佐证文字 MUD。raw vs 仅解析结果的对照实验已在往期会话做过。

## 不可违背

1. CLI raw 是事实入口
2. 先 Observation，后世界/身体；先事实，后需求/意图/动作
3. 源码只做先验假设，实际以游戏反馈为准
4. 不强制行为；只通过需求、记忆、知识、习惯、候选权重影响
5. 群聊/游戏两个界面，同一个自我；操作不互相抢占
6. 测试不写 production 数据

## 目标分层

两级，边界是「怎么和世界说话」vs「怎么想」。**能力层不在 `aqi2` 里重建。**

```
mud/aqi2/          身体的边界（目标应用层）
  transport/       CLI 连接、登录、发送、提示符 framing
  observe/         raw → Observation（保留 raw）
  cli*.py          CLI 身体与常驻服务
  catalog/         命令目录

mud/aqi/           能力层（v1，就地重构）
  world/           房间、物品、容器、水源、睡眠点、条件
  body/            水/食物/气血/精神/精力/伤势
  memory/          事件/事实/教训/技能/配方/自我
  mind/            需求、意图、候选权重、判断
  social/          QQ 人格、关系、群聊
  game/            循环与结果契约
```

禁止：在 `mud/aqi2/` 下新建 `world/ body/ memory/ mind/ social/ app/ loop/`（历史死层，见 `aqi2/loop.py` 自述 TEST ONLY）。

## 第一阶段验收

- `look/hp/i/score/jq/time/look item` 全部有结构化 Observation
- 用真实 capture 做 fixture
- `drink/eat/fill/sleep` 的 before/after 与回显能进入结果契约
- 无行为强制

## 迁移策略

**逐块重构，不是重写。** 生产链保持可跑：

```
mud/daemon.sh → mud/aqi2/cli_brain.py → mud/brain.py → aqi.*
```

- `aqi2` 吸收的是「怎么和世界说话」：传输、登录、raw、提示符、三态。
- `aqi` 的能力层就地改，哪块烂改哪块；不要求「先建好 aqi2 再搬」。
- 旧 `brain.py` 直接跑已停（`mud/brain.py:454` guard），但**它仍是决策体**，由 `cli_brain.py` 调用——不要误以为它已退役。
- 旧 `aqi2` 自建层（`loop/app/session/persist/mind/ask/context/stagnation/learn` 等 18 文件）确认无人调用后删除，连带停用依赖它们的 7 个测试；其余 `aqi2/tests/` 测的是 `aqi`，**不可连带删**。
