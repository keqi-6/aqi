# /opt/qqbot/mud 代码笔记（逐行精读，只读不改）

阅读范围：任务清单 26 个文件（`skills.py` 已不存在，见第 26 节）+ `core/`（作为一致性基线）+ `plugins/`（作为调用方证据）。
阅读方式：逐行读完全文；调用方用 grep 核对。**注意：brain.py 在我阅读期间被改动（08:43 版 672 行 → 09:09 版 551 行），文中行号以 09:09 版为准，可能继续漂移。**

## 全局结论（跨模块）

1. **迁移未收口**：`knowledge`/`memories` 已是 core.store 适配器，原 `knowledge.jsonl`/`memories.jsonl` 已删除，但 `smoke.py` 仍以这两个文件为红灯依据 → 冒烟永远红。
2. **五处仍绕过 core.store**：`people.json`、`objectives.json`、`affect.json`、`map.json`（世界地图）、`self.md`（且双写），违反 architecture.md「要记住的东西都必须进 core.store」。
3. **两处双写**：`notable.save`（notes.jsonl + store）、`selfmodel.add`（self.md + store），两套口径且失败被吞。
4. **LLM 配置块复制 6 份**：`brain/mind/objectives/plan/reflect3/spontaneous` 各自 import 时读 `/opt/astrbot/data/cmd_config.json`，配置缺失即整体 ImportError。
5. **预算漏计**：只有 `mind.py` 与 `brain.py` 写 `/tmp/token_usage.jsonl`，`plan.py`、`objectives.py` 直接调 API 却不记账。
6. **键名契约断裂**：`body.snapshot` 产出 `items`，而 `worldmap/brain/mind` 读 `room_items` → 地上物品恒为空。

---

### 1. `status.py` — 把 hp 数值翻成状态词与建议动作
- **API**：`label(kind, value, maximum) -> str`（档位名或 `"unknown"`）；`snapshot(hp: dict) -> {food, water, fatigue, actions:[(动作, 权重)]}`。
- **数据**：无 IO；`BANDS` 常量硬编码（食物 0.10/0.40、饮水 0.11/0.18）。
- **调用**：`brain.py:301` 唯一调用，结果写 `st["status_words"]`，再被 `attention.candidates(hp_status=)`、`mind.decide` 消费；`label` 无外部调用。
- **风险**：`BANDS` 只有 food/water，传其它 kind 直接 KeyError；档位是 106 个样本的统计值而非游戏机制，换等级即失真；`fatigue` 与 `drives.困` 是两套"累"的判断。
- **耦合**：吃 `hp_num` dict 契约；与 `drives` 重复实现"缺水优先"，阈值一处用 20/300、一处用 logistic(0.45)。

### 2. `drives.py` — 内在需求强度的连续计算
- **API**：`compute(state, world, now=None) -> {口渴,饥饿,疲惫,好奇,想说话,困,惦记事}`（0~1）；`dominant(d) -> (名, 值)`（无调用者）。
- **数据**：无 IO；读 `state["hp_num"|"untried_exits"|"status_text"]`、`world["last_new_room_ts"|"last_talk_ts"|"objectives_pending"]`。
- **调用**：`plugins/drives_policy`（priority 20，on_observe）→ 写 `world["drives"]`。
- **风险**：`jl or mx`、`qi or mq` 把 0 当缺失（精力归零反而算出"不累"）；"困"用 `datetime.now()` 而非传入的 `now`，不可复现也无法回放测试；`state["untried_exits"]` 由 brain 临时塞入，非 state.py 契约字段。
- **耦合**：输出被 `policy.aims`、`mind.decide`、`spontaneous` 消费；中文键名是下游硬依赖。

### 3. `policy.py` — 规则数据化（条件 → 当前目标）
- **API**：`aims(state, drv, world=None) -> [{id, aim}]`；私有 `_val(state, drv, key, world)`。
- **数据**：`policy.json`，**每次调用重新 open**，无缓存。
- **调用**：`plugins/drives_policy`、`tests/test_core.py:41`。
- **风险**：`_val` 只认 `food_lt/water_lt/tired_gt/broke/_gt/_lt` 四种前缀，键写错（如 `hunger_lt`）静默返回 None → 规则永不命中且无日志；JSON 损坏被 `except` 吞成 `[]`，等于整轮没有目标。
- **耦合**：依赖 `drives` 的中文键 `"困"` 与 `world["broke"]`（由 `parse.money_flags` → brain 写入）；`id` 取值被 `drives_policy` 映射成 goal 传给 chain。

### 4. `chain.py` — 目标 → 手段的可行性推理（不调模型）
- **API**：`means(goal, world) -> [{how, where, why, ready}]`；`describe(goal, world) -> str`。
- **数据**：`map.json`（只读）、经 `knowledge.search` 读 store 的 facts。
- **调用**：`plugins/drives_policy`（`means`）、`tests/test_core.py:53`；`describe` 仅自测用。
- **风险**：只支持 food/water/money/sleep，其它 goal 返回 `[]`（mind 看到空的"可以的办法"）；`"ye guo"/"guo"` 英文物品名硬编码；`_kb` 在函数内 import 且异常降级为 `[]`，知识库故障无声。
- **耦合**：读 `world["last_state"|"broke"|"shop"]`；与 `route` 共用 map.json 的房间/物品结构。

### 5. `actions.py` — 命令级经验库（试过几次、成功率）
- **API**：`note(cmd, ok, output, diff, kind) -> id`；`learn_help(cmd, help_text) -> id`；`known() -> list`；`suggest(known_cmds=None) -> cmd|None`。
- **数据**：store.db 的 `docs`（ns=`actions`）、`commands_names.txt`。
- **调用**：`plugins/stage_learn`（写）、`stage_select`（读成功率）、`stage_retrieve`、`brain`（`suggest`）、tests。
- **风险**：`note` **绕过 `S.put` 直接 sqlite3.connect 手工 UPDATE**，重复实现 store 写入路径并各自开连接；`suggest` 的 `known_cmds` 形参完全没用；按文件顺序返回第一个未试命令 → 永远从头开始，且不判断该命令是否需要参数。
- **耦合**：store 的两个"外部直连"点之一（另一个是 `knowledge`）；`conf = 0.5 + 0.1×(ok−fail)` 与 store 默认 0.6 口径不同。

### 6. `notable.py` — 从回显抽价格/货物/NPC 台词/提示
- **API**：`extract(raw, room="", npcs=None) -> [{kind, text, value}]`；`save(facts, room="") -> int`；`recent(k=5, room=None) -> list`。
- **数据**：`notes.jsonl`（追加）+ store ns=`notes`（**双写**）。
- **调用**：`plugins/notable_facts`（on_action）、tests；`recent()` 无任何调用者 = 死接口。
- **风险**：双写口径不同（jsonl 存 `value`、store 存 `importance`），两处 except 均静默；jsonl 去重只在单次 `extract` 内，已出现同文本重复行；`SHOP` 正则与 `parse.shop` 功能重叠。
- **耦合**：与 `parse` 解析同一块货架文本，两套正则各自维护；`save` 的异常吞掉后调用方仍以为成功。

### 7. `route.py` — 在走过的路上给"第一步方向"
- **API**：`path(frm, to) -> [方向]`；`toward_room(frm, want_items, want_words) -> (房间, [方向])`；`describe(...)` 同义包装。
- **数据**：`map.json`（只读）。
- **调用**：`brain.py:329`（按当前 aim 决定 want_items）。
- **风险**：`blocked = set(m["blocked"])` 对 dict 取键，能用但语义含糊；**`path()` 完全忽略 blocked**，会规划一条已知走不通的路；补反向边假设"来回对称"，单向门会走出不存在的路。
- **耦合**：与 `worldmap` 共用 map.json，隐式契约是边 key 必须为 `"房间|方向"`。

### 8. `worldmap.py` — 她自己走出来的房间与路
- **API**：`load()`、`save(d)`、`see_room(m, name, desc, exits, items, npcs) -> m`、`record_move(m, frm, direction, to, ok) -> m`、`known(m, room) -> {出口, 走过的, 走不通的, 没试过的}`、`summary(m, room) -> str`。
- **数据**：`map.json`（读写，整文件覆盖）。
- **调用**：`brain`（多处 load/see_room/save）、`plugins/worldmap_memory`、`route`（间接）。
- **风险**：`known()` 返回**中文键**，brain/`drives` 直接按字面量取值，改名即崩；`save` 非原子写，写一半中断就丢整张图；`see_room` 的 items 参数在真实调用里永远是空（见第 21 节）。
- **耦合**：map.json 的 `rooms/edges/blocked` 是 route、brain、drives(`untried_exits`) 三方的隐式契约。

### 9. `knowledge.py` — facts 命名空间的适配器
- **API**：`add(topic, text, source, conf) -> {id,...}|None`；`search(query, k, min_conf)`；`confirm(keyword) -> n`；`contradict(keyword, evidence) -> n`；`invalidate(fact_id, reason, new_text, source)`；`revise(...)`；`harvest(screen, room) -> n`。
- **数据**：store.db ns=`facts`（另有两处裸 sqlite3）。
- **调用**：`brain`（harvest/add/search/confirm/contradict）、`chain._kb`、tests。
- **风险**：`contradict` 的 `CASE WHEN conf<0.3 THEN 'suspect'` 读的是 **UPDATE 前**的旧 conf，落库后 conf 已 0.25 而 status 仍是 active；`_save()` 是空函数、`_load()` 直连 sqlite，属迁移残留；`harvest` 用"你可以|帮助|需要|提示…"宽匹配，几乎任何含这些词的行都会以 conf 0.5 灌进 facts。
- **耦合**：facts 的唯一入口；`chain` 依赖它但失败即静默降级。

### 10. `memories.py` — events 命名空间的适配器（13 行）
- **API**：`remember(text, importance=0.5, kind="event") -> id`；`recall(query, k=3, min_conf=0.0) -> [{..., ts, imp}]`。
- **数据**：store.db ns=`events`。
- **调用**：`brain`（`recall` 拼记忆上下文、`remember` 每步写一条）。
- **风险**：`recall` 传 `min_conf=0.0` 但 `store.query` 仍有 0.35 相似度门槛，参数形同虚设；无写入节流，每步一条 event 会让 events 单调膨胀；`created` 可能为 None，用 `time.time()` 兜底会伪造时间。
- **耦合**：纯 store 适配层，无自有状态。

### 11. `selfmodel.py` — 她的自我本子（读自己 / 写自己）
- **API**：`load()`、`lines()`、`add(text, section) -> text|None`、`report(world, state) -> str`；`MAX_CHARS=2400`。
- **数据**：`self.md`（读写）+ store ns=`self`（**双写**）。
- **调用**：`anomaly.record`、`reflect3.py:99`。
- **风险**：超长时 `d[-MAX_CHARS:]` 从中间截断再贴 HEADER，句子/章节会被切断且 HEADER 重复；`if text in d` 是子串判断，易误判重复；`report` 读的是 `skills.json` 而非 store，三段 try 全吞异常 → 可能返回空串。
- **耦合**：`anomaly` 与 `reflect3` 都往"我想改的地方"一节写，无并发保护。

