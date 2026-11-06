> 2026-11-06 阶段交付快照，已冻结、不再维护。文中进度、提交/推送状态、行号和验证数字均是本地交付时的记录；后续状态以 Git 和 GitHub 为准。
> 来源：本地 `docs/life-model-interface.md`，版本 `569d132cb564c1cea0c163f86e50ea9d56352150`。

# 模型配置接口与新角色注册（2026-11-03）

## 改动前学习简报 M0

来源 AQI-LIFE-20261102，本聊天用户原话：“游戏账号你去注册一个，模型先用你自己可以不，给我留一个换模型的接口”；随后确认“沿用阿栖，英文账号名由你选”。这是明确的新需求；替换原阶段 0 等待维护者提供账号的接入方式，不改变阶段审核后 commit。用户之前“先停一下”仍约束预算大改，本次只做接入配置，不恢复预算实现或启动自主循环。

架构沿用 `life-stage0.md` §3：cli_service → cli_brain → brain → turn → mind；模型唯一入口 `mud/aqi/core/llmcfg.py:11/41`，配置唯一来源 `core/paths.py:78`。`mind/mind.py:291` 的日常决策及 `reflect3.py:45` 的反思均调用此入口。配置不能绕过既有 usage 日志，也不增加另一个决策器。状态文件为实例 config/model.json 与 runtime/token_usage.jsonl，旧模式为 AstrBot provider_sources。现有隔离测试 `test_instance_isolation.py:66/75` 检查缺配置和 QQ 拒绝；`test_budget_side.py:86` 检查 usage 分账。

历史：`git log -- llmcfg.py`、`git show b972085` 确认该入口原有 key/base URL、重试与 side 分账，但 provider id 和默认模型写死。`4172e44` 将入口迁入 core。读过 TAKEOVER.md（明确是过期快照）、台账 §218/243；旧会话来源只使用本聊天与台账引文，不冒称取得原会话。

两个固定源码参考（已重新阅读相关代码）：

- Voyager@55e45a880755d0c8c66ca7fb5fe7962ac8974f89，`voyager/agents/action.py:13–38`，在 agent 初始化注入模型；架构借鉴配置与决策分离，代码改为统一 llmcfg 路由，拒绝每个模块创建独立 API 客户端和新增 LangChain 依赖。
- Generative Agents@fe05a71d3e4ed7d10bf68aa4eda6dd995ec070f4，`reverie/backend_server/persona/prompt_template/gpt_structure.py:14–80`，集中 API wrapper；复用集中入口思想，拒绝全局密钥和 GPT-3/GPT-4 分散硬编码，也拒绝将错误字符串当成正常生成内容。

官方资料尝试：OpenAI Docs 技能已读取；官方 noninteractive 页面经浏览器及 curl 均连接失败，Chat Completions 文档正在尝试。未据此宣称当前聊天额度可直接转作 API。保留现有 Chat Completions 协议，仅声明兼容该协议的后端；不声称支持任意模型。专项 aqi-learning-gate 等技能仍未安装，沿用阶段 0 的缺口说明。

ADR：在既有配置兼容 provider_sources 的同时增加直接配置 api_base/api_key_env/model/deep_model，显式 profile=deep 供 reflect3 选择；新模板禁用付费调用，待用户配置后启用。显式 model 参数优先。重新读取配置以便替换后下一次调用生效；无效配置返回不可用，不沿用旧密钥。输出仍只返回字符串，错误不生成假结果。token 日志补请求模型/提供方标识，禁止记录 key 或 prompt。不改预算算法；目前按旧 DeepSeek 价格统计，不能作为换模型后的准确费用或 30 元硬限制。

验证：全部请求用 mock 捕获 URL、Authorization、model、profile 和返回；临时目录内测试缺配置、空密钥、环境变量密钥、旧格式、切换配置、无效响应及重试；新机制不触碰真实角色库、不调用付费 API；运行核心测试及隔离/分账/反思回归。真实游戏只进行注册与登录观察，不调用脑循环、不把注册脚本输出导入角色记忆。实验假设：服务器允许新建独立账号；记录命令、真实回显、成功/未确认状态；只有取得实际房间并重新登录才宣称注册验证成功。

## 接口使用

新实例的 `config/model.json` 为唯一配置文件，初始化时 `enabled=false`。配置示例：

```json
{
  "enabled": false,
  "provider": "chat_completions",
  "api_base": "https://api.deepseek.com/v1",
  "api_key_env": "AQI_MODEL_API_KEY",
  "model": "deepseek-chat",
  "deep_model": "deepseek-chat"
}
```

