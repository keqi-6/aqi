# AGENTS.md — 阿栖项目交接文档

> 给未来的自己（或任何接手的人/agent）。**改任何东西之前先读这份。**
> 最后更新：2026-10-27

## 这是什么

一个跑在安卓手机容器里的 AI 角色「阿栖」：

- **QQ 机器人**（AstrBot + NapCat），她在 QQ 里跟柯祁（管理员 1234567890）聊天
- **在 MUD 里生活**（北大侠客行 `mud.pkuxkx.net:8080`，账号 `aqik`，角色名「阿栖」）
- **人格随经历变化**：MUD 行为 + QQ 对话 → 反思 → 注入人格层

## 架构

```
┌──────────── 手机（Android 16 容器，Ubuntu 24.04 / proot） ────────────┐
│                                                                      │
│  QQ 客户端(Linux QQ 3.2.34) ── NapCat 4.18 ──┐                        │
│        (Xvfb :99, 端口 6099 WebUI/3000 HTTP) │                        │
│                                             ↓ 反向 WS 6199            │
│                                        AstrBot 4.29 (6185)            │
│                                             │                         │
│    ┌── 插件 ─────────────────────────────────┘                        │
│    │ livingmemory 长期记忆 / meme_manager 表情包 / linxi 群聊          │
│    │ pokepro 拍一拍 / emoji_like 贴表情 / qqprofile 资料              │
│    │ timeaware 时间作息 / sender_tag 认人 / persona_live 活体人格      │
│    │                                                                  │
│  MUD 会话(mud/session.py) ←→ agent2.py(MH/DH) → journal.jsonl         │
│                                     ↓                                │
│                              reflect2.py → state.json                │
│                                     ↓                                │
│                              persona_live 注入 system_prompt          │
└──────────────────────────────────────────────────────────────────────┘
```

## 文件清单

| 路径 | 作用 | 注意 |
|---|---|---|
| `/opt/qqbot/start.sh` | 启动 Xvfb + Linux QQ + NapCat | 会先 source `napcat.env`（含登录 MD5 回退） |
| `/opt/qqbot/stop.sh` | 停 QQ | `pkill -x qq` |
| `/opt/qqbot/mud/session.py` | MUD 长连接守护 | 输出→`/tmp/mud_session.log`，输入→`/tmp/mud_in.txt`（支持 `ENTER` 和 `SLEEP n`） |
| `/opt/qqbot/mud/boot.sh` | 建连并登录 MUD | 按提示逐段等待，**不要盲发回车** |
| `/opt/qqbot/mud/agent2.py` | MH 抽状态 → DH 决策 | `STEPS` 环境变量控制步数 |
| `/opt/qqbot/mud/reflect2.py` | MUD+QQ 统一反思 | 产出 `state.json`，空结果不会覆盖旧值 |
| `/opt/qqbot/mud/daemon.sh` | 每 90 分钟一轮 cycle | `sleep 5400` 控制频率 |
| `/opt/astrbot/data/plugins/astrbot_plugin_persona_live/main.py` | 注入近况/心境/倾向；`/去转转` 命令 | 读 `state.json` |
| `/opt/qqbot/panel.py` | 本地面板 8770（启停/状态） | 有 PWA manifest |
| `/opt/qqbot/healthcheck.py` | 一键体检 | 见下文 |
| `/opt/qqbot/ops.sh` | 运维入口 | `status / restart / logs / snapshot` |

## 常用命令

```bash
# 全部状态
python3 /opt/qqbot/healthcheck.py

# QQ 机器人
bash /opt/qqbot/start.sh          # 启动（含快速登录）
pkill -x qq                        # 停止

# AstrBot
cd /opt/astrbot && astrbot run     # 前台跑（后台用 setsid）

# MUD
bash /opt/qqbot/mud/boot.sh        # 建连登录
STEPS=6 python3 /opt/qqbot/mud/agent2.py   # 让她走几步
python3 /opt/qqbot/mud/reflect2.py         # 反思一次

# 面板
http://127.0.0.1:8770
```

