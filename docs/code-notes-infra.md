# 基础设施代码笔记（逐行精读，2026-10-27）

范围：mud/core/{store,registry,loop,bus}.py、mud/plugins/*（10 个插件 ×2 文件）、mud/{session,finish_login2,emb_server,audit,smoke,svc}.py、6 个 shell。共 36 个文件。
说明：钩子实参由内核 brain.py 决定，已对照其 dispatch 调用点核验；标注 ⚠ 处为实测/读码发现的缺陷。

## 0. 启动拓扑与依赖（谁等谁）

```
Xvfb :99 → QQ+NapCat(start.sh) → emb(8765) → AstrBot(6185/6199) → session.py(mud.pkuxkx.net:8080)
                                   ↑_____________________________|  (store.embed 依赖 emb)
最后：panel(8770) / keepalive.sh / daemon.sh → brain.py / spont.sh
```
- 启动顺序硬约束：**emb 先于 brain**（store.embed 失败降级为 None，只是变慢）；**AstrBot 先于 brain**（brain.py 模块级 `json.load("/opt/astrbot/data/cmd_config.json")` 无 try，缺文件则每轮 daemon 直接崩）。
- 停止顺序（反向）：spont/daemon/keepalive → brain → session → AstrBot → emb → QQ。
- ⚠ 历史事故（watchdog.sh:4-5 注释）：三层同时 boot 会在 brain 跑动时重启 session，把命令灌进登录流程→连续密码错误。因此 watchdog 不再 auto-boot；改 session 前必须先停 daemon+keepalive。
- 三个入口都能拉起 MUD：boot_all.sh、daemon.sh、keepalive.sh（都调 boot.sh），仅靠 boot.sh 的 300s 文件冷却去重。

## 1. mud/core/store.py（175 行）统一记忆库

- 职责：唯一 SQLite 真相库，ns 区分 facts/events/notes/skills/self/world；混合检索（关键词+向量+激活+重要性）。
- 公开接口：`put(ns,text,kind,meta,source,conf,importance,ts)->id|None`、`query(ns,q,k=5,min_conf=0.2,include=(active,suspect))`、`touch(i)`、`invalidate(i,reason,superseded_by)`、`stats()`、`export_jsonl(path,ns=None)`、`embed(text,timeout=10)`、`set_embedding(i,vec)`；模块级常量 `DB`、`ACT_D=0.5`、`STOP`。
- 数据：`/opt/qqbot/data/store.db`（硬编码，实测 1.5MB）；表 docs(id,ns,kind,text,meta,source,conf,importance,created,updated,access,status,supersedes,embedding)；索引 (ns,status)；启动时 `PRAGMA table_info` 自动补 embedding 列（迁移）。
- 打分：`0.35*rel + 0.35*cos + 0.15*act + 0.15*importance`；rel=交集/(|qt|+1)；rel=0 且 vec<0.35 直接丢；act 由 access 时间列表按 `sum(max(1,now-v)^-0.5)` 取 log 压缩到 0-1；每次 query 命中后 `touch` 追加时间（保留 30 条）。
- 分词 `_tok`：ASCII 词（>1 且非停用词）+ 中文二元组（整段≤4 字时也整段入 bag），停用词表字面量。
- 调用者：actions.py、knowledge.py、memories.py、notable.py、selfmodel.py、reflect3.py、audit.py、embed_backfill.py、migrate_store.py（都是 `import core.store as S`）。
- 风险：⚠ 无连接池/WAL，每次调用新建连接，brain/reflect3/spont/backfill 多进程并发写 → `database is locked` 可能直接抛给调用方；⚠ `query()` 每次同步 HTTP 打 8765（timeout=10），emb 挂了每条查询卡 10s；⚠ 全表拉本 ns 到 Python 再过滤，O(n) 无 SQL 过滤；`put` 去重仅按 ns+text 完全相等（改标点就重复）；`invalidate` 里 `jsonb_set(...) if False else ...` 是死代码，reason 实际被丢弃；`_ts` 用 `time.mktime` 依赖本机 TZ（TZ=Asia/Shanghai 由调用方设置）；`supersedes` 写在新记录上，命名易误读。

## 2. mud/core/registry.py（88 行）插件内核

- 职责：发现目录→读 plugin.json→exec main.py→按 priority 排序→按 manifest 声明的钩子分发→异常隔离（计数+打印，不中断）。
- 公开接口：`Plugin(name,path,manifest,module)`、`.call(hook,*a,**kw)`、`Registry(root=PLUGIN_DIR)`、`.discover()`、`.load(ctx=None)->self`、`.dispatch(hook,*a,**kw)->[(name,result)]`、`.status()`；常量 `PLUGIN_DIR=/opt/qqbot/mud/plugins`、`HOOKS`。
- 加载细节：`sys.path.insert(0,"/opt/qqbot/mud")`（插件里的 `import affect/drives/...` 靠它）；跳过以 `_` 开头或无 plugin.json 的目录；模块名 `aqi_plugin_<dir>`；`enabled=false` 不入列表；`load()` 对**所有**已加载插件无条件调 `on_start(ctx)`（不看 manifest 是否声明）。
- 钩子契约（实参个数与顺序，以 brain.py 实际调用为准）：

| 钩子 | 签名 | 调用点 |
|---|---|---|
| on_start | (ctx) | registry.load 末尾，每插件一次 |
| on_observe | (ctx, state, world) | brain.py:430 |
| on_tick | (ctx, world, state) ← **与上者顺序相反** | brain.py:432 |
| on_action | (ctx, action, result, state, room="", ok=True) | brain.py:577、642 |
| stage_retrieve/propose/select | (ctx, state, world) | core/loop.run |
| stage_learn | (ctx, state, world, action, result, ok) | core/loop.learn |
| on_chat / recall / tools / on_stop / stage_perceive | 已声明 | **内核没有任何 dispatch 点**（死钩子） |

- 风险：manifest 的 `name` 字段不参与身份（身份=目录名），两者可漂移；无热重载/卸载，改插件须重启 brain；`errors` 只增不清零；插件异常打到 stdout（daemon 下只在 /tmp/mud_cycle.log）；`load` 每次重建 plugins，`ctx` 为普通 dict，插件间只能靠 ctx/world 黑板通信。

## 3. mud/core/loop.py（19 行）阶段管线

- `STAGES=[stage_perceive,stage_retrieve,stage_propose,stage_select,stage_learn]`；`run(reg,ctx,state,world,upto="stage_select")` 顺序 dispatch，遇 upto 即 break，**循环内永远跳过 stage_learn**；`learn(reg,ctx,state,world,action,result,ok)` 由 brain 在动作后单独调。
- 返回 trace `[(stage,[plugin names])]`，brain 丢弃不用。
- 风险：⚠ `stage_perceive` 无任何插件实现（静默空步）；`upto` 传字符串比较，传错则跑完全程；阶段只靠 world 键传递，缺键即下游 KeyError（stage_select 直接用 `p["cmd"]`、world["aims"]），brain 用 try/except 整体吞掉 → 失败静默。

## 4. mud/core/bus.py（23 行）事件总线

- `Bus(path="/opt/qqbot/mud/core/bus.jsonl")`、`.on(topic,fn)`、`.emit(topic,payload)`（追加 JSONL：`{t,topic,payload}`，再同步调订阅者，异常全吞）；模块级单例 `BUS`。
- ⚠ 实测**无人 import core.bus**；真正在用的是 `mud/bus.py`（函数式 `push/recent/unread_qq`，文件 `/opt/qqbot/mud/bus.jsonl`，已 53KB）。两套同名不同物：core/bus.jsonl 不存在，易误配。
- 风险：无 fsync、无轮转、无大小上限；`emit` 吞异常导致丢事件无感知；订阅者同步阻塞写盘路径。

## 5. mud/plugins/*（10 个）

manifest 字段（全部插件实测一致）：`name`（与目录同名，冗余）、`version`、`kind`（perception/cognition/memory/self）、`priority`（小者先）、`enabled`、`hooks`（必须 ⊆ registry.HOOKS，未知钩子仅告警忽略）、`desc`。main.py 只暴露与 hooks 同名的顶层函数，无类/无状态，靠模块级 import 复用（`import affect` 等）。

| 插件 | pr | 钩子 | 做的事 / 风险 |
|---|---|---|---|
| stage_retrieve | 10 | stage_retrieve | 由 exits/inventory/shop/means/try_cmd 生成 `world["candidates_raw"]`；⚠ 背包每个物品生成 eat+drink 两条（不辨食物/容器），shop 取 `s['id']` 无保护 |
| drives_policy | 20 | on_observe | compute drives→`world["drives"]`、aims、means；⚠ `gmap` 映射决定 goal，aims[0].id 不在表内则 means=[] |
| stage_propose | 20 | stage_propose | candidates_raw→`plans_draft`；返回条数 |
| stage_select | 30 | stage_select | 成功率 `0.5+0.5*ok/(ok+fail+1)` + 饥渴/broke/learn 加权，取前 6 写 `world["candidates"]`；⚠ `_history` 每次遍历 actions.known() 全表（O(n) 查库） |
| worldmap_memory | 30 | on_observe | load/see_room/record_move/save map.json，每 tick 全量读写 JSON；⚠ 无锁，与 reflect3 并发写 map.json 会互相覆盖 |
| skills_memory | 40 | on_action | ctx["skills"].record(cmd,goal,ok)；⚠ ctx 无 skills（registry 自测传 None）时静默返回 |
| stage_learn | 40 | stage_learn | actions.note(cmd,ok,raw,state["changes"])；⚠ changes 由 body.snapshot 生成（body.py:90 相对上次快照的 diff），brain 传的是**动作前**快照 → diff 反映的是上一个动作，与本次因果错位 |
| affect_react | 45 | on_action | ok/失败 ±情绪，饥渴再扣；写 affect.json |
| notable_facts | 50 | on_action | notable.extract(raw,room)→save，回传最后 3 条摘要；价格/货物/NPC 台词入口 |
| anomaly_watch | 60 | on_tick | anomaly.detect(world,state)→record+情绪-0.03，返回 note 列表；⚠ 每 tick 都跑，重复 note 靠 detect 内部去重 |

## 6. mud/session.py（63 行）会话进程 + 输入输出协议

- 职责：单条 TCP 长连接到 mud.pkuxkx.net:8080，把服务器输出落日志，把队列文件里的行发出去。
- 协议（**关键契约**）：
  - 出站日志 `LOG=/tmp/mud_session.log`：启动时 `open(LOG,"w").close()` **截断**；每段输出用 `clean()` 去 ANSI CSI/OSC 与控制字符后 append；发出的命令以 `>>> <cmd>` 回写日志（回车记为 `>>> [回车]`）。
  - 入站队列 `IN=/tmp/mud_in.txt`：启动时截断；**按行**读取，用常驻偏移 `pos`（`f.seek(pos); new=f.read(); pos=f.tell()`）；`ENTER` → 只发 `\n` 并 sleep 1.2s；空行忽略；`SLEEP <秒>` → 只睡不发；其余行补 `\n` 发送，每行后 sleep 1.6s（限速，防刷屏）。
  - 心跳：只有"发过命令且 40s 没回任何数据"（`waiting and now-last_send>40`）才 `sys.exit(2)`；安静无输出视为正常。
  - 退出码：2=心跳判死，0=发送异常，EOF 时 break 正常退出。
- 写者：brain.py（`open(IN,"a")`，一次一条 + send_wait 等提示符）、keepalive.sh（每 180s 追加 look）、finish_login2.py（登录序列）。读者：brain.py（`tail(n)` 取尾 2400B、`mark()/since(offset)` 增量读）、capture.py、body.py、healthcheck.py、ops.sh logs。
- 风险：⚠ **pos 只增不减**：若 IN 被外部删除/截断（finish_login2.py:21 无条件 `os.remove(IN)` 就是这种操作），session 会永远读不到新内容（新文件要长过旧 pos 才恢复）→ 必须重启 session；⚠ LOG 被 session 截断重启后，brain 里旧 `mark()` 偏移大于文件长度，`since()` 返回空串，帧解析静默失败；⚠ 非阻塞 socket 无发送缓冲/背压，多写者（brain+keepalive）追加会让 look 插进 brain 的 send_wait 窗口 → 解析错帧、误判成功；⚠ 预登录横幅是 GBK，`clean()` 按 UTF-8 解码 → 中文乱码（实测 09:05 日志出现 `Ŀǰ 539 λϡ`），选 2(UTF8) 后才正常，因此登录前的中文关键字匹配都不可靠；无重连、无日志轮转、崩溃后靠外部脚本拉起。

## 7. mud/finish_login2.py（55 行）登录状态机

- 职责：确保 session 在跑并完成登录；用"日志里**最后出现**的提示"决定动作（避免被历史文本误导）。
- 接口/数据：读 `LOG`/`IN`；凭据明文 `/opt/qqbot/mud_creds.json`（`english`/`password`）；`alive()` 扫 `/proc/*/cmdline` 判断 `mud/session.py` 是否存在；PROMPTS 表 `(Input 1 for GBK→"2" menu) (英文名字→english) (密码：→password) (SUPPORT→ENTER)`。
- 流程：`os.remove(IN)` → 若 session 不在则 `setsid python3 session.py`，stdout→`/tmp/mud_daemon.err`，`sleep 22` 等横幅 → 60 轮 ×3s 轮询，命中成功标记 `这里明显的方向`（判据只看尾 1200 字节）即 exit 0；`密码错误` 出现在更晚位置则 exit 2；`acted` 集合用 `tag@位置` 去重，避免重复灌。
- 风险：⚠ 第 21 行**无条件删 IN**，即使 session 健康也在跑 → 触发上面的 pos 失效，命令永久丢失；固定 `sleep 22` 靠猜服务器延迟；成功判据依赖中文提示（GBK 乱码期必然误判超时）；凭据明文、无脱敏日志；60×3s=180s 上限，超时只打印 TIMEOUT 不改退出码（退出码 0）。

## 8. mud/emb_server.py（30 行）本地嵌入服务

- 职责：OpenAI `/v1/embeddings` 兼容，给 store.embed 供向量。`StaticModel.from_pretrained("minishlab/potion-multilingual-128M")`，`HF_ENDPOINT=https://hf-mirror.com`（setdefault）。
- 接口：`POST /v1/embeddings`（`input` 支持 str 或 list，返回 `{object,model,data:[{object,index,embedding}],usage}`，usage 的 token 数=字符数近似）、`GET /v1/models`、`GET /health`。
- 启动：`/opt/qqbot/emb/bin/python -m uvicorn mud.emb_server:app --host 127.0.0.1 --port 8765`，**cwd 必须是 /opt/qqbot**（模块名 `mud.emb_server`）；日志 `/tmp/emb_server.log`；由 boot_all.sh、keepalive.sh、svc.py 三处拉起。
- 风险：⚠ 模型在 import 期加载，冷启 ~15s，而 keepalive 的健康检查只等 3s、重启后只 sleep 12 → 可能反复 fork 多份 uvicorn 抢 8765（后起者端口占用即崩，日志刷错）；单 worker 同步推理，长文本会拖慢 store.query；无鉴权（仅本机 127.0.0.1）；失败无重试告警。

