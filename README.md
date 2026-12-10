# pstack（Claude Code 移植版）

> If you want to go fast, go deep first.（想跑得快，先扎得深。）

这是 [Lauren Tan (poteto)](https://x.com/poteto) 的 [pstack](https://github.com/cursor/plugins/tree/main/pstack) 的 **Claude Code 原生插件**移植版，基于上游 0.15.51（`cursor/plugins@d618077`）一次性快照改造。

插件内容：

- 59 个技能：24 条工程原则 + 35 个工作流技能
- 22 套 playbook
- 2 个子代理：`pstack:poteto-agent`、`pstack:comment-sicko`

技能正文保持英文原文，只把 Cursor 专属的工具名、路径和模型名换成 Claude Code 的写法。

## 安装

```bash
claude plugin marketplace add /data/home/tools/pstack-claude
claude plugin install pstack@pstack-local --scope user
```

装好后**新开一个会话**才会生效。所有命令都带 `pstack:` 前缀，例如 `/pstack:poteto-mode`。

改了源码之后，用下面两条命令更新已安装的副本：

```bash
claude plugin marketplace update pstack-local
claude plugin update pstack@pstack-local
```

## Gemini 评审席位（OpenCode）

`arena`、`interrogate` 和 arena 的交叉评审组成一个多模型评审团，默认三席：

| 席位 | 运行方式 |
|---|---|
| Fable | `Agent` 工具：`model: "fable"`，`effort: "high"` |
| Opus | `Agent` 工具：`model: "opus"`，`effort: "high"` |
| Gemini 4 Neon High | OpenCode：`google-ai-plan/gemini-4-neon#high` |

Claude Code 的 `Agent` 工具只能跑 Claude 模型，所以 Gemini 席位由 [`scripts/opencode_seat.py`](scripts/opencode_seat.py) 调用 `opencode run` 执行：

- 需要动手的席位用 `--auto`，在自己的 git worktree 里改文件、跑命令。
- 只读席位用 OpenCode 的 `plan` 代理（`--readonly`），不能写文件。

前置条件：

1. 安装 OpenCode 2.x，确保 `opencode` 在 PATH 上。
2. 运行 `opencode auth login`，选 **Google AI Ultra Plan** 集成，用 Google 账号登录。
3. 用 `opencode models` 确认列表里有 `google-ai-plan/gemini-4-neon`。

OpenCode 不可用时，评审团会去掉这一席继续跑，并在结果里说明。

## 使用

复杂任务直接交给 `/pstack:poteto-mode`。它会自动匹配 playbook，按需调用其他技能和子代理，并在报告完成前针对真实产物做验证：

```text
/pstack:poteto-mode 修复失败的测试，并用真实运行结果证明修复有效
```

不确定用哪个技能时，问 `/pstack:poteto-help`。想改各角色用的模型或推理预算，运行 `/pstack:setup-pstack`：

- 它会写 `~/.claude/rules/pstack-models.md`（设置了 `CLAUDE_CONFIG_DIR` 时写在该目录下）。
- 每个新会话都会自动加载这份规则。

常用技能：

| 技能 | 用途 |
|---|---|
| `/pstack:poteto-mode` | 所有非平凡工程任务的入口 |
| `/pstack:how`、`/pstack:why`、`/pstack:teach` | 讲清代码怎么工作、为什么这样写 |
| `/pstack:architect` | 跨边界改动前先定类型、签名和模块边界 |
| `/pstack:arena` | 多个模型并行做同一任务，挑底稿再嫁接优点 |
| `/pstack:interrogate` | 多模型对抗式审查，只保留跑出来的问题 |
| `/pstack:swarm` | 并行扇出多个子代理，汇总成一份报告 |
| `/pstack:tdd` | 先写能复现的失败测试，再修 |
| `/pstack:unslop`、`/pstack:technical-writing` | 文字去八股、技术写作规范 |
| `/pstack:no-comments` | 交给 Comment Sicko 清理多余注释 |
| `/pstack:recall`、`/pstack:ketchup` | 重建上下文、汇总本会话的进展 |
| `/pstack:show-me-your-work` | 长任务记决策日志 |

完整列表见 [`skills/poteto-help/SKILL.md`](skills/poteto-help/SKILL.md)，使用指南见 [`docs/guide/`](docs/guide/README.md)（上游英文原文，部分页面仍描述 Cursor 功能）。

## 和 Cursor 版的区别

完整对照见 [`docs/harness/claude-code.md`](docs/harness/claude-code.md)，要点：

- **子代理**
  - `Task` 改为 `Agent`。
  - 模型写法从 Cursor slug（如 `claude-opus-5-5-xhigh-fast`）改为 `model` + `effort`（如 `opus xhigh`）。
  - `readonly` 改用 `Explore`，云端代理改用 `isolation: "worktree"`。
- **技能互相调用**
  - 技能保留 `disable-model-invocation: true`，描述不占每个会话的上下文。
  - 互相调用改为按路径读 `<pstack>/skills/<name>/SKILL.md`。
- **Cursor 专属功能**
  - `cursor-team-kit` 的 `/deslop` 换成内置 `simplify`。
  - `control-ui` / `control-cli` 换成项目的 `verify-*` 技能或内置 `run`。
  - Cursor 的 `/loop` 换成 Claude Code 的 `/loop`。
  - 删掉了只能在 Cursor Automations 里用的 `make-bot-ui` 技能和 `automations/benny`。
- **运行依赖**
  - Babysit playbook 的 `watch-pr` 需要 Bun。
  - `statechart` 需要 Node 22.18+。

## 许可

MIT，见 [LICENSE](LICENSE)。原作者 Lauren Tan，上游仓库 [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack)。