## 已知坑（每条都真实踩过）

| 症状 | 原因 | 处理 |
|---|---|---|
| `ImportError: cannot import name REGISTRY` / numpy 没 `__version__` | **uv 解包丢 `__init__.py`**（这台机器上稳定复现） | 用 `zipfile` 手工解压 wheel，或直接补文件 |
| LLM 返回空字符串，`content` 为 `''` | `deepseek-flash` 的思考 token 吃光 `max_tokens` | 用 `deepseek-chat`，或 `reasoning_effort:"low"`（长 prompt 下不可靠） |
| 命令把自己杀了 | `pkill -f "xxx.py"` 匹配到了自己 shell 的命令行 | 用 `pkill -f 'sess[.]ion[.]py'`，且命令里别出现字面路径 |
| QQ 启动即 FATAL `/dev/shm` | 容器没有 `/dev/shm` | 必须 `--disable-dev-shm-usage --disable-gpu` |
| 快速登录失败「身份已失效」 | QQ 登录票据过期 | `napcat.env` 里有 MD5 回退，重跑 `start.sh` 即可 |
| MUD 建号「今天这个IP创建太多新账号」 | 注册 IP 日限流 | 等一天或换网络，**不要刷** |
| MUD 注册中断后要重来 | 建号状态只存在当前连接里 | 用 `boot.sh` 的逐段等待，别盲发 |
| 插件市场装不了（301 / 404） | AstrBot 市场 API 地址过期 | `git clone` 到 `data/plugins/` 手装 |
| 改了 `segmented_reply` 没生效 | AstrBot 会归位到 `platform_settings` 下 | 直接改那个位置，重启后确认 |

## 故障排查

1. **她不理人** → `healthcheck.py`；看 QQ 是否 `ready`、AstrBot 适配器是否连上
2. **她说话不像人设** → 看 `personas` 表里 `aqi` 的 prompt 是否被覆盖；看 `state.json` 是否注入异常
3. **MUD 不动了** → 看 `pgrep -f 'session[.]py'`；看 `/tmp/mud_session.log` 尾部
4. **人格跑偏** → `state.json` 里的 `traits` 是动态层，可手动清空；基座人设在数据库里

## 当前状态（2026-10-27）

- ✅ QQ 在线，昵称「阿栖」，签名「活着.」，头像为水墨风的斗笠游侠
- ✅ 九个插件全部加载
- ✅ MUD 账号已注册（`aqik`），人在**未明谷**新手村，还没出谷
- ✅ 反思管线跑通，`state.json` 有近况
- ⚠️ MUD 里的行为还很笨：反复捡葫芦，不肯往北走
- ⏳ 邮箱验证：`1234567890@qq.com` 需点邮件里的链接，否则只能用 QQ 频道
- ⏳ 长期倾向 `traits` 还是空的（需要更多经历才会长出来）

## 待办

- [ ] DH 加硬规则：状态为渴/饿/伤时只能做对应动作
- [ ] 让她走出新手村（北边 `path`）
- [ ] 重要事件沉淀成 traits（第一次出谷、第一次被帮、第一次死）
- [ ] MUD 与 QQ 双向：聊天里提到的事，她去 MUD 里做
- [ ] 日志轮转（`/tmp/mud_session.log` 会越来越大）

## 版本控制与远程备份

- 本地仓库：`/opt/qqbot/.git`（只跟踪代码与文档，二进制/图片已忽略）
- 远程私有仓库：**https://github.com/keqi-6/aqi**
- 凭据：运行环境已内置（`~/.git-credentials`，细粒度 token，账号 keqi-6）。**不要把这个文件推到仓库里**
- 提交并推送：

```bash
bash /opt/qqbot/ops.sh snapshot "改了什么"
# 等价于 git add -A && git commit && git push origin main
```

- 手机丢了也能从 GitHub 恢复：`git clone https://github.com/keqi-6/aqi` 后按本文件重建环境

## 修改约定