### 12. `affect.py` — 情绪（效价/唤醒度），事件驱动 + 自然衰减
- **API**：`current() -> {valence, arousal, why}`；`apply(dv, da, why) -> dict`；`tone() -> str`。
- **数据**：`affect.json`（读写）。
- **调用**：`plugins/affect_react`、`plugins/anomaly_watch`、`brain`（tone 进上下文）、`spontaneous`。
- **风险**：`apply` 取衰减后的值再加冲量并重置 ts，反复小冲量会把状态顶到饱和（当前文件 `valence=1.0/arousal=1.0` 即证据）；`why` 只写不清，陈旧原因长期挂着；这是"记忆"却不在 core.store。
- **耦合**：输出为 mind 上下文的一项（kind=`affect`），并驱动 spontaneous 的语气。

### 13. `anomaly.py` — "我最近是不是不对劲"
- **API**：`detect(world, state) -> [{id, note}]`；`record(notes) -> n`；`RULES`（6 条 lambda）。
- **数据**：无直接 IO；经 `selfmodel` 写 self.md。
- **调用**：`plugins/anomaly_watch`（on_tick）。
- **风险**：lambda 直接读 `world["log"]/["plan_hist"]/["dead"]`，字段缺失即抛异常，被 `detect` 的 `except: continue` **静默吞掉** → 规则永不触发也无人知；阈值写死在 lambda，无法像 policy 那样数据化。
- **耦合**：强耦合 `selfmodel`（去重靠其子串判断）；`stuck/repeat` 依赖 brain 维护的 log/plan_hist。

### 14. `attention.py` — 候选事项打分（排序不丢弃）
- **API**：`is_addressed(text, owner_names) -> 0|1`；`candidates(state, world, qq_msgs, intent=None, owner="柯祁", objectives=None, hp_status=None) -> [(名, 分, 说明)]`。
- **数据**：无 IO。
- **调用**：`brain.py:376`，结果进 `world["attention"]` → mind 上下文。
- **风险**：两套阈值（有 `hp_status` 用 `status.actions`，没有则用硬编码 `<20`），行为随调用方式漂移；`owner` 默认值写死人名；探索项恒取 `exits[0]`，永远建议同一方向。
- **耦合**：依赖 `status.snapshot` 的 `actions` 二元组格式、`objectives.pending()` 元素的 `text` 键。

### 15. `people.py` — 人物卡（温度按 7 天半衰期衰减）
- **API**：`get(uid) -> dict|None`；`touch(uid, name, warmth, attitude) -> p`；`describe(uid) -> str`。
- **数据**：`people.json`（读写；`get` 只在内存里衰减不落盘）。
- **调用**：仅 `reflect3.py:105`（把 NPC 中文名当 uid 传）；`brain` 只 import 未调用。
- **风险**：`get`/`describe`/`touch` 三处各自衰减，口径不统一；uid 混用 QQ 号与 NPC 名，同一人会有多张卡；不在 core.store；`describe` 直接下标 `p["warmth"]`，卡片字段不全即 KeyError。
- **耦合**：与 `reflect3` 单向连接，主循环未使用 → 近乎死模块。

### 16. `objectives.py` — 她答应/打算做的事（模型抽取）
- **API**：`load()`、`save(items)`（只留 50 条）、`add(text, kind, source) -> dict|None`、`pending() -> list`、`close(oid, outcome)`、`extract(reply) -> dict|None`。
- **数据**：`objectives.json`、`/opt/astrbot/data/cmd_config.json`（**模块导入时**读）、DeepSeek API。
- **调用**：`brain`（pending/add/close）、`reflect3:58`。
- **风险**：导入即读配置，配置缺失是 ImportError 级失败；`extract` 的 except 一律返回 None，"网络错误"与"没有计划"不可区分；`id=int(ms)` 同毫秒可撞；去重只比 `text[:12]`。
- **耦合**：与 `plan.py`、`mind.py`、`brain.py` 各自复制同一段配置/请求代码。

