# mud/callgraph.py

> `callgraph` · 103 行 · 状态 entry · 最后提交 2026-10-27 16:50

静态调用网：解析 aqi/、plugins/、入口脚本的 import 依赖，输出 DOT / Mermaid。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 11 | `modname` | `(path)` | — | — | mud/callgraph.py:40 build | internal |
| 16 | `collect` | `()` | — | — | mud/callgraph.py:40 build | prod |
| 28 | `imports_of` | `(path)` | — | — | mud/callgraph.py:40 build | internal |
| 40 | `build` | `()` | — | mud/callgraph.py:16 collect, mud/callgraph.py:11 modname, mud/aqi/mind/plan.py:19 set, mud/callgraph.py:28 imports_of | — | prod |
| 54 | `cluster` | `(m)` | — | — | mud/callgraph.py:59 dot | internal |
| 59 | `dot` | `(mods, edges, path)` | — | mud/callgraph.py:54 cluster | — | prod |
| 74 | `mermaid` | `(edges)` | — | — | — | internal |
| 80 | `report` | `(mods, edges)` | — | — | — | prod |

## import

- `os`   (L2)
- `sys`   (L2)
- `aqi.core.paths` ROOT  (L4)
- `aqi.core.paths` MUD  (L4)
- `ast`   (L5)
- `os`   (L5)