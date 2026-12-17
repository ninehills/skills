# Swarm

Load the active environment guide from `../env/<env>.md` (see `../env/README.md`) for parallel worker spawning, cloud/worktree isolation, and runner configuration.

## Start

Track one checklist entry per phase before launching anything.

1. Frame
2. Fan out
3. Aggregate
4. Report

## Phase A: Frame

1. State the done predicate and the artifact or report the swarm must return.
2. Choose the shape. Partition into slices, race N workers on identical briefs, or mix both. For a race or mixed shape, declare `first pass`, `rank all`, or `best-of` before spawning.
3. Pick the worker runner from the `swarm workers` line in the environment's pstack configuration file (`.pstack/<env>.md` if present, else `~/.config/pstack/<env>.md`, per `../env/<env>.md`). If unconfigured, use a strong, fast coding model available in the active environment at `high` reasoning effort. For `auto` or `inherit-parent`, inherit the parent session's harness and model. If the runtime rejects a runner spec, fall back to the nearest valid model in the same family from the environment's catalog and say so. For a model race, name each arm's runner up front. Pick each subagent's reasoning level for the job, per the Subagents section of [`SKILL.md`](../SKILL.md).
4. Give each worker its own writable output or worktree when it writes. When workers verify or measure commits, each brief names the exact SHAs. A measurement brief also names the method (sample count, what one sample is, order). The worker records both in its result.

## Phase B: Fan out

Spawn all N workers asynchronously in parallel (per `../env/<env>.md`) using the step 3 runner. Isolate workers in cloud/remote sandboxes when supported and appropriate, or in dedicated local git worktrees when workers need local machine state or local repositories.

When a worker must start from a non-default branch, specify that base branch or instruct the worker to check it out first in its isolated workspace.

Every brief stands alone. Include the goal, scope, exact slice or race arm, how to verify, and what to report. Reports use `PASS`, `ISSUES`, or `BLOCKED` with evidence. A worker that can prove a defect reports `ISSUES` and lists every issue it can prove, not only the first.

If a worker drops out, proceed with N-1 and note it.

## Phase C: Aggregate

Read the terminal results. Drop a result that does not record the SHAs and method its brief names, and respawn that worker once. After a second miss, record a gap. A gap does not count as a pass. For coverage, every required slice needs a result. For a race, apply the selection rule declared up front. Use first pass, rank all, or best-of. Do not paste raw worker dumps.

## Phase D: Report

Return one consolidated in-chat report with a result table, issue one-liners, gaps or dropouts, and the race rule when used.
