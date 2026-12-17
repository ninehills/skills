# Conditional Module: Long Unattended Tasks

Load this file alongside `references/step-3-brief-and-checklist.md` **only** when the coding agent will run unattended for an extended period (for example, overnight runs, autonomous loops, or long batch jobs).

## Mandatory Unattended Safeguards

Incorporate every item below into the relevant sections of the task brief (`Actions that must stop and ask me`, `Scope and no-go zones`, `How to prove it is right`, and `How to report back`):

1. **Programmatic Completion Condition**
   Specify an objective exit check that a program or script can verify. Never define completion as `"work for N hours"`.

2. **Isolated Workspace**
   Require the agent to operate inside an isolated workspace (a dedicated Git worktree or dedicated directory) so nothing outside it is modified.

3. **Pre-Agreed Action Boundaries**
   Explicitly list which actions are pre-approved to run autonomously and which actions force an immediate halt.

4. **Concrete Stall Timeout**
   Set an explicit stall threshold in minutes (pick a concrete number, such as `15` or `30` minutes). If no measurable progress occurs within that window, the agent must stop and write down the exact blocker. It must never loosen acceptance criteria or declare partial work complete to escape a stall.

5. **Wait Caps for Subprocesses**
   Enforce explicit timeout caps on subagents and background commands. Forbid unbounded polling loops.

6. **Single-Flight Verification**
   Never run two instances of the same verification command or test suite concurrently.

7. **Live Decision Log**
   Require the agent to maintain an append-only decision log as work happens, recording one row per key decision with six columns: `time`, `phase`, `decision`, `reason`, `evidence_location`, and `result`.