## 9. mud/audit.py / smoke.py / svc.py

- **audit.py（75 行）静态审计**：`modules()/src_text()/refs(name,texts,self_path)/data_files()/main()`。列"没人引用的模块"（project.json entrypoints 白名单，audit 自身豁免）、"没被引用的数据文件"、store 与旧 JSONL 的行数漂移（差>5 标"可能已漂移"）、仍直接读写旧文件（skills/map/objectives/world/state/self.md）的模块。由 `ops.sh snapshot` 调到 `/tmp/audit.log`。风险：引用判定是 `\bname\b` 正则，注释/字符串也算 → 假阴性；BASE 硬编码；`import core.store` 依赖 sys.path 注入，失败只打印。
- **smoke.py（45 行）能力冒烟**：8 项 → 技能库(行数>0 且 3h 内)、世界地图(≥3 房)、知识库(>10 行)、记忆库(>10 行)、人格状态(6h 内)、游戏状态(2h 内)、会话捕获(capture.segments())、情绪(affect.json 存在)、自我本子(≥3 行)；红灯 exit 1。风险：⚠ "技能库"那行 `json.load(open(...))` **无 try**，文件缺失直接抛栈，整个冒烟崩掉而不是报红；知识库/记忆库仍在数 legacy `knowledge.jsonl/memories.jsonl`，与"唯一真相=store.db"矛盾 → 长期误报；阈值全硬编码；由 daemon.sh 每轮跑，输出 `/tmp/smoke.log`。
- **svc.py（64 行）进程管理**：SERVICES 表 5 项（keepalive/spont/daemon/emb/panel，含完整 argv）；`procs()` 读 `/proc/*/cmdline`（排除自身），`find(name)` 用整条 argv 子串匹配并跳过含 `svc.py` 的行；`status/stop(SIGTERM)/start(Popen(start_new_session, cwd=/opt/qqbot, DEVNULL))/restart`。风险：⚠ `stop()`/`start()` 不传名字时 `find(None)` 里 `" ".join([None])` 抛 TypeError；`start` 未知名字 KeyError；`start` **不检查是否已在跑** → 重复启动（双 keepalive/双 daemon）；纯子串匹配会误杀命令行里恰好含 `keepalive.sh` 的进程；stop 只发信号不等退出、不校验；杀掉 daemon 后其 brain 子进程成孤儿，可能继续灌 /tmp/mud_in.txt。