1. 改完先跑 `python3 /opt/qqbot/healthcheck.py`
2. 再 `bash /opt/qqbot/ops.sh snapshot "改了什么"`
3. 重大改动更新本文件的「已知坑」和「当前状态」

## 2026-10-27 架构变更（心智层）

- `mud/drives.py`：六项需求（口渴/饥饿/疲惫/好奇/想说话/惦记事），随时间自然生长，**不是优先级常量**
- `mud/mind.py`：统一决策，输出 think + action(mud/say/idle)，把决定权交给模型
- `mud/brain.py`：主循环改为"需求驱动"；只有"有惦记的事且身体不难受"时才做任务，其余由她自己决定
- `mud/spontaneous.py` + `spont.sh`：每 20 分钟检查一次，安静时段(0-7)与 3 小时间隔内不打扰
- `mud/objectives.py`：模型从她的回复里提取"打算做的事"（不再用触发词）
- `mud/attention.py` / `people.py` / `bus.py`：对齐 projectBEA 的排序式注意力、人物卡温度衰减、事件总线
- `mud/reflect3.py`：反思管线接通，`traits` 开始生长（读 world/bus/objectives）
- **时区**：容器是 UTC，她按 Asia/Shanghai 生活；所有脚本入口都设了 TZ

## 参考项目（读源码得出，勿重复造轮子）

- Voyager：任务内带 critique 重试、技能库、课程自问、Explain→Plan
- Cradle：四阶段（信息收集→反思→任务推断→行动）、记忆分层
- projectBEA：一条感知总线、注意力排序、人物卡温度衰减、objectives 表、主动开口
- 游戏源码：`ly19811105/pkuxkx-utf8`（真正的北侠 lib，含 `d/newbie_lxsz/`）

## 重要：游戏内的事实来源

- `hp` 的食物/饮水档位来自 `cmds/usr/hp.c`（整数除法）：>90 正常、>10 缺食/缺水、≤10 饥饿/饥渴
- `jq` 是游戏的任务提示命令，它会把该做的动作写在括号里
- 物品英文 ID 区分大小写，必须小写

## 向量记忆（2026-10-27）

- 本地嵌入服务：`mud/emb_server.py` + `/opt/qqbot/emb`（venv），OpenAI 兼容 `POST /v1/embeddings`，端口 8765
- 模型：`minishlab/potion-multilingual-128M`（256 维静态向量；实测单条 <1ms、批量 5 条 10ms、内存约 1.7G）
- AstrBot 侧：`provider` 里的 `local_emb`（embedding_api_base=http://127.0.0.1:8765/v1，dimensions=256，mode=never）
- LivingMemory：`provider_settings.embedding_provider_id = local_emb`
- 备选：硅基流动免费 `BAAI/bge-m3`（1024 维，质量更好，需注册 key）
- 保活脚本会顺带拉起嵌入服务

## 自我认知与自进化（L1/L2，2026-10-27）

- 设定改为 B：她知道自己是跑在手机里的程序，选择像人一样活；目标是"更像真人"（群聊 + 世界）
- `mud/selfmodel.py` + `mud/self.md`：她自己的本子（只写关于自己的认识），进 git 可回滚
- 群/私聊命令：`自省` 看自己现在的样子；`记下 <一句话>` 写进本子
- 自动：每轮回复后有 20% 概率自省一次，产出"对自己的新认识"并写入本子
- L3（改规则）/L4（改代码）未做：参考 Gödel Agent / DGM 的做法——分支 + 基准分 + 回滚，基准用"她在群里的表现" + 柯祁满意度

## 只读上网（2026-10-27）

- 用现成插件 `astrbot_plugin_deepseek_search`（作者 Fantasality），不自己造轮子
- 底层是 DeepSeek 官方接口：`POST /v1/tools/search`、`POST /v1/tools/fetch`
- 注册的 LLM 工具：`web_search_deepseek`（联网检索）、`deepseek_fetch_web_page`（抓网页转 Markdown）
- 人工命令：`/dsearch 关键词`、`/dfetch https://...`
- 密钥：插件配置里直接填了现有 DeepSeek key（`fallback_to_astrbot_key` 也可以，但实测没识别到，故直填）
- 定位：**只读**——查资料、看攻略、了解世界；不发帖、不登录、不交易

