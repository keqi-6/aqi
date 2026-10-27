# 代码地图（2026-10-27 精读后）

> 详细逐文件笔记：`docs/code-notes-mud.md`（26 项）、`docs/code-notes-infra.md`（123 行）、`docs/code-notes-astrbot.md`（75 行）

## 启动拓扑（顺序不可乱）

```
Xvfb :99 → QQ + NapCat(start.sh) → 嵌入服务 :8765 → AstrBot :6185/6199
        → session.py(mud.pkuxkx.net:8080) → keepalive / daemon / spont / panel :8770
```

- `brain.py` 在**模块导入期**读 `/opt/astrbot/data/cmd_config.json`，AstrBot 未就绪会直接崩
- `store.embed` 失败只降级（不阻塞）
- 改 `session.py` 前必须先停 `daemon` + `keepalive`（历史上三层同时 boot 导致连续密码错误）
- 一键：`bash /opt/qqbot/boot_all.sh`

## 内核（brain.py，551 行）

一个 `main()` 循环：观察 → 插件阶段 → 决策 → 执行 → 记账 → 落盘 `world.json`
- `body.Body` 是唯一出口（canon 归一化 + capture 切段 + parse 视图）
- `core.registry` 调度插件；`core.loop` 跑 stage_*
- 仍内联：jq 读取、worldmap 记录、objectives 匹配、预算、写日志——**下一步拆**

## 插件（plugins/）

| 插件 | 钩子 | 职责 |
|---|---|---|
| drives_policy | on_observe | 需求/目标/手段 |
| worldmap_memory | on_observe | 房间与路 |
| notable_facts | on_action | 价格/货物/NPC 话/提示 → store.notes |
| skills_memory | on_action | 技能成败 |
| affect_react | on_action | 情绪冲量 |
| anomaly_watch | on_tick | 状态异常 → 自省 |
| stage_retrieve/propose/select | stage_* | 候选动作的收集/成型/按经验排序 |
| stage_learn | stage_learn | 动作结果写回 actions |

钩子参数顺序（测试已锁）：
`on_observe(ctx,state,world)`、`on_tick(ctx,world,state)`、
`on_action(ctx,action,result,state,room,ok)`、`stage_*(ctx,state,world)`、
`stage_learn(ctx,state,world,action,result,ok)`

## 数据归属

`data/store.db`（唯一记忆：facts/events/skills/self/actions/notes）
`world.json`（游戏状态，brain 写）、`map.json`（worldmap）、`skills.json`（镜像）、
`objectives.json`、`policy.json`、`affect.json`、`self.md`、`state.json`（reflect3 写）

## 本轮精读发现并已修

1. **persona_live 人格注入从未生效**：`pick_sections` / `VOICE_ALWAYS` 未定义，异常被吞 → 已补实现 + 修 sys.path 时序
2. `body.snapshot` 产出 `items`，消费方读 `room_items` → 地上物品恒空 → 已双写
3. `effects.verdict` 把"无变化"算成功，污染动作计数 → 改为不算成功
4. `knowledge.contradict` 用 UPDATE 前的 conf 判 suspect → 改表达式
5. 疲惫恒为 0.25：`jingli or max_jingli` 且没有 max_jingli → 已修解析与计算
6. `route` 忽略 blocked → 已过滤
7. `session.py` IN 重建后 pos 不复位 → 已复位
8. `finish_login2` 无条件删 IN（会丢命令）→ 仅在重启会话时删
9. `svc.py` 缺名字时 TypeError → 已保护
10. `boot.sh` 无并发锁 → 已加 flock

## 仍未修（按优先级）

1. `persona_live`：bus 双写、people 温度三处叠加、`/去转转` 无锁（连点会两个 brain 驱动同一账号）
2. 预算漏计：`objectives.py` / `plan.py` 直接调 DeepSeek，不写 token 日志
3. LLM 配置块在 6 个文件里重复（brain/mind/objectives/plan/reflect3/spontaneous）
4. `people.json` / `objectives.json` / `affect.json` / `map.json` / `self.md` 未进 store
5. `brain.main()` 仍是 200 行大函数，需要继续拆成阶段插件
6. `session.py` 登录前 GBK 横幅按 UTF-8 解码（中文 prompt 匹配不可靠）