## 10. shell 编排

- **boot_all.sh（41 行）**：6 步定序启动（QQ→emb→AstrBot→MUD→keepalive/spont/daemon→panel），每步 `pgrep` 判在否，固定 `sleep 50/15/35`，末尾 `healthcheck.py | tail -9`。风险：有 `set -u` 无 `-e`，任一步失败仍继续；pgrep 检查与 setsid 启动之间有竞争窗口（并发两次执行可双启）；AstrBot 只认 `pgrep -f 'astrbot run'`，不验 6185 端口；`setsid` 脱离后子进程输出全 DEVNULL/重定向，失败难查。
- **ops.sh（13 行）**：`status`(healthcheck) / `restart`(`pkill -x qq`→start.sh；`pkill -f 'daemon[.]sh'`→重启 daemon) / `logs [n]`(tail mud_session.log) / `snapshot`(audit→`tests/test_core.py`（失败即中止提交）→git add -A→commit→push，push 失败只提示) / `mud`(boot.sh)。风险：restart 先杀 QQ 会连带 NapCat 掉线需重扫码；不重启 keepalive/spont；`pkill -f daemon` 只杀 shell 不杀 brain 子进程；snapshot 与 watchdog 04:00 定时快照可能并发 git 提交（无锁）。
- **mud/daemon.sh（22 行）**：主循环 30 分钟一轮：`pgrep mud/session.py` 不在则 boot.sh；`budget.py --check`（DAILY_CAP_YUAN=0.75）通过才 `STEPS=5 LLM_BUDGET=40 python3 brain.py`；每 2 轮跑 reflect3.py；每轮 smoke.py → `/tmp/smoke.log`；全部日志 `/tmp/mud_cycle.log`。风险：无 PID 锁，可多实例并发跑 brain（重复消费日志、抢写 world.json）；预算用尽只跳过不调整节奏；`n%2` 的反思频率与每轮实际耗时耦合（约 1h，但 brain 慢就漂）；只判进程存在，不判"已登录"。
- **mud/keepalive.sh（18 行）**：每 180s：emb `/health` 失败即重启（sleep 12）；session 在且日志尾 800B 含"这里明显的方向"→ `echo look >> /tmp/mud_in.txt`；session 在但未登录 → `sleep 180; continue`（刻意不灌命令，保护登录流程）；session 不在 → boot.sh。风险：⚠ 每 3 分钟一条 look 与 brain 命令交错（见 session 风险）；emb 冷启 15s > 3s 超时+12s 等待 → 反复重启；boot.sh 冷却 300s > 循环 180s，一半尝试空转且仍 exit 0；`grep <(tail ...)` 依赖 bash 进程替换。
- **mud/spont.sh（6 行）**：`while true; cd /opt/qqbot/mud && timeout 120 python3 spontaneous.py >> /tmp/spont.log; sleep 1200`。风险：`timeout 120` 可能在一半写入（bus.jsonl/QQ 发送）时 SIGTERM；与 daemon/brain 并发调 LLM（额度各自计算）；无锁可双实例。
- **mud/boot.sh（13 行）**：`LOCK=/tmp/mud_boot.ts`，300s 冷却，写时间戳后 `python3 finish_login2.py`。风险：⚠ 冷却与 flock 无关，两个 boot 同时通过检查即并发登录（正是 watchdog 注释里的连续密码错误事故）；先写时间戳再执行，失败也占满冷却；只做时间戳比较，时钟回拨/文件被删即失效；退出码默认传递 finish_login2 的结果但调用方（daemon/keepalive）都忽略。