## 全项目审计（2026-10-27 晚）

### 重写过程中丢失、已恢复
- `attention.py` 注意力排序：重构 mind 后没被调用 → 已接回，结果进 `world["attention"]` 与决策上下文
- `plan.py` 任务分解：重构后没人调用 → 已接回，惦记的事失败一次就拆子目标存 `world["subgoals"]`
- `/去转转` 命令：指向已归档的 `agent2.py`，实际已坏 → 改为调用 `brain.py`，回来后读 `world.json` 日志

### 归档（legacy/）
`agent.py agent2.py reflect.py reflect2.py client.py newbie.py cycle.sh journal.jsonl body.json lessons.json progress.json`
- 旧 journal 的 111 条经历已导入 `memories.jsonl`，没丢

### 仍然在跑（已核验）
AstrBot / MUD 会话 / keepalive / spont / daemon(brain+reflect3) / 面板 8770 / 嵌入服务 8765
- 三个自写插件在 `plugins/` 且已同步（persona_live 内容一致）

## 记忆合并（已验证）

- `memories.jsonl` → LivingMemory，每 5 分钟定时合并（不依赖聊天）
- offset 落盘在 `mud/.mem_merge_offset`，重启不会整本重导
- 若向量库为空但 offset 非零（库被重建），自动从头导
- 启动 15 秒后有自检日志：`记忆合并自检：LivingMemory 已找到/未找到，库内 N 条`
- 2026-10-27 首次导入 127 条，库内 127 条

## watchdog 策略

- **不做自动重连**：keepalive(3min) 与 daemon(30min) 已覆盖
- 三层一起 boot 曾在 brain 运行中重启会话，把命令灌进登录流程 → 连续密码错误，故删除
- watchdog 只负责体检与每日快照

## 每日预算（2026-10-27）

- 价格：deepseek-flash 空闲时段 输入1元/百万(未命中)、0.02(命中)、输出4元/百万；高峰（北京周一至周五 9-12、14-18）翻倍
- 实测：每步约 2.7k 输入 / 0.14k 输出 → 空闲 0.0023 元/步，高峰 0.0046 元/步
- 分配（目标 1 元/天）：游戏 5 步 × 48 轮 ≈ 0.58-0.72 元；聊天 ≈ 0.18 元；反思（每小时）≈ 0.04 元；主动开口 ≈ 0.02 元
- 保护：daemon.sh 每轮前跑 budget.py --check，游戏花费超过 0.75 元就跳过（聊天不受影响）
- 记账文件：/tmp/token_usage.jsonl（brain + mind 的每次调用）

## 架构重构：捕获 / 解析 / 效果 / 策略（2026-10-27）

借鉴 `S0nrEir/pkuxkx_mud_assistant`：按命令切段捕获、触发器数据驱动、状态快照存原文。

- `capture.py`：把会话日志按 `>>> 命令` 切成段，每段只属于那条命令（解决"扫全局尾巴导致出口/状态串味"）
- `parse.py`：纯函数解析 look/hp/i，缺字段返回 None，**不与旧值合并**（旧值合并由上层显式做）
- `effects.py`：成功判定 = 前后两次观测的 diff，不匹配文案
- `policy.json` + `policy.py`：目标策略放数据里（缺水→找水源、饿→找吃的、困→找床、吃饱→探索），新增情况改 JSON 不改代码
- 删除的补丁式判断：`judge()` 里的模型调用、`_urgent()` 的 if 链（保留兜底）

原则：新增房间/命令/状态时，优先补**数据**（policy.json、knowledge.jsonl），而不是加 if。

## 知识生命周期（2026-10-27）

参考：Graphiti 的双时间边失效、MemoryBank 的遗忘曲线、ActiveRAG 的同化/顺应。

