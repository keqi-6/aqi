# ADR-003：`aqi` 与 `aqi2` 合成一个目录，取消 `aqi2`

- **状态**：已采纳
- **日期**：2026-11-13
- **来源**：用户原话「把aqi，aqi2，aqiv2都合并成一个目录，不保留这多版本了」「建议你把代码读完后再深究，且一个模块一个模块的来」。
- **取代**：[ADR-002](ADR-002-single-generation.md) 目录不变量中 `mud/aqi2/` 一行；ADR-001 第 1 条「`aqi2` 只做怎么和世界说话」的**目录命名**部分。两者的能力边界结论仍然有效，改由包内模块承担。

## 背景

ADR-002 已经确立「一代一套」，但它把边界画在**目录**上：`mud/aqi/` 是能力库，`mud/aqi2/` 只做传输与观察。这条边界在文件系统里制造了两个并列的实现目录，而「哪个才对」这个问题每次讨论都要重新回答一次。

真实的代价有具体证据，不是风格之争：

1. **修复只进一份。** MUD 传输层有两份 `MudCLI`：`mud/aqi/transport/mud.py`（4 次提交）与 `mud/aqi2/transport.py`（12 次提交）。断线不重放（`d9115de`）、延迟 climb（`3476767`）、登录按解析判据（`3ee5c17`）、半开连接丢弃（`dd5caff`）、prompt 超时自愈（`1c5dcaa`）全部只落在 `aqi2` 那份。老那份至今保留 `"这里明显的方向"` 短语判据（`mud/aqi/transport/mud.py:87,90,97,101,107`，合并前）。
2. **判据本身是错的。** 对 `/tmp/mud_session.log` 8676 段真实回显做统计：能解析出房间的 4200 段里，`这里明显的方向` 只覆盖 1862 段（44.3%），`方向`或`出口` 覆盖 2455 段（58.5%），按结构解析的 `room_in()` 覆盖 4200 段（100%）。用老 transport 就会漏判过半。
3. **测试放错位置。** 218 个测试文件里只有 38 个提到 `aqi2`，180 个测的是 `aqi`。测试住在哪个目录，取决于它出生那一刻谁在场，不取决于它测什么。
4. **`aqi2` 这个名字已经失真。** 它最初指「v2 重写」，被 ADR-001 收缩成「CLI 身体」，再被 ADR-002 收缩成「传输与观察」。名字里那个 `2` 每次都让新人以为还有一份 `1`。

## 选项

- **A**：保持两目录，只靠 ADR 与评审约束。
  这是机制缺失：ADR-002 自己写过「清理没有机制，就会周期性重来」，而它选择的机制是目录。目录不需要维护，但两份实现需要——第 1 条证据说明这个维护没有发生。
- **B**：把 `aqi2` 改名成 `aqi/cli/`，保留物理隔离。
  仍然制造第二棵树，`from aqi.cli import ...` 与 `from aqi import cli` 的关系要额外解释；而且 ADR-002 已经否认「用目录边界代替代码边界」这个前提。
- **C（采用）**：把 `aqi2` 的 11 个生产文件并入 `mud/aqi/`，让 `mud/aqi2/` 消失。能力边界改由**模块职责**承担，不再由父目录承担。

## 决定

选 **C**。合并后的形状：

```
mud/aqi/
  core/ body/ transport/ world/ memory/ mind/ game/ social/   # 能力（原样）
  observe/            # raw → Observation（原 aqi2/observe/）
  cli.py cli_body.py cli_brain.py cli_service.py              # CLI 身体（原 aqi2/*.py）
  catalog.py help.py                                          # 命令表与 help 解析
  tests/                                                      # 原 aqi2/tests/ 的 218 个文件整体搬到这里
  __init__.py
mud/tests/test_core.py                                        # 例外：本次未搬（见「后果」末条）
```

三条约束：

1. **一个目录就是一整套她。** 能力与「怎么和世界说话」在同一个包内，靠模块职责区分，不靠父目录。再出现「第二套 body/mind」时，评审看的是模块职责，不是它住在哪。
2. **`cli_*` 不得长出判断层。** 沿用 ADR-002 第 2 条，只是范围从目录收窄到模块：`cli_service` 只连接、发送、framing；`cli_brain` 只做租约与入口；决策与记忆仍在 `mind`/`memory`/`game`。
3. **目录重命名不得留下别名。** 运行时 ABI（Unix socket 与环境变量）一并改名：`aqi2_cli.sock` → `aqi_cli.sock`，`AQI2_CLI_SOCK/AQI2_CLI_LOCK` → `AQI_CLI_SOCK/AQI_CLI_LOCK`。保留双名会让「哪套在跑」重新变成问题。

## 后果

- 移动而非重写：11 个生产文件 + 218 个测试各自 `git mv`，内容不变。测试与生产文件的路径引导 `dirname(dirname(abspath(__file__)))` 在 `mud/aqi2/` 与 `mud/aqi/` 下解析结果相同（都是 `mud/`），因此三处生产引导与 178 处测试引导零改动。
- 净删除：`mud/aqi/transport/mud.py` 与 `mud/aqi2/transport.py` 合成的唯一实现取代两份（128 + 268 → 274 行），`mud/aqi2/` 目录整体消失。
- 同步改名的调用方：`mud/svc.py`、`mud/daemon.sh`、`docker/entrypoint.sh`、`docker/healthcheck.sh`、`scripts/panel.py`、`scripts/healthcheck.py`、`mud/mcp_server.py`、`mud/eval.py`、`plugins/astrbot_plugin_persona_live/main.py`、`mud/project.json`、`.github/workflows/test.yml`、`mud/aqi/core/{paths,procs,watchdog}.py`。
- 工具扫描口径跟着改：`mud/deadcode.py` 的 `callers()` 原先靠 `aqi2/*.py` 把入口模块算作使用方，合并后必须改成 `aqi/*.py`；`mud/audit.py` 的 `modules()`/`src_text()` 同理会静默漏扫。
- 测试里的目录形状断言同步改写：`test_audit_blind_spots.py`（使用方范围）、`test_no_local_import_shadow.py`（扫描根 `mud`）、`test_single_world_writer.py`（读 `aqi/cli_service.py`）、`test_cadence.py`（daemon 调 `aqi/cli_brain.py`）。
- 历史留痕：6 处测试注释仍提 `aqi2/persist.py`。那是 `ad27ec9` 已删除的文件，属于历史事实，不改成 `aqi/`——改了就成了假史。
- 回滚：`git revert` 单次提交即可复原目录与文档。
- **未做完（明确记为未验证项）**：`mud/tests/test_core.py`（174 条）没有跟着搬进 `mud/aqi/tests/`。理由是它有 6 处依赖自身位置解析仓库路径（`mud/aqi/tests/` 一级下 `dirname(dirname(__file__))` 仍是 `mud/`，但 `../plugins` 会多退一级而指错），搬家要同时改这 6 处并重跑 174 条。本次不做，保持「两个测试目录」的现状，等单独一块处理。`mud/aqi/tests/` 的 218 个测试与它深度相同，不受影响。