## 11. 横向风险清单

- 硬编码：`/opt/qqbot/**`、`/tmp/mud_*.log|txt|ts`、`/opt/astrbot/data/cmd_config.json`、`/opt/QQ/...`、端口 8765/6185/6199/8770/3000/6099；`sys.path.insert("/opt/qqbot/mud")` 出现在 registry/audit/brain。
- 日志位置：`/tmp/mud_cycle.log`（daemon/brain/reflect）、`/tmp/mud_session.log`（游戏帧，被截断）、`/tmp/mud_daemon.err`（session 启动错误）、`/tmp/emb_server.log`、`/tmp/spont.log`、`/tmp/smoke.log`、`/tmp/keepalive.log`、`/tmp/panel.log`、`/tmp/astrbot.log`、`/tmp/audit.log`；**全部无轮转**，mud_session.log 每次重连被截断导致历史丢失。
- 竞态：world.json/map.json/affect.json 多进程读改写无锁（brain、stage_learn、worldmap_memory、reflect3、affect）；同一 brain 周期里 `cogloop.learn` 先于 `on_action` 分发，且传给 stage_learn 的是动作前快照（changes 滞后一轮）。
- 重复启动：svc.start 无幂等、boot_all 的 pgrep 窗口、daemon/spont 无单例锁、emb 三处可拉起。
- 僵死：session 无重连、无 supervisor 消费退出码；daemon 被 SIGTERM 后 brain 成孤儿；panel/uvicorn 崩了只靠 healthcheck 告警（且告警需 3000 端口在）。
- 敏感数据：`/opt/qqbot/mud_creds.json`、AstrBot `cmd_config.json` 里的 API key 均明文，被打进日志的风险点只有 brain 的 usage 记录（未含 key）。
