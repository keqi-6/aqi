# 阿栖重建章程

## 起点

旧实现归档在 Git 历史中，保留参考，但不再扩展。
重建从 MUD CLI 的**原始回显**开始。

## 不可违背

1. CLI raw 是事实入口
2. 先 Observation，后世界/身体；先事实，后需求/意图/动作
3. 源码只做先验假设，实际以游戏反馈为准
4. 不强制行为；只通过需求、记忆、知识、习惯、候选权重影响
5. 群聊/游戏两个界面，同一个自我；操作不互相抢占
6. 测试不写 production 数据

## 目标分层

```
aqi2/
  transport/   CLI 连接、登录、发送、提示符
  observe/     raw → Observation
  world/       房间、物品、容器、水源、睡眠点、条件
  body/        水/食物/气血/精神/精力/伤势
  memory/      事件/事实/教训
  mind/        稳态需求、意图、候选权重
  actions/     动作契约、执行、结果
  feedback/    从结果学习
  social/      QQ
  app/         循环入口
```

## 第一阶段验收

- `look/hp/i/score/jq/time/look item` 全部有结构化 Observation
- 用真实 capture 做 fixture
- `drink/eat/fill/sleep` 的 before/after 与回显能进入结果契约
- 无行为强制

## 迁移策略

新代码只依赖 `aqi2`；旧 `aqi` 不 import。
旧游戏 loop 已停止，避免重建期间继续写运行态。
