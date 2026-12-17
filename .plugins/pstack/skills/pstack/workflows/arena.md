# Arena

Load the active environment guide from `../env/<env>.md` (see `../env/README.md`) before launching subagents, so runner syntax, parallel background spawning, read-only sandboxing, and checklist tracking follow the current runtime.

Track one checklist entry per phase (Frame, Fan out, Cross-judge, Pick, Graft, Verify) before launching anything.

## Phase A: Frame

Every candidate gets the same prompt, so the prompt is the contract.

1. State the artifact each candidate is producing.
2. Derive the rubric, 3-6 concrete gradeable criteria for what success looks like on *this* task. It is the picker's tool in Phase D. Candidates only see the task.
3. Pick the runners from the `arena runners` line in the environment's pstack configuration file (`.pstack/<env>.md` if present, else `~/.config/pstack/<env>.md`, per `../env/<env>.md`). When unconfigured, pick 3 diverse frontier coding/reasoning models across distinct model families or vendors available in the active environment, at `high` to `xhigh` reasoning effort. An `auto` or `inherit-parent` entry runs on the parent session's harness and model. If the runtime rejects a runner spec, fall back to the nearest valid model in the same family from the environment's catalog or drop the seat, keep at least two runners, and state the substitution. Spawn more seats for multiple design directions, and repeat one model when the work is generation-bound rather than judgment-sensitive. Pick each subagent's reasoning level per the Subagents section of [`SKILL.md`](../SKILL.md).
4. Give each candidate its own output location (an isolated git worktree where possible, otherwise `/tmp/arena-<slug>/candidate-<n>/`), per the **separate-before-serializing-shared-state** principle skill.

## Phase B: Fan out

Spawn all N subagents asynchronously in parallel in a single batch (per `../env/<env>.md`), each with the task, the path to the shared grounding, its own output path, and instructions to produce the artifact and a short rationale naming the alternatives it considered and what it rejected.

If a candidate produces no output, proceed with N-1 and note the dropout.

## Phase C: Cross-judge

After all Phase B candidates complete, spawn one read-only judge from the `arena cross-judge pool` line in the environment's pstack configuration file (defaulting to a pool of 2+ strong models from distinct vendors available in the active environment). The judge is never from the parent session's model vendor (variants from the same model provider count as one vendor), so pick the first available entry from another vendor. An `auto` or `inherit-parent` entry represents the parent model and never judges. If you cannot determine the parent's vendor, use the first explicit entry and note that the vendor check did not run. If the runtime rejects every cross-vendor candidate, skip the judge and say so. While you read in Phase D, the judge scores each candidate, by path label, on each rubric criterion and recommends a base.

## Phase D: Pick a base

Read every candidate end to end before picking. Score each against the rubric criterion by criterion, not on holistic feel, and compare with the cross-judge when Phase C ran one. Agreement on the base confirms the pick. Disagreement means one of you is biased or the rubric was ambiguous. Read both rationales before deciding.

Pick the base a future maintainer can extend most easily without breaking invariants. When two feel tied, prefer the cleaner boundary or smaller API, per the Laziness Protocol.

## Phase E: Graft

Walk each losing candidate once more for what is worth porting into the base, usually one or two things per candidate, not most of it. Fold each graft in by hand, per the **redesign-from-first-principles** principle skill, so the result stays coherent under one mental model. Don't paste mechanically.

If the candidates converge on one shape, that is strong agreement. Note it and ship the consensus shape. No graft is needed. If they wildly diverge, Phase A was under-specified. Reframe and re-run rather than averaging the divergence.

## Phase F: Verify

Verify the synthesized artifact like any other output, per the **prove-it-works** principle skill. If verification finds a problem the arena missed, either Phase A was wrong (re-frame and re-run) or a candidate caught it and you missed the graft (go back to Phase E). Don't paper over it.

## Outputs

One synthesized artifact, with a short synthesis note alongside naming the base and why, the cross-judge's verdict or that Phase C skipped the judge, each graft with its source candidate, what was rejected and why, any convergence or dropouts, and the verification result.
