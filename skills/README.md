# 项目内 skill

这里放**随仓库版本化**的项目 skill。DSH 只从用户目录 `~/.dsh/skills` 加载，所以克隆仓库后要安装一次；`skills/` 是唯一源，不要在 `~/.dsh/skills` 里手改出第二份。

## 安装

```bash
mkdir -p ~/.dsh/skills
cp -R skills/aqi-learning-gate ~/.dsh/skills/
```

装完开新会话（当前会话不会热加载新 skill），skill 列表里应出现 `aqi-learning-gate`。更新时重复同一条 `cp -R`。

## 本仓库内的 skill

| skill | 作用 |
|---|---|
| `aqi-learning-gate/` | 改代码前的强制学习简报：源码 / 参考项目 / 真实实验三档分析，加历史追溯、方法、ADR 与验证 |

`SKILL.md` 里提到的 `/opt/skills-src/spec-kit@222a973` 是原开发机的参考副本路径；换机器时按下面表格 clone 到任意位置，把路径读成你自己的。

## 外部 skill（不 vendoring）

下列 skill 来自公开项目，按上游 commit 安装。不复制进本仓库：许可证不同、体积大、上游会更新；**钉住 commit** 才能复现方法。

| skill | 上游 | commit |
|---|---|---|
| `using-superpowers` 等 15 个 | [obra/superpowers](https://github.com/obra/superpowers) | `2ce8aa1` |
| `codebase-analysis` | [Ycsyyds/codebase-analysis-skill](https://github.com/Ycsyyds/codebase-analysis-skill) | `7ab93d6` |
| `code-archaeologist` | [udaybandaru/code-archaeologist](https://github.com/udaybandaru/code-archaeologist) | `fc4bf4c` |
| `spec-kit`（参考副本，不是 skill） | [github/spec-kit](https://github.com/github/spec-kit) | `222a973` |

外部项目清单（含研究参考仓库）见 [`docs/reference/references.md`](../docs/reference/references.md)。

## 约束

- 新 skill 先按 `writing-skills` 做失败测试再落地；项目规则改动仍以 `docs/rules/` 为准。
- 不把凭据、运行态、私人聊天写进 skill。
