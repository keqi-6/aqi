# AstrBot 插件代码笔记（persona_live / timeaware）

读于 2026-10-27，只读。范围：`/opt/astrbot/data/plugins/astrbot_plugin_persona_live/{main.py,metadata.yaml}`、`/opt/astrbot/data/plugins/astrbot_plugin_timeaware/{main.py,_conf_schema.json,metadata.yaml}`、`/opt/astrbot/data/config/astrbot_plugin_timeaware_config.json`、`/opt/qqbot/mud/policy.json`。
**缺失**：`astrbot_plugin_persona_live_config.json` 不存在（插件目录也无 `_conf_schema.json`，`__init__` 的 `config` 恒为空）。`/opt/qqbot/plugins/.../persona_live/main.py` 与本文件**逐字节相同**（重复部署，双份需同步）。

## 1. persona_live 钩子与命令总表

| 位置 | 类型 | 触发条件 | 注入/输出 | 外部依赖 |
|---|---|---|---|---|
| :38 `inject` | `on_llm_request` | 每次 LLM 请求；`state.json` 不存在则直接返回 | 拼 `block` 追加到 `req.system_prompt` 尾部 | state.json、world.json、people、memories、affect、selfmodel、commonsense.md、DeepSeek(仅 group_live) |
| :128 `group_live` | `GROUP_MESSAGE` | 群消息非空、未命中"阿栖/小栖/ashton"、非 0–7 点、距上次>150s、本小时<6 条 | 调 deepseek-chat 判定 `speak`，是则 `bus.push` + `stop_event` + 自发一句 | bus、people、group_state.json、world/state.json |
| :197 `record_msg` | `ALL` | 任意消息 | `bus.push("qq","in")`、`people.touch(+0.03)` | bus、people |
| :206 `fix_period` | `on_llm_response` | 回复以"。"结尾且全文仅此一个句号 | 去掉末尾句号 | 无 |
| :216 `capture_intent` | `on_llm_response` | 回复非空 | `bus.push("out")`、线程跑 `objectives.extract`；20% 概率再调 LLM 写 selfmodel | bus、objectives、selfmodel、DeepSeek |
| :253 `self_report` | `/自省` 命令 | 用户发 `/自省` | `selfmodel.report(world.json, state.json)` | selfmodel |
| :269 `self_note` | `/记下 <text>` | 命令带参 | `selfmodel.add(text)` | selfmodel→core.store |
| :280 `wander` | `/去转转` | 命令 | 先回"嗯，我去走走"，再 `python3 brain.py`（STEPS=5, 300s），回读 world.json `log[-4:]` | brain.py 子进程 |

`metadata.yaml`：v1.0.0，`author: local`，描述只写"注入近况与心境"，未提命令与自发群聊（文档落后于实现）。

## 2. 每轮注入的段落、顺序与来源（`inject`，:38–:126）

**设计顺序**（`parts` 列表 + 尾部常量）：
1. `pick_sections(msg, d, live_s, rel_s)` —— 近况/心境/长期倾向（来自 state.json 的 `recent/mood/traits/title`）；`live_s` 来自 `world.json:last_state`（`在{location}；食物 x/300，饮水 y/300`）；`rel_s` 来自 people 温度分档（>0.5 很亲近 / >0.15 聊得来 / >-0.2 一般 / 否则疏远）
2. `【你此刻的情绪】` + `affect.tone()`（affect.json，半衰期 45min）
3. `【你记得的事】` + `d["mem"][-2:]`（`memories.recall(msg, k=2)`，每条截 50 字，未持久化）
4. `【你给自己写的本子】` + `selfmodel.load()[-800:]`（self.md，上限 2400 字）
5. `【常识】` + commonsense.md 去 `# `、`\n- `→`；`，截 400 字
6. `VOICE_ALWAYS`（**未定义**）
7. `【群里的规矩】`（被点名才说话、不聊技术、可坦白身世但不泄密钥、别重复口头禅、腔调以底稿为准、时间以【现在的时间】为准）+ 末尾"不要逐字复述/不要编造【实况】外细节"