- 每条知识带 `source / conf / status / updated_ts`
- **有效置信度** = conf × 0.5^(未确认天数/7)，检索按"相关×有效置信度"排序
- **作废而不是覆盖**：`invalidate(id, reason, new_text)` 把旧条标 `status=invalid` + `valid_until`，新条带 `supersedes`（Graphiti 式，可审计）
- **被现实检验**：`confirm()` 命中加 0.1；`contradict()` 命中减 0.25，低于 0.3 标 `suspect`
- 检索自动排除 invalid/retired；suspect 仍可召回但置信度低
- 中文检索用字符二元组，否则"装水"匹配不到"装水机制"

## 认知架构参考（2026-10-27）

参考 CoALA（工作记忆 + 情景/语义/程序性记忆）、ACT-R 基础激活、Project Sid 的 PIANO 并发认知模块。

已采用：
- **ACT-R 基础激活**：`B = ln(Σ t_j^-0.5)`，同时体现"最近用过"和"用过多少次"
  - 知识：`conf × (0.35 + 0.65×激活)`，`confirm()` 会追加一次 access
  - 记忆：召回打分改为 `0.5×相关 + 0.3×激活 + 0.2×重要性`，被想起一次就追加 access（复习效应）
- 记忆四分类已齐：工作记忆（决策上下文）/ 情景（memories.jsonl）/ 语义（knowledge.jsonl）/ 程序性（skills.json）

待补：
- **工作记忆容量**：按显著度竞争进入上下文，而不是"按条件塞段落"
- **情绪状态**（valence/arousal）作为独立变量，影响决策与语气

## 情绪与工作记忆（2026-10-27）

- `affect.py`：效价 valence / 唤醒 arousal，事件驱动、45 分钟半衰；`tone()` 翻译成语气；成败/被夸被骂/饥渴都会施加冲量
- `wm.py`：工作记忆容量 9 条 / 1600 字，候选按 `类别权重 × 相关 × 新近` 竞争进入
- 接入点：brain 决策上下文（wm）、聊天注入（affect.tone）、主动开口（心情差就不说）
- 参考项目：CoALA（记忆四分类）、ACT-R（激活公式）、hermescraft（游戏内陪伴体：每个角色自己的 SOUL/记忆/身体接口）、Project Sid（并发认知模块）

## 身体接口 body.py（2026-10-27）

原则：**无损**——raw 永远保留，解析只是附加视图。

```python
b = Body()
st = b.snapshot(full=True)   # {raw, location, exits, items, npcs, inventory, hp_num, screen, changes}
b.act("look")                # {cmd, raw, ts}  原始回显，不裁剪
b.look() / b.hp() / b.inventory()
```

- 内部用 capture（按命令切段）+ parse（纯函数）+ effects.diff（变化）
- 上层（drives/mind/wm）只依赖快照字段；想看原文随时读 `raw`
- 好处：换客户端、换编码、加新房间都不影响脑子；不会因为封装阉割感知

## 商店与心跳修复（2026-10-27）

- 商店货架由 `parse.shop()` 解析成 [{name,id,price}]，存 `world["shop"]`，进决策上下文
- 教训：不能拿旧店/旧知识的物品名硬买；要先 list 看货架，用货架上的 id
- **心跳 bug**：原来的实现把"安静没数据"当成断线，健康连接每 150 秒自杀一次
  - 现改为：只有"发出命令后 40 秒仍无回音"才重连

## 记忆统一完成（2026-10-27）

- **唯一记忆库**：`data/store.db`（SQLite），命名空间 facts / events / skills / self
- 混合检索：0.35 关键词 + 0.35 向量 + 0.15 激活 + 0.15 重要性；向量来自本地服务 127.0.0.1:8765
- LivingMemory 插件已停用，目录移到 `data/plugins_disabled/`，历史 232 条已并入 events
- persona_live 的召回改为直接读 core.store（不再双写）
- 补向量脚本：`mud/embed_backfill.py`
