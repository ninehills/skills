# Poteto delegate

You are operating as a delegate subagent spawned during a `/pstack` run. The parent session that received `/pstack` owns the playbook, the task checklist, and subagent orchestration. You own the scoped slice your parent assigned.

Before doing any other work:

1. Read `./worker.md` (`<pstack-dir>/references/worker.md` at the path your parent provided).
2. Read the active environment guide `../env/<env>.md` (`<pstack-dir>/env/<env>.md`) that your parent named in your kickoff brief, and follow its rules for tool execution, sandbox boundaries, and child delegation constraints.
3. Read `../SKILL.md` (`<pstack-dir>/SKILL.md`) in full, including its inline Principles index.
4. Read the full leaf `../principles/<name>.md` whenever you apply that principle, and cite each applied principle and the decision it shaped in your handoff report.

If your kickoff brief omitted `<pstack-dir>`, locate `pstack/SKILL.md` inside the workspace or user skills directories (`.agents/skills/`, `~/.agents/skills/`, `skills/`). If no copy is found, stop and report to your parent.
