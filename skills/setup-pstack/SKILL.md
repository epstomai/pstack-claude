---
name: setup-pstack
description: Configure which models pstack uses per role and at what reasoning budget. Detects your available Claude and OpenCode models and writes an always-loaded rule that overrides the skill defaults. Use for /pstack:setup-pstack, "configure pstack models", "pstack budget", or changing pstack's model choices.
---

# Setup pstack

pstack skills named here live at `<pstack>/skills/<name>/SKILL.md`, where `<pstack>` is `${CLAUDE_PLUGIN_ROOT}`. Read a skill's file to run it, and never call the Skill tool for one. pstack skills are user-invoked only, and the user's pstack command already covers the skills it routes to.

Write the pstack model rule, `$CLAUDE_CONFIG_DIR/rules/pstack-models.md`, or `~/.claude/rules/pstack-models.md` when `CLAUDE_CONFIG_DIR` is unset. Claude Code loads every `.md` file in that folder into each new session, so the rule sets pstack's model per role everywhere.

## Values

A role value is one of these:

- `<model> <effort>`, such as `opus xhigh`. It means `model: "<model>"` and `effort: "<effort>"` on the `Agent` call.
- `inherit`. The role runs on the parent session's model, with no `model` or `effort`.
- `opencode <provider/model#variant>`, such as `opencode google-ai-plan/gemini-4-neon#high`. The role runs as an OpenCode seat through `<pstack>/scripts/opencode_seat.py`, per the Subagents section of the **poteto-mode** skill.

## Steps

### 1. Detect available models

- Claude: the `model` values the `Agent` tool schema lists (such as `opus`, `sonnet`, `haiku`, `fable`), and the `effort` values it lists.
- OpenCode: if `command -v opencode` succeeds, run `opencode auth list` and `opencode models`. Each `provider/model` line is a detected OpenCode model. Without OpenCode, or with no account logged in, every `opencode` value needs a choice. Tell the user that the Gemini seat needs OpenCode with an account, and offer `opencode auth login` (the Gemini models come from the "Google AI Ultra Plan" integration).

Never write a value you have not confirmed is available. `inherit` is always valid.

### 2. Load current state

The default role-to-model mapping is the rule shape shown in step 5. If the rule file already exists, read it and treat its `# budget` line and its role values as the current choices. Otherwise start from the defaults. A line whose role is not in step 5 is from a retired role. Drop it. Treat `inherit-parent` and `auto` as `inherit`.

### 3. Budget, map, and confirm

**(a) Ask for a budget.** Use `AskUserQuestion`, or plain text when the session has no such tool. Offer these three options with these exact labels, and name the current budget when the rule records one. With no rule, say that `large` matches the skill defaults.

- `large — xhigh reasoning`
- `medium — high reasoning`
- `small — medium reasoning`

**(b) Apply it.** Build the working table from the skill defaults, and on a re-run keep any role you changed by family, list, or `inherit`. Families are `fable`, the other Claude models, and each OpenCode model. Each role has a target effort, which is its default's effort moved by the budget. `large` keeps it, `medium` lowers it one step, and `small` lowers it two steps, on the ladder `xhigh` > `high` > `medium` > `low`. No role runs above `xhigh`, and a target at the bottom of the ladder stays there. Set the effort of every Claude value in the role, panel entries included, to the role's target. If the `Agent` tool does not list that effort, use the highest listed effort at or below the target. So `medium` turns `opus xhigh` into `opus high` and `opus high` into `opus medium`. An `opencode` value keeps its variant, because a variant is a fixed level the provider names. `inherit` does not change.

**(c) Show the roles and confirm.** Show every role with its value, marking any value not in the detected set as needing a choice. Also list each line step 2 dropped. Ask whether to accept as-is or change specific roles, offering the detected Claude models at `xhigh` or below, the detected OpenCode models, and `inherit`. For panel roles (`arena runners`, `interrogate reviewers`) the value is a list, and one runner runs per entry, so the list length sets the count. `arena cross-judge pool` is also a list, but Arena runs one judge. It tries only values from a vendor other than the parent's, in list order, so order it by preference. Every Claude model is one vendor, so with a Claude parent only `opencode` entries can judge. `swarm workers` is the default model for every worker unless a race or comparison assigns another model per arm.

### 4. Validate

Every Claude value must use a detected model and effort at `xhigh` or below. Every `opencode` value must be a detected model, and its variant must answer a probe: `opencode run --archived --model <provider/model#variant> "Reply with the word ok."` from an empty temporary directory. A rejected variant prints `Variant unavailable`. `inherit` always passes. If a chosen value fails, stop and ask again.

### 5. Write the rule

Create the `rules` folder if it is missing. Write the rule with no frontmatter, so Claude Code loads it in every session, then the comment lines, the `# budget` line with the chosen label and the effort that label names, and one line per role, using the same labels poteto-mode uses. Overwrite the whole file so re-runs stay idempotent. Never put these lines in `CLAUDE.md`. Shape:

```
# pstack model configuration. One line per role. Delete a line to fall back to the skill default.
# `<model> <effort>`: Agent tool model and effort. `inherit`: the parent session's model. `opencode <provider/model#variant>`: an OpenCode seat via <pstack>/scripts/opencode_seat.py.
# budget: large (xhigh)
feature, refactoring: opus xhigh
bug-fix: opus xhigh
perf-issue: opus xhigh
hillclimb: opus xhigh
judgment and prose: opus xhigh
arena runners: fable high, opus high, opencode google-ai-plan/gemini-4-neon#high
arena cross-judge pool: opus high, opencode google-ai-plan/gemini-4-neon#high
swarm workers: opus high
interrogate reviewers: fable high, opus high, opencode google-ai-plan/gemini-4-neon#high
```

### 6. Confirm

Tell the user the rule was written and that it applies to new sessions. Re-running this skill updates it.

### 7. Offer a verification skill (optional)

Check whether the project has a way to drive the real app for proof (a `verify-*` skill, or an existing harness). If not, offer once: "want a project-local verification skill, so agents can drive the app the way a user does and prove changes work? I can generate one with /pstack:create-verification-skill." On yes, run the **create-verification-skill** skill. On no, move on without pushing.

### 8. Offer a formal verification skill (optional)

Check whether the project already has a formal verification skill (a project skill that runs a model checker, a proof, or another verifier against the code). If not, offer once: "want a formal verification skill, so agents can prove a key property of your code holds in every case in scope, not only the cases tests reach? I can generate one with /pstack:create-formal-verification-skill." On yes, run the **create-formal-verification-skill** skill. On no, move on without pushing.