准备调用时在运行进程环境中提供 `AQI_MODEL_API_KEY`，将 enabled 改为 true。切换服务只需修改 api_base/model/deep_model 及对应密钥；下次调用重新读取配置，无需改决策代码或等待旧的五分钟缓存。可使用 api_key 字段代替 api_key_env，但不要将密钥文件加入版本控制；显式设置 api_key_env 后缺环境密钥将拒绝调用，不退回 api_key。支持 HTTPS；HTTP 仅限 localhost/127.0.0.1/::1。api_base 可填写版本根路径或完整 `/chat/completions` 地址。

`llmcfg.chat(messages, profile="default")` 选日常模型；`profile="deep"` 选深思模型，空 deep_model 回退日常模型；显式 model 参数优先。reflect3 已接 deep profile；两者当前共用端点和密钥。旧 AstrBot provider_sources 的 deepseek_source 和 key 数组继续兼容，也可用 provider_id 选择其他源。

仅支持接受 messages/temperature/max_tokens 并返回 choices[0].message.content 文本的 Chat Completions 兼容服务；不是任意协议/任意模型适配器。Responses-only、只返回工具调用、要求其他 token 参数的模型需后续适配。超时、无效响应和禁用配置不会产生虚构成功内容。

本聊天可以做人工监督的逐步游戏演示；未实现让后台程序调用当前聊天、转用聊天额度或无人值守 Codex 后端。官方文档获取失败（Chat Completions 页面返回防护占位 HTML，并非 API 文档），不据此推断产品额度或授权规则。

**2026-11-04更新：阶段1e-1已为新实例实现逐调用预算预留/结算和按模型配置价格，旧DeepSeek价格仅保留给旧实例。新实例以SQLite账本为准，JSONL为诊断；价格或账本缺失拒绝调用。当前模型仍禁用，价格未填写；预算暂停后的回合保存/游戏断开及真实账单验收尚未完成。** 详见 `life-stage1e-budget.md`。

## 离线验证结果

- macOS Python 3.12.14：7/7 文件通过；Linux aarch64 Python 3.12.15：同一组 7/7 文件通过。
- 新接口 12/12，核心178/178；实例隔离10/10及分账、反思证据/记忆/隐私回归通过。
- Linux 使用电脑已有 Colima/Docker 镜像，`--pull=never --network=none --read-only`，临时目录与测试输出独立，未挂载游戏凭据、未改已有容器、未调用付费 API。
- 原始结果分别位于工作区 `work/model-tests/` 与 `work/model-linux/`；不代表全量 CI 或持续生活能力验收。

## 注册实测

用户确认玩家年龄须知，并在“阿栖”重名后选择“阿栖然”；另行提供注册邮箱并同意服务器实际显示的玩家要约。私人邮箱与密码仅留本地实例，不进入仓库。英文账号 aqixiran，女性，身高165厘米、匀称、系统随机头像、3号肤色，出生城镇选择扬州（服务器说明只影响离开新手村后的去处）。

服务器注册有时限：初次逐步交互因超时中断，后续先核对账号仍不存在，再按已观察的提示及用户确认的信息继续；未知提示暂停，未绕过协议或验证。最终服务器回显“感谢您同意北侠玩家要约，现在可以正常进入游戏”，实际房间为未明谷；score 确认“普通百姓 阿栖然(Aqixiran)”，女性、无门派、死亡0次。年龄十四岁是服务器默认的虚构角色年龄，不是用户年龄。注册成功后发送 quit，服务器正常断开。

2026-11-03 的重登曾因另一份内容/行为玩家声明（与灰名单规则不同）中断。手动接回残留会话后，服务器因角色无环境转移到“最後乐园”，当时只观察并退出，没有移动/交易/战斗。原始脱敏回显保留在工作区 `work/aqi-login-check.log`，不抹去该异常。

**2026-11-04 重登验证已通过。** 用户明确回复“同意这份声明，继续验证登录”，随后要求“继续工作”。本次逐字核对服务器声明与用户已确认文本（仅忽略边框和空白），按服务器实际给出的日期命令签署，得到“感谢您同意北侠玩家要约，现在可以正常进入游戏”。随后退出，再用项目现有 `aqi2.transport.MudCLI` 创建新连接，验证 `logged_in=true`、`look` 解析房间为“未明谷”、发送 `quit` 后服务器断开；没有修改生产登录逻辑或自动接受条款。最新确认位置以此次真实回显为准。

本地证据：`outputs/aqi-new/runtime/declaration-verification.json` 保存签署命令和服务器确认；`runtime/login-verification.json` 保存时间、房间原始回显及 `disconnected_after_quit=true`。脱敏诊断日志 `work/aqi-login-verified.log`；实例注册状态已更新为 `registered_login_verified`。本次仅完成账号接入验证，付费模型调用为0，模型配置仍禁用，自主循环未启动。

本次观察只证明新账号与登录通路，不证明记忆/情绪/自主生活验收。未向角色库导入注册日志或旧经历；下一次正式运行应从实际观察形成可靠事件。