### 17. `plan.py` — 目标分解成 ≤5 个子目标
- **API**：`decompose(task, state, knowledge="") -> [str]`（失败返回 `[]`）。
- **数据**：cmd_config.json、DeepSeek API；**不写任何文件、不记账**。
- **调用**：`brain.py:361`（有任务时）。
- **风险**：urlopen 无重试；解析失败返回 `[]` 与"模型给了空"不可区分；调用不计 token → 预算盲区。
- **耦合**：输出被 brain 当 subgoals 塞进上下文。

### 18. `effects.py` — 动作效果判定（只比前后观测）
- **API**：`diff(before, after) -> 变化 dict`；`verdict(before, after, output) -> {success, changes, evidence}`。
- **数据**：无 IO。
- **调用**：`brain.py:242`、`body.snapshot`（diff）、tests。
- **风险**：兜底是 `success=True / "无变化（中性）"`——**没变化默认算成功**，还会喂给 `actions.note` 的成败计数；任何变化（掉血、丢东西）都判成功，不看方向；错误关键词硬编码，漏一种游戏说法就误判。
- **耦合**：是"动作是否有效"的唯一裁判，被 `stage_learn` → `actions.note` 间接消费。

### 19. `capture.py` — 把会话日志切成"每条命令一段"
- **API**：`clean(t) -> str`；`segments(path, tail_chars=20000) -> [(cmd, raw)]`；`last(path) -> (cmd, raw)`；`for_cmd(cmd, path, within=6) -> str`。
- **数据**：`/tmp/mud_session.log`（只读尾部 20k 字符）。
- **调用**：`brain.py:207`、`body.act`、`parse.__main__`、`smoke`。
- **风险**：按字节 `seek` 可能切在 UTF-8 或 `">>> "` 中间 → 第一段是残片；`for_cmd` 的 `within` 参数未使用；回看窗口固定 20k，长输出会丢边界。
- **耦合**：依赖 `session.py` 单方面写入的 `>>> 命令` 标记（三个写入点：命令、`[回车]`、换行）。

### 20. `parse.py` — 从一次捕获里读字段，缺就返回 None
- **API**：`look(raw) -> {room, exits, items, npcs}`；`hp(raw) -> 数值 + status_text`；`money_flags(raw) -> {broke}`；`shop(raw) -> [{name, id, price}]`；`inventory(raw) -> [英文名]`。
- **数据**：无 IO。
- **调用**：`body`（全部）、tests。
- **风险**：`look` 的出口正则只认"方向/出口有…"，别的说法直接丢 exits（`out` 里没有该键，上层拿不到错误信号）；`NOISE` 靠枚举排除物品名，属打补丁；items 格式一变全空；`money_flags` 只认三种说法。
- **耦合**：`body.snapshot` 的所有字段来源；与 `notable.SHOP` 正则功能重叠、各写一遍。

### 21. `body.py` — 她的身体：与 MUD 之间的接口层
- **API**：`Body.act(cmd, timeout=12, settle=0.0) -> {cmd, raw, ts}`；`.look()/.hp()/.inventory() -> (raw, parsed)`；`.snapshot(full=None) -> 状态 dict`。
- **数据**：读 `/tmp/mud_session.log`，追加写 `/tmp/mud_in.txt`；常量 `STATE`（world.json）**声明后从未使用**。
- **调用**：`brain`（`BODY.act` 发所有命令、`BODY.snapshot` 观察），唯一实例。
- **风险**：**契约断裂**——`snapshot` 产出键 `items`，而 worldmap/brain/mind 读 `room_items`，地上物品恒为空；`_wait_prompt` 超时也照样返回（静默截断）；`act` 无重试、无并发保护，`canon` 返回空时返回 `{"skipped":True}` 但调用方只看 `raw`。
- **耦合**：收口 `canon` → 队列 → `session.py`；解析全依赖 `parse`；是 brain 与游戏之间的唯一通道。