**实际结果**：`pick_sections` 与 `VOICE_ALWAYS` 全仓库无定义、无 `import *`（AST 检查与 grep 均确认）→ :76 抛 `NameError` → 被 :125 的 `except` 吞掉只留一条 warning。**整段人格注入从未生效**，第 2–7 段（含 affect/self/常识/规矩）一行都进不了 prompt。真人格应来自 `astrbot_plugin_linxi` + `cmd_config.persona`（后者为空数组）。
时间感知由 timeaware 独立注入（见 §5），不受此 bug 影响。

## 3. 命令实现

- `/自省`：读 state.json + world.json → `selfmodel.report()` 输出心境/近况/近 3 条 traits/所在地/食水/技能条数/self.md 末 4 条；异常时回"看不清楚自己：{e}"（把异常文本直接抛给用户）。
- `/记下`：`selfmodel.add(text)`；返回 None 时（重复或 <4 字）回"这句我本来就这么想"，成功回"记下了"。
- `/去转转`：先 yield 一句安抚，再在线程里 `subprocess.run(["python3","/opt/qqbot/mud/brain.py"], env STEPS=5, timeout=300, stdout/stderr=DEVNULL)`，最后读 `world.json.log` 末 4 条 `t/task` 汇报；异常回"路不太顺"。

## 4. 与 core.store / memories / selfmodel 的关系

- `memories.recall(q,k)` → `core.store.query("events", q, k, min_conf=0)`：按 相关×0.35 + 向量×0.35 + 激活×0.15 + 重要度×0.15 排序（DB `/opt/qqbot/data/store.db`）。
- `selfmodel.add(text, section)` → 写 `self.md`（2400 字上限，超出截尾并重贴 header）**并** `core.store.put("self", text, kind="note", importance=0.7)` —— 双写，可能不同步（截尾时 store 里保留全文、self.md 丢头部）。
- `selfmodel.report()` 只读 self.md/skills.json/world/state，不查 store。
- 注入侧读的是 `memories.recall` 的 `h["text"]`（events 命名空间），不读 `notes/self` 命名空间，故 `/记下` 的内容只能经 self.md 第 4 段回到 prompt。

## 5. timeaware（70 行）

`on_llm_request` 注入 `【你现在的时间和状态】`：`YYYY年MM月DD日 星期X HH:MM，{时段}` + 时段提示（8 段，0–6 凌晨…23–深夜）+ 按 `md5(YYYYMMDD)` 取模选 1 条当日心情（当天固定）+ 一句"不要复述上面内容"。配置：`Asia/Shanghai`、`enable_daily_mood=true`，时区非法时回落上海。无状态文件、无外部调用，异常仅 warning。

## 6. policy.json（游戏侧策略，注入侧不读）

5 条规则，按 `when` 数值触发：water<20→找河/溪/湖装水（明示"商店和屋里没有水"）；food<20→野果/有吃的地方；tired>0.85→客栈/厢房睡；food>239 且 water>239→去没去过的地方；broke 且 food<40→别在店里买。persona_live **完全没有**引用 policy.json，注入的是另一套"心境/近况"语汇。

## 7. 风险清单

