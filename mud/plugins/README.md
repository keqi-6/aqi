# 游戏侧插件契约

插件只扩展行为，不拥有世界事实。

## 允许

- `on_tick(ctx, world, state)`：周期刷新，可写派生字段
- `on_observe(ctx, state, world)`：观察后加工，可读 `aqi.world`
- `on_action(ctx, action, resp, before, loc, ok)`：动作后加工，可写派生字段

## 依赖

- 世界事实：`aqi.world.map`、`aqi.world.places`
- 动作结果：`aqi.game.result`
- 需要语义时：`aqi.mind.*` 的公共函数

禁止：

- `import brain`
- 直接读写 `brain` 的全局变量
- 直接修改 `map.json` / `place_learned` 的私有结构（应走 `aqi.world` API）
- 在 `on_action` 里重新执行游戏命令

## 当前插件

| 插件 | 作用 | 依赖 |
|---|---|---|
| `worldmap_memory` | 观察房间、记录移动 | `aqi.world.map` |
| `stage_retrieve` | 候选动作生成 | `aqi.mind` / `aqi.body` |
| `affect_react` | 低水粮情绪反应 | `aqi.core.num` |

插件失败必须被 `REG.dispatch` 隔离，不影响主循环。
