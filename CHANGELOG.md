# 变更记录

## 2026-10-27
- 建立维护体系：`AGENTS.md`（交接文档）、`healthcheck.py`（体检+告警）、`ops.sh`（运维入口）、`watchdog.sh`（15 分钟巡检）
- 修复：healthcheck 的 pgrep 正则写错（`sess[.]ion[.]py` → `session[.]py`），导致误报
- MUD：账号 `aqik` 注册完成，进入未明谷新手村
- 反思管线：MUD + QQ 双源 → `state.json` → `persona_live` 注入
- 踩坑：deepseek-flash 思考 token 吃光配额，改用 deepseek-chat

## 2026-10-26
- QQ 机器人上线（NapCat + AstrBot），九个插件
- 阿栖人设定稿（967 字，游侠设定，倒 U 形话量）
- 头像：水墨风斗笠游侠
- 登录回退：`napcat.env` 存 MD5，票据过期自动重登