### 22. `canon.py` — 命令归一化的唯一收口
- **API**：`canon(cmd) -> str`；`is_direction(cmd) -> bool`（无调用者）。
- **数据**：无。
- **调用**：`body.act`（唯一）、tests。
- **风险**：`ITEM_VERBS` 只小写 `parts[1]`，第三个词（`give X to Y` 的 Y、数量后的物品名）不改；verb 不在白名单时**原样透传**（大写命令直接发给游戏）；`DIR_ALIAS` 与 `TARGET_VERBS` 里的 `l` 等短词有歧义空间。
- **耦合**：全系统唯一命令归一化点，tests 锁死其行为。

### 23. `state.py` — 状态字段类型契约
- **API**：`validate(st: dict) -> dict`；`SCHEMA`（8 个键）。
- **数据**：无。
- **调用**：`body.snapshot`、tests。
- **风险**：**浅拷贝陷阱**——`hp_num` 仍是同一个 dict 对象，函数内 `hp.pop` 会改到调用方数据；只校验 8 个键，`status_words/untried_exits/room_items/changes` 全裸奔；`None → ""` 让下游分不清"没值"和"空字符串"。
- **耦合**：名义上的契约声明处，但实际被读的字段大多不在 SCHEMA 内，契约名存实亡。

### 24. `wm.py` — 工作记忆：有限容量显著度竞争
- **API**：`assemble(candidates) -> [{kind, text, salience}]`；`CAP_ITEMS=9`、`CAP_CHARS=1600`、`BASE` 权重表。
- **数据**：无。
- **调用**：`brain.py:405` → `world["wm"]` → mind 上下文。
- **风险**：只有 8 种 kind 有权重，新 kind 一律 0.5（静默降权）；`ts` 在未来会让 `0.7**负数 > 1` 反向加权；超预算时用 `break` 而非 `continue`，可能只带 1 条就截断。
- **耦合**：输入由 brain 拼装（state/aim/memory/knowledge/affect），输出是 mind 的"工作记忆"段。

### 25. `budget.py` — 每日 token 花费估算与预算闸门
- **API**：`is_peak(now=None) -> bool`；`today_usage() -> {in, out, hit, calls}`；`cost(a, peak=None) -> 元`；CLI `--check` 退出码 1 = 超预算。
- **数据**：`/tmp/token_usage.jsonl`（只读）、环境变量 `DAILY_CAP_YUAN`（daemon.sh 传 0.75）。
- **调用**：仅 `daemon.sh:9`（决定是否跑 brain）。
- **风险**：`t` 只按 `"%m-%d"` 前缀匹配，跨年同日会重复计入；价格表硬编码，官方调价后静默失真；**记账只覆盖 mind/brain**，plan/objectives 的调用不计 → 实际花费高于估算，闸门偏松。
- **耦合**：与 `mind.py`/`brain.py` 的写日志格式强耦合（缺 `"t"` 字段即漏计）。

### 26. `skills.py` — **文件不存在**（清单中唯一缺失项）
- **现状**：`find /opt/qqbot -name 'skills*.py'` 无结果；能力被拆成两处替代实现。
- **替代①**：`brain.py:125` 内联 `class Skills`（`.retrieve/.best/.record`，状态仍是 `skills.json`），brain 内 `skills = Skills()`，`plugins/skills_memory` 通过 `ctx["skills"]` 调 `.record`。
- **替代②**：`actions.py` 的 ns=`actions` 经验库（由 `stage_learn` 写、`stage_select` 读）。
- **风险**：三份"技能"并存（`skills.json` / store 的 `skills` / store 的 `actions`），统计口径互不相同；`migrate_store.py` 只迁过一次，之后 skills.json 继续单独增长；`smoke.py` 仍以 skills.json 为红灯依据；`Skills.record` 依赖 dict 形状 `{ok, fail, effect, macro}`，无 schema 校验。
- **耦合**：`macro_for`/`run_task` 直接读 `skills.d`，插件只经 ctx 共享同一实例。