1. **致命：注入全链路失效**（:76 `pick_sections`、:119 `VOICE_ALWAYS` 未定义）。表现是静默——只打一条 warning。修复需补函数或删引用；补之前"人格会随经历变化"的 metadata 描述不成立。
2. **sys.path 时序倒置**：:56 `import people`、:69 `import memories` 早于 :78–79 的 `sys.path.insert("/opt/qqbot/mud")`；全机无 `.pth`、其他插件也不插路径 → 首次请求必 `ModuleNotFoundError`，被 `except: pass` 吞掉。即便修好 1，关系/记忆两段仍会静默缺失（直到某条群消息先跑过 group_live 把路径塞进去）。
3. **路径硬编码**：STATE/JOURNAL/AGENT/world.json/group_state.json/commonsense.md/self.md/store.db 全是 `/opt/...` 绝对路径；`JOURNAL` 定义后从未使用（死变量）。:14 在**模块导入期**读 `cmd_config.json`，文件缺失或结构变动会让整个插件加载失败。
4. **bus 重复写入**：同一条群消息被 `record_msg`(:201, "in") 与 `group_live`(:140, "group") 各记一次；回复同时被 `group_live`(:191) 与 `capture_intent`(:226) 各 push 一条 "out" → 下游把一次回复当两次，`bus.recent` 的自发上下文也被自己污染。
5. **温度通胀**：`people.touch` 三处叠加（:57 +0.02、:141 +0.01、:202 +0.03），每条消息最多 +0.06，且每次 touch 都重写 people.json；温度分档（很亲近）会在几十条内被推满。
6. **affect 语义错位**：`:81` 先取 `tone()` 再 `:84–88` 施加冲量 → 注入的是**上一轮**情绪；`+0.01/0.0` 无词命中时也计分，情绪单调上漂；affect.json 全局单例，不分群不分人。
7. **异常吞掉**：`inject` 内 5 处 `except: pass`、2 处 warning；群聊判定失败只 warning，"不想说"和"炸了"在行为上无法区分；`/自省`、`/记下` 把异常字符串回给用户（可能泄露路径）。
8. **自发群聊成本/延迟**：每次判定同步 `urllib` 40s 超时在线程池，无重试无降级；模型硬编码 `deepseek-chat`，key 从 cmd_config 取；`capture_intent` 每条回复触发 1 次 LLM（objectives.extract），另 20% 再 +1 次 → 单条回复最多 3 次 API，`budget.py` 未接入。
9. **群聊门禁并发不安全**：`group_state.json` 读-改-写无锁、`open(...,"w")` 不 close（fd 泄漏）；两条并发消息可同时通过 150s 冷却。`stop_event()` 在 yield 前调用，会压制同消息后续插件的处理。
10. **`/去转转` 无锁**：连点两次会两个 `brain.py` 同时驱动同一 MUD 账号（boot.sh 的 300s 冷却与此无关），且 stdout/stderr 全丢，失败只剩"路不太顺"。
11. **与游戏侧常识不一致**：a) `commonsense.md` 说"水在河边/溪边"，policy 补"商店和屋里没有水"——一致，但 `world.json` 现状 `location=杏子林, food=0, water=0` 而 `status_text="健康、极度疲倦"`（零食水仍"健康"），注入却称【实况】是"唯一可靠的事实"；b) 两条链路口径不同：inject 用 world.json 说"在杏子林"，group_live 的 `ctx["她此刻"]` 用 state.json 的 `mood/recent`（updated 16:14）；c) `affect.json` valence=1.0"做成了事"与 policy 的 water/food<20 触发、食水归零并置，模型会同时"心情很好"和"快渴死"；d) policy 用 `tired>0.85`，而 world 只有 `jingli=883` 与"极度疲倦"文案，tired 取值来源未在注入侧说明。
12. **常识截断**：`commonsense.md` 现 267 字（<400 未截），但 `[:400]` + `replace` 会静默丢尾部条目（如"打听事用 ask <英文名>"、"身上不显示钱≠有钱"）；新增条目会让最关键的规则先消失。

## 8. 待确认

- `pick_sections` 原实现是否存在于更早版本/git 历史（决定"近况/心境/倾向"三段的确切拼法）。
- 进程 cwd 与 `sys.path` 实际首项（若 astrbot 从 `/opt/qqbot/mud` 启动，风险 2 不成立，其余仍成立）。
- `tired` 数值由哪个模块写入 world.json（policy 阈值与 status 文案的换算关系）。
