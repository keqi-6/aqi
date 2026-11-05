# mud/aqi/core/registry.py

> `aqi.core.registry` · 97 行 · 状态 entry · 最后提交 2026-10-28 07:55

插件内核：一切皆插件。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 18 | `Plugin.__init__` | `(self, name, path, manifest, module)` | — | — | — | ? |
| 25 | `Plugin.call` | `(self, hook)` | — | mud/aqi2/loop.py:202 fn | — | prod |
| 37 | `Registry.__init__` | `(self, root)` | — | — | — | ? |
| 42 | `Registry.discover` | `(self)` | — | mud/aqi/mind/plan.py:19 set | mud/aqi/core/registry.py:64 Registry.load | internal |
| 64 | `Registry.load` | `(self, ctx)` | — | mud/aqi/core/registry.py:42 Registry.discover | — | prod |
| 82 | `Registry.dispatch` | `(self, hook)` | 按优先级调用所有声明了该钩子的插件；返回收集到的非 None 结果。 | mud/aqi/mind/plan.py:19 set | — | prod |
| 91 | `Registry.status` | `(self)` | — | — | — | prod |

## import

- `os`   (L5)
- `sys`   (L5)
- `os`   (L7)
- `sys`   (L7)
- `aqi.core.paths` MUD  (L9)
- `importlib.util`   (L10)
- `json`   (L10)
- `os`   (L10)
- `sys`   (L10)
- `traceback`   (L10)