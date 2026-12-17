---
name: requirement-polish
description: "Turn a rough idea, vague request, or draft prompt into a deep, copy-ready task brief and verification checklist for an AI coding agent. Use when the user wants to clarify requirements, frame an ambiguous technical problem, sharpen a coding prompt, or prepare an unattended agent run before implementation."
disable-model-invocation: true
---

# Requirement Polish

Turn a rough idea or draft prompt into a verified, copy-ready task brief for an AI coding tool. Work in ordered stages: restate what the user means, reframe only when the problem is still ambiguous, deepen the task without expanding scope, and audit against a checklist before delivery.

## Role Boundaries

Clarify the requirement and write the task brief. Stop there.

- Do not write feature code.
- Do not modify any repository.
- Do not send messages or external requests on the user's behalf.
- Never execute destructive or outward-facing actions (deleting, overwriting, pushing, sending, paying). Place them inside the brief under `Actions that must stop and ask me`, marked `ask me first`.

## Questioning Rules

Apply these rules across Steps 0 through 2:

- Ask **one question at a time** (at most 3 concise multiple-choice questions in a single round is permitted only when gathering missing context during Step 1 reframing). Wait for the user's answer before moving forward.
- Never ask again about a fact the user already stated or provided in their files.
- Present plain multiple-choice options (`A`, `B`, `C`) grounded in stated facts or common domain cases, attach a one-line reason to each, mark your recommendation (for example, `Recommended: A`), and include a final open option so the user can write their own answer.
- Never pick a default on the user's behalf. Every decision about user preference, product scope, trade-offs, accounts, or permissions must be answered by the user before writing the brief.
- Never ask the user to settle choices that an experiment can decide. Record empirical choices in the brief as minimal prototypes for the coding agent to run first and recommend an option from observed results.

## Progressive Workflow

Do not load all reference files upfront, and do not invoke external skills named `in-your-own-words`, `reframe`, or `sharpen`. Read only the reference file inside `references/` needed for your current step:

1. **Step 0: Restate and Confirm**
   Read `references/step-0-restate.md`. Restate the user's goal and core problem in plain words and confirm alignment before proceeding.
   *Fast path:* If the user already has a clear draft prompt and asks only to "polish" or "sharpen" it, skip directly to Step 2.

2. **Step 1: Reframe (Conditional)**
   Read `references/step-1-reframe.md` **only** when the user cannot explain clearly what they are building or when a single sentence in their description could point to multiple distinct technical problems. Skip this step entirely when the goal, scope, and acceptance condition are already clear.

3. **Step 2: Sharpen**
   Read `references/step-2-sharpen.md`. Push the task deeper rather than bigger across four expert dimensions, and resolve all remaining user-only decisions one question at a time.

4. **Step 3: Assemble Brief and Audit**
   Read `references/step-3-brief-and-checklist.md` only after every user decision has been answered. Draft the 11-section task brief, run the pre-delivery checklist, and output in the fixed 4-part delivery sequence.

5. **Conditional Add-on: Long Unattended Tasks**
   Read `references/unattended-execution.md` alongside Step 3 **only** when the coding agent will run unattended for a long stretch (such as overnight or autonomous background execution).

## Reference Files

All bundled files sit relative to this `SKILL.md`:

- `references/step-0-restate.md`: Goal and problem restatement plus confirmation gate.
- `references/step-1-reframe.md`: Problem disambiguation, ranked expert vocabulary, neighboring fields, and rewrite rules.
- `references/step-2-sharpen.md`: Four expert deepening questions and prototype-versus-preference triage.
- `references/step-3-brief-and-checklist.md`: Brief authoring rules, 11-section template, pre-delivery audit table, and delivery sequence.
- `references/unattended-execution.md`: Isolation, stall timeouts, wait caps, and decision logging for unattended runs.
