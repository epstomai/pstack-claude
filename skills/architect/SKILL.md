---
name: architect
description: "Sketch types, signatures, and module structure before code, then stay in the loop while implementation fills in. Use for /pstack:architect, 'architect this', 'design this', or non-trivial work where jumping to code would lock in the wrong shape."
disable-model-invocation: true
---

# Architect

pstack skills named here live at `<pstack>/skills/<name>/SKILL.md`, where `<pstack>` is `${CLAUDE_PLUGIN_ROOT}`, and a principle named in bold is `principle-<name>`. Read a skill's file to run it, and never call the Skill tool for one. pstack skills are user-invoked only, and the user's pstack command already covers the skills it routes to.

Before writing code, trace every system the change touches, then sketch two different shapes for it (types, signatures, module boundaries) and pick the one where each piece of state has one owner, each task has one way to do it, and callers need to know least. Redesign instead of patching if workarounds repeat.

For a large or contested design, run the **arena** skill instead of sketching alone.
