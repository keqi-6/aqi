# 实验：现有 parser vs 直接把 raw 给 LLM

- 日期：2026-10-31
- 模型：`deepseek-chat`，`temperature=0`，`max_tokens=600`
- 样本：`mud/aqi2/tests/fixtures/cli_capture.jsonl` 的 10 帧（look/hp/i/score/jq/time/look hulu/help drink，加 1 个截断 look、1 个坏 look）
- 每帧 LLM 跑 2 次；共 20 次抽取调用；另做 9 次补充/稳定性调用
- Parser：`aqi2.observe.parse(cmd, raw)`
- 评分：字段级精确匹配；列表按集合；缺失字段填 null；`text/use` 用包含判断

## 结果

| 指标 | Parser | LLM |
|---|---|---|
| 字段正确率 | 33/33 = **100%** | 62/66 = **93.9%** |
| 整帧全对 | 10/10 | 8/10 |
| JSON 解析失败 | 0 | 0 |
| 单帧延迟 | **0.024 ms** | 平均 **1.57 s**（1.26–2.03 s） |
| 随机性 | 无 | 同任务不同 prompt 会翻转字段 |
| 缺失字段处理 | 返回 missing/None | 部分帧从 ASCII 地图推断出 exits |

逐帧：

| 帧 | Parser | LLM |
|---|---|---|
| look | 4/4 | 8/8（2 次） |
| hp | 7/7 | 12/14（qi 被读成 0） |
| i | 3/3 | 6/6 |
| score | 6/6 | 12/12 |
| jq/time | 2/2 | 4/4 |
| look hulu | 3/3 | 6/6 |
| help drink | 3/3 | 6/6 |
| look_partial（无出口句） | 3/3 | 4/6：两次都从 ASCII 地图推断出 exits=[west,east,south] |
| look_malformed | 2/2 | 4/4 |

## 关键失败

1. **数值字段会错**：hp 帧 `【气血】 100` 被读成 `qi: 0`（与 `【真气】 0` 混淆）。同一 raw、同一 temperature，换一种 prompt 字段写法后 5/5 又读对；原来那版 prompt 5/5 仍读错。说明是 prompt/字段名敏感，不是随机噪声。
2. **缺失字段会被“补全”**：把 look 的“出口”句和 NPC 行删掉后，LLM 仍从顶部 ASCII 地图推断 `exits=[west,east,south]`；parser 返回 exits=None。对地图/学习来说，这是把“没看见”写成“看见”。
3. **ID 规范化**：LLM 有时把 `A shu` 写成 `a shu`；命令参数大小写是否安全未验证。parser 保留原 ID。
4. **延迟**：parser 24 µs/帧，LLM 1.57 s/帧；一轮 3–4 帧就是 5–6 秒额外延迟。
5. **成本**：20 次主实验调用 4,878 input / 542 output tokens；补充 9 次 2,070/323。单帧约 240 input tokens（raw 只有几百字）。

## 解释

LLM 并没有“那么不堪”：在干净、schema 明确、字段少的帧上，它 93.9% 正确，描述、任务、时间、容器都能读对，JSON 也稳定。它比“正则猜语义”强得多。

但把它当作**事实判定器**仍有三个硬问题：

- 关键数值会因 prompt 措辞翻转，且没有“不知道”的稳定表达；
- 缺失字段会从界面其它部分推断，产生未观测事实；
- 1.5 s/帧 + token 成本，不适合每命令一次。

因此设计应是：

- parser 负责 protocol 锚点（位置、数值、名单、出口、ID、缺失/证据）；
- LLM 负责语义（描述、NPC 话、任务含义、是否值得做）；
- LLM 可以读 raw 片段，但不能直接覆盖 parser 的数值/ID/地图边；
- 对“未知”必须由 parser 的 missing 控制，LLM 的推断只能作为 hint，置信度低，不写事实层。

## 局限

- 10 帧、单模型、fixture 干净，不能外推到 7 MB 真实日志的全部噪声；
- 没有测多轮上下文、图片、MXP/ANSI 变体；
- 字段由人手选，存在选择偏差；
- 没有用第二家模型复现。

下一步应扩大到 100 帧真实 `mud_session.log`（脱敏）、20 帧手标，比较字段级置信区间，并测试“parser + LLM 只读未解析行”的混合方案。
