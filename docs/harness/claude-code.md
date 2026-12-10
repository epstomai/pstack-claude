# pstack in Claude Code: port notes

This plugin is a one-time port of Cursor's pstack 0.15.51 (`cursor/plugins` at `d618077`) to a native Claude Code plugin. The skills already use Claude Code names, so no runtime mapping step is needed. This page records what changed, for a reader comparing the two or for an agent that meets a leftover Cursor name.

`<pstack>` is the plugin root. Skills loaded by slash command see it as `${CLAUDE_PLUGIN_ROOT}`, which Claude Code replaces with the absolute path.

## Layout

| Cursor | This port |
| --- | --- |
| `.cursor-plugin/plugin.json`, root `plugin.json` | `.claude-plugin/plugin.json`, plus `.claude-plugin/marketplace.json` so the folder installs as the local marketplace `pstack-local` |
| `skills/make-bot-ui/`, `automations/benny/` | Removed. Both need Cursor Automations. |
| `scripts/opencode_seat.py` | New. Runs a non-Claude panel seat through OpenCode. |

## Skills

| Cursor | Claude Code |
| --- | --- |
| `/name` | `/pstack:name` |
| "the **name** skill" run by another skill | Read `<pstack>/skills/<name>/SKILL.md`. Skills keep `disable-model-invocation: true`, so their descriptions stay out of every session's context. The Skill tool refuses them and says not to replicate them by other means, so a skill never calls the Skill tool for another one. It reads the file, because the user's pstack command already covers the skills it routes to. Each SKILL.md that names another skill says where it lives. |
| Paths relative to a skill, `<skill dir>` | `${CLAUDE_SKILL_DIR}` in a SKILL.md. Playbooks and references, which are opened with Read, use `<pstack>/skills/<skill>/...`. |
| Todolist tool | `TaskCreate` and `TaskUpdate`, or a checklist in the reply when the session has no task tool |
| `AskQuestion` | `AskUserQuestion` |
| Custom Modes | None. Start each task with `/pstack:poteto-mode`. |
| Cursor's `/loop` | Claude Code's built-in `/loop` |
| `/deslop` from `cursor-team-kit` | The built-in `simplify` skill |
| `control-ui`, `control-cli` from `cursor-team-kit` | The project's `verify-*` skill, or the built-in `run` skill |
| Cursor's built-in `create-skill` | A SKILL.md with `name` and `description` frontmatter, or the `skill-creator` skill when installed |
| `.cursor/skills/`, `~/.cursor/skills/` | `.claude/skills/`, `~/.claude/skills/` |
| `.cursor/rules/*.mdc` | `CLAUDE.md` or `.claude/rules/*.md` |
| Transcripts in `~/.cursor/projects/<slug>/agent-transcripts/` | `~/.claude/projects/<slug>/<session-id>.jsonl` (under `$CLAUDE_CONFIG_DIR` when set). `<slug>` is the workspace path with every non-alphanumeric character turned into `-`. Subagent transcripts sit in `<slug>/<session-id>/subagents/`. |

## Subagents

| Cursor | Claude Code |
| --- | --- |
| `Task` tool | `Agent` tool |
| `subagent_type: generalPurpose` | `subagent_type: "general-purpose"` |
| `poteto-agent`, `comment-sicko` | `pstack:poteto-agent`, `pstack:comment-sicko` |
| `readonly: true` | `subagent_type: "Explore"` with "do not edit files" in the brief |
| `environment: "cloud"`, Cursor cloud agents | `isolation: "worktree"` |
| `cloud_base_branch` | The brief names the branch or commit to check out first |
| `resume` | `SendMessage` to the agent |
| `is_background: true` (agent file) | `background: true` |

## Models

The `Agent` tool takes `model` (`opus`, `sonnet`, `haiku`, `fable`) and `effort` (`low` to `xhigh`) as separate values, so a role value is `<model> <effort>`.

| Cursor slug | This port |
| --- | --- |
| `claude-opus-5-5-xhigh-fast` | `opus xhigh` |
| `claude-opus-5-5-high-fast` | `opus high` |
| `claude-opus-5-5-medium-fast`, `-low-fast` | `opus medium`, `opus low` |
| `claude-fable-5-2-high` | `fable high` |
| `gemini-4-neon-xhigh` (panel seat) | `opencode google-ai-plan/gemini-4-neon#high` |
| `inherit-parent`, `auto` | `inherit` |
| `-fast` | Dropped. Fast mode is a session setting in Claude Code. |

`/pstack:setup-pstack` writes `~/.claude/rules/pstack-models.md` (under `$CLAUDE_CONFIG_DIR` when set). Claude Code loads every `.md` file in that folder into each new session.

## OpenCode seats

The review and design panels (`arena runners`, `arena cross-judge pool`, `interrogate reviewers`) keep a Gemini seat, because a second vendor's model is the point of the panel. The `Agent` tool runs only Claude models, so the seat runs through [OpenCode](https://opencode.ai):

```
python3 <pstack>/scripts/opencode_seat.py --model google-ai-plan/gemini-4-neon#high \
    --dir <work dir> --brief <brief file> --out <report file> [--readonly]
```

- Start it with the Bash tool and `run_in_background: true`, then read `--out` when it exits. The raw event stream sits next to it as `<out>.jsonl`.
- `--readonly` runs OpenCode's `plan` agent, which cannot edit files. Without it the `build` agent runs with `--auto`, so give the seat its own git worktree.
- Exit 0 is a report. Exit 1 is a failed seat, with the reason in `--out`. Exit 3 is a missing `opencode`. A panel drops a failed seat and says so.
- Setup: install OpenCode 2.x and run `opencode auth login`, choosing the "Google AI Ultra Plan" integration. `opencode models` lists the `google-ai-plan/*` models, and `#high` picks the variant.

## Cursor-only features

When a step needs Cursor Automations, routines, webhooks, `SendToUser`, or a Cursor cloud agent's own dashboard, write one line in the reply, `Skipped in Claude Code: <step>. <reason>.`, and go on. Bugbot comments on a GitHub PR are ordinary review threads, so the Babysit playbook still triages them. Skip a step that starts or waits for Bugbot when the PR has no Bugbot check.

## Runtime needs

- `skills/poteto-mode/scripts/watch-pr/watch-pr` (Babysit playbook) runs on Bun.
- `skills/statechart/scripts/statechart` runs on Node 22.18+ or 23.6+, Bun, or Deno.
- `scripts/opencode_seat.py` runs on Python 3.9+.
