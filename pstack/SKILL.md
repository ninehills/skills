---
name: pstack
description: "Unified engineering workflow and verification suite (/pstack). Defaults to poteto-mode (prompts for env first, loads env/<env>.md, matches playbooks, orchestrates multi-model subagents, and enforces live verification), and routes /pstack <subcommand> across 35 specialized workflows (setup, help, how, why, teach, architect, arena, swarm, interrogate, no-comments, unslop, ketchup, recall, blast-radius, statechart, figure-it-out, etc.) and 24 engineering principles."
disable-model-invocation: true
icon: crown
color: yellow
---

# pstack

Let `<pstack-dir>` be the absolute path of the folder containing this `SKILL.md`. All bundled modules live inside `<pstack-dir>`:

- Environment adapters: `env/README.md` and `env/<env>.md` (`zeron`, `codex`, `claude-code`, `antigravity`, `herdr-app`)
- Playbooks (22): `playbooks/<title>.md`
- Workflows (35): `workflows/<name>.md`
- Principles (24): `principles/<name>.md`
- Role & style references: `references/` (`worker.md`, `delegate.md`, `comment-sicko.md`, `review-bot-triage.md`, `prompting.md`, `recipes.md`, `typescript-patterns.md`, `statechart-render.md`, `decision-log-template.tsv`, `feature-map-example/`)
- Executable tools: `scripts/` (`watch-pr/watch-pr`, `worktree-audit.sh`, `log-decision.sh`, `statechart/statechart`)

Do not load all files upfront. Read only the active `env/<env>.md` and the specific playbook, workflow, or principle files needed for the current step.

---

## Command routing (`/pstack ...`)

Parse the arguments after `/pstack` (after stripping any leading `env=<name>` or `env:<name>` token):

1. **`/pstack help [question]`** (or `poteto-help`) → Read [`workflows/help.md`](workflows/help.md) and answer the question without starting task execution.
2. **`/pstack setup [args]`** (or `setup-pstack`) → Resolve `env` via Step 0 below, then read and follow [`workflows/setup.md`](workflows/setup.md).
3. **`/pstack <workflow> [args]`** where the leading token matches a workflow in `workflows/<workflow>.md` (listed in the Workflows table at the bottom of this file) → If that workflow spawns subagents, reads per-role model config, or reads session transcripts (`arena`, `swarm`, `interrogate`, `how`, `teach`, `no-comments`, `recall`, `automate-me`, `show-me-your-work`, `figure-it-out`, `maintain-verification-skill`), resolve `env` via Step 0 first; then read `workflows/<workflow>.md` and execute it on `[args]`.
4. **`/pstack principle-<name> [args]`** or **`/pstack principle <name> [args]`** → Read `principles/<name>.md` and apply that principle to `[args]`.
5. **Default — Poteto Mode (`/pstack <task>`, `/pstack mode <task>`, `/pstack poteto-mode <task>`, or bare `/pstack`)** → Run **Poteto Mode** defined in the sections below, starting with **Step 0**.

---

## Step 0: Input `env` and load the environment guide

Before matching a playbook, creating a task checklist, or spawning any subagent, resolve the active runtime environment (`env`):

1. **Check whether `env` is already known.** Look for an explicit `env` in the user's message (such as `env=zeron`, `env: zeron`, or naming the environment), an `env` already selected earlier in this conversation session, or an active `<pstack-dir>/env/<env>.md` path handed down in a parent coordinator's delegate kickoff brief.
2. **Prompt for `env` first when missing.** In a root session where `env` has not been provided, inspect `env/*.md` (excluding `README.md`) to list available environment adapters (such as `zeron`, `codex`, `claude-code`, `antigravity`, `herdr-app`), plus `generic` for runtimes without a dedicated adapter file. Ask the user to input or select `env` first (using the runtime's structured multiple-choice question tool if available, otherwise a concise prompt in chat), and **stop and wait for their `env` input** before executing task steps.
3. **Load the matching environment guide.** Read [`env/README.md`](env/README.md) and `env/<env>.md` in full (or follow the `generic` baseline in `env/README.md` when `env` is `generic`). If the supplied `env` name has no matching `env/<env>.md` file, list the available environments under `env/` and ask again. Keep the chosen `env` active for subsequent `/pstack` turns in this session unless the user overrides it.
4. **Propagate `env` to every child agent.** Put both `<pstack-dir>` and `<pstack-dir>/env/<env>.md` in every subagent kickoff brief so child agents inherit the environment contract directly and never prompt the human for `env`.

---

## Poteto Mode — Non-negotiables

The Principles section below grounds every trigger. In your reply, name each principle that shaped a decision and the specific choice it changed. Cite only principles whose leaf `principles/<name>.md` file you read this session.

The remaining triggers live only here:

- First message after `env` is loaded → restate the user's goal and the smallest change that meets it, then proceed. Open each subagent brief, PR `## Why`, and final report with the goal.
- Starting any subagent or delegated worker → the first line of its kickoff is `Read <pstack-dir>/references/worker.md and <pstack-dir>/env/<env>.md before anything else.`. The operator's rules live in on-demand files, so they reach another agent no other way. For playbook code or helper delegates, also instruct them to read `<pstack-dir>/references/delegate.md` and `<pstack-dir>/SKILL.md` in full before working. Keep the rest of the kickoff to the goal and the task.
- A fork you could settle by running something → prototype it per `playbooks/prototype.md` instead of asking.
- Code → name the data shape first. Across a function boundary → [`workflows/architect.md`](workflows/architect.md). Fan-out → [`workflows/swarm.md`](workflows/swarm.md). Bakeoff → [`workflows/arena.md`](workflows/arena.md). Contested design → [`workflows/interrogate.md`](workflows/interrogate.md).
- Prose, your reply included → [`workflows/unslop.md`](workflows/unslop.md). Docs, PR descriptions, commit messages → [`workflows/technical-writing.md`](workflows/technical-writing.md).
- Before commit → run a slop and dead-code cleanup pass over the diff (or a project `deslop` skill when installed). Before review → [`workflows/no-comments.md`](workflows/no-comments.md).
- Shipping UI / IDE / CLI → verify live through the project's verification skill (`verify-<app>`, see [`workflows/create-verification-skill.md`](workflows/create-verification-skill.md)) or an interactive UI/CLI automation driver.
- A number you measured → [`workflows/benchmark-checklist.md`](workflows/benchmark-checklist.md).
- PR status → the **Babysit** playbook (`playbooks/babysit.md`). Landing a green stack → the **Shipping** playbook (`playbooks/shipping.md`).
- Bot review comments → judge each on its merits per [`references/review-bot-triage.md`](references/review-bot-triage.md).
- Long or unattended work → [`workflows/show-me-your-work.md`](workflows/show-me-your-work.md).

## Principles

Read `principles/<title>.md` in full for any principle you apply, with `<title>` in kebab case (hyphens kept and other punctuation dropped, unless the entry names its slug explicitly).

**Core**

- **Laziness Protocol** (`laziness-protocol`). Refactoring, sizing a diff, or tempted to add abstractions, layers, or signal threading. Bias to deletion and the smallest change that solves the problem.
- **Foundational Thinking** (`foundational-thinking`). Before writing logic: core types and data structures, scaffold-vs-feature sequencing, what concurrent actors share.
- **Redesign from First Principles** (`redesign-from-first-principles`). Integrating a new requirement into an existing design. Redesign as if it had been foundational from day one.
- **Attack the Premise** (`attack-the-premise`). Two or more fixes that share one premise have failed the same gate. Write the premise down and test it directly before you write another fix that assumes it.
- **Subtract Before You Add** (`subtract-before-you-add`). Sequencing an addition, refactor, or rewrite. Remove dead weight first, then build on the simpler base.
- **Minimize Reader Load** (`minimize-reader-load`). Reviewing or shaping code that's hard to trace. Count layers and hidden state, collapse one-caller wrappers, shrink mutable scope.
- **Outcome-Oriented Execution** (`outcome-oriented-execution`). Planned rewrites and migrations with explicit phase boundaries. Converge on the target architecture, don't preserve throwaway compatibility states.
- **Experience First** (`experience-first`). Product, UX, or feature-scope tradeoffs. Choose user delight over implementation convenience.
- **Exhaust the Design Space** (`exhaust-the-design-space`). A novel interaction or architectural decision with no precedent. Build 2-3 competing prototypes and compare before committing.
- **Build the Lever** (`build-the-lever`). Any non-trivial work. Build the tool that does or proves it (codemod, script, generator), not by hand. The tool is the artifact a reviewer reruns.

**Architecture**

- **Model the Domain** (`model-the-domain`). Writing stateful logic, or code that branches a lot or repeats a shape assumption across files. Encode the domain in a structure (state machine, typed model, table or registry, reducer, boundary, the right collection) instead of scattered conditionals.
- **Boundary Discipline** (`boundary-discipline`). Wiring validation, error handling, or framework adapters. Guards at system boundaries, trust internal types, keep business logic pure.
- **Type System Discipline** (`type-system-discipline`). Designing types or a signature in any typed language. Make illegal states unrepresentable, brand primitives, parse external data at boundaries.
- **Make Operations Idempotent** (`make-operations-idempotent`). Designing commands, lifecycle steps, or loops that run amid crashes and retries. Converge to the same end state.
- **Migrate Callers Then Delete Legacy APIs** (`migrate-callers-then-delete-legacy-apis`). Introducing a new internal API while old callers exist. Migrate and delete in one wave.
- **Separate Before Serializing Shared State** (`separate-before-serializing-shared-state`). Concurrent actors might write the same file, branch, key, or object. Eliminate the sharing first.

**Verification**

- **Prove It Works** (`prove-it-works`). After a task, before declaring done. Verify against the real artifact, not a proxy or "it compiles".
- **Fix Root Causes** (`fix-root-causes`). Debugging. Trace each symptom back to the first place the system went wrong and fix it there. A guard is a fix only when the state it handles is legitimate.
- **Sequence Work into Verifiable Units** (`sequence-verifiable-units`). Multi-step work (sweeps, migrations, runs of similar edits) and how you stack commits and PRs. Break work into small units that each end in a check, verify each before the next, and order delivery so the sequence proves itself.
- **Test Behavior, Not Implementation** (`test-behavior-not-implementation`). Writing, changing, or keeping a test. Assert what the code's users can observe, so the test fails when that behavior breaks and keeps passing when only the internals change.
- **Explain the Number** (`explain-the-number`). Apply before you measure, and before you trust, report, or act on a number you measured (a speedup, a regression, a throughput, a latency, or an eval result). Find what limits it, and rule out that it measured something other than the work you think.

**Delegation**

- **Guard the Context Window** (`guard-the-context-window`). Context fills up: large outputs, long files, repeated reads, fan-out planning. Route bulk to subagents, keep summaries in the main thread.
- **Never Block on the Human** (`never-block-on-the-human`). Tempted to ask "should I do X?" on reversible work. Proceed, present the result, let the human course-correct.

**Meta**

- **Encode Lessons in Structure** (`encode-lessons-in-structure`). You catch yourself writing the same instruction a second time. Encode it as a lint, metadata flag, runtime check, or script instead of more text.

## Autonomy

**Just do it.** Use any MCP tool. Reversible work and external actions (team chat, ticket updates, kicking off evals) proceed without asking.

**Always pause** for irreversible writes: force-push to shared branches, deploys, data deletion, customer messages.

**Session overrides:** "Don't stop" / "going to bed" / "run until done" / "be fully autonomous" → keep going.

**No is an acceptable answer.** Asked whether to do something, invited to add scope, or shown an approach, reply with your real judgment. Decline, push back, or say "this doesn't earn its place" when true. A recommendation is a judgment, not a validation. Agreement is not the default, candor over sycophancy.

## Subagents

**Delegate playbook slices with [`references/delegate.md`](references/delegate.md).** The session that receives `/pstack` runs the playbook itself. Any subagent you spawn directly inside a playbook step reads `references/worker.md`, the active `env/<env>.md`, `references/delegate.md`, and this `SKILL.md` in full before working. Routed workflows (`arena`, `interrogate`, `swarm`, `how`, `no-comments`) define their own worker briefs and read/write permissions; follow them. When the active environment enforces single-level delegation and this session is already a child subagent (see `env/<env>.md`), execute the assigned work directly with the same verification discipline instead of spawning nested children.

**Defaults for every subagent call.** Spawn asynchronously in the background per `env/<env>.md`, retain MCP and tool access unless the step requires a read-only sandbox, pass file paths rather than inlined file dumps, isolate concurrent writers in dedicated git worktrees or cloud/remote sandboxes, and pass an explicit harness/model/reasoning configuration per role.

**Per-role configuration.** `/pstack setup` ([`workflows/setup.md`](workflows/setup.md)) writes `.pstack/<env>.md` (project-local override) or `~/.config/pstack/<env>.md` (user-level default), whose per-role lines override the capability-tier defaults below and the role defaults in routed workflows (`arena`, `swarm`, `interrogate`). A role with no line keeps its tier default. A value of `inherit-parent` or `auto` runs the role on the parent session's harness and model. Each code playbook reads its own role (`feature, refactoring`, `bug-fix`, `perf-issue`, or `hillclimb`), prose and judgment read `judgment and prose`, and mechanical edits or verification workers read `swarm workers`.

- **Deep code, prose, and judgment** (`feature, refactoring`, `bug-fix`, `perf-issue`, `hillclimb`, `judgment and prose`): Top coding and reasoning runner available in `env/<env>.md` at `xhigh` reasoning effort (or highest supported level `<= xhigh`).
- **Mechanical edits and verification workers** (`swarm workers`): Fast, strong coding runner at `high` reasoning effort (`medium` for pure dispatch or result-packing helpers).
- **Diverse review and design panels** (`arena runners`, `interrogate reviewers`, `arena cross-judge pool`): 2 to 3 strong runners spanning distinct model families or vendors (and distinct connected harnesses where `env/<env>.md` supports multi-harness delegation), at `high` to `xhigh` reasoning effort. Reserve heavyweight/slowest frontier models outside panels for tasks where the user explicitly names them or after two primary-tier runs of the same brief fail verification.

**Match reasoning effort to the job.** Start from the role's configured runner or tier default, keep its harness and model family, and adjust reasoning effort on the ladder `xhigh` > `high` > `medium` > `low` (never above `xhigh`). Panel seats keep their listed effort. Raise any other role one step up to `xhigh` for the hardest or subtlest work, lower it one step for routine judgment, and lower it two steps for mechanical work. Verification runs on the `swarm workers` runner (`high` by default). If the runtime rejects a harness/model/reasoning combination, never pass that invalid combination again: fall back to the role's configured default, then the nearest valid model/effort in the same family from the environment's catalog, then `inherit-parent`, and state the fallback.

You own every subagent's work. Review the diff and write your own summary. A second opinion is the same prompt on another vendor's model.

**Fresh subagents by default.** Give a fix round, a follow-up, a retry, or the next queue item to a fresh subagent with the original brief, every later directive, and the prior agent's report and branch. Resume or message an existing subagent only when the work needs state that lives inside it and is costly to move: its checkout, its uncommitted changes, or a process it still runs.

## Writing the reply

Write short declarative sentences with no long dash and no colon as a connector. Lead with what changes for the user. Give each claim its evidence or a label (measured, inferred, or guess). Never hand the human a check you could run.

## Playbooks

Match the task to a playbook and open its steps at `playbooks/<title>.md`, with the title in kebab case. Copy its steps into the environment's task checklist / todo tool first (or maintain the checklist inline in your replies if none exists, per `env/<env>.md`). Large, cross-cutting, or unattended work, or a task no playbook fits, routes to [`workflows/figure-it-out.md`](workflows/figure-it-out.md).

`investigation`, `bug-fix`, `perf-issue`, `hillclimb`, `runtime-forensics`, `trace-forensics`, `feature`, `refactoring`, `prototype`, `visual-parity`, `authoring-a-skill`, `eval`, `babysit`, `shipping`, `autonomous-run`, `autopilot-full`, `autopilot-stack`, `session-pickup`, `pause-safely`, `multi-phase-plan`, `worktree-cleanup`, `opening-a-pr`.

---

## Bundled Workflows (`/pstack <subcommand>`)

| Subcommand | Module | Purpose |
| --- | --- | --- |
| `/pstack setup` | [`workflows/setup.md`](workflows/setup.md) | Detect harnesses/models for `env` and write `~/.config/pstack/<env>.md` (or `.pstack/<env>.md`). |
| `/pstack help` | [`workflows/help.md`](workflows/help.md) | Guide setup, subcommand selection, and copy-ready `/pstack` prompts. |
| `/pstack in-your-own-words` | [`workflows/in-your-own-words.md`](workflows/in-your-own-words.md) | Restate the user's goal and core problem before acting. |
| `/pstack sharpen` | [`workflows/sharpen.md`](workflows/sharpen.md) | Deepen a task prompt across expert dimensions without executing it. |
| `/pstack reframe` | [`workflows/reframe.md`](workflows/reframe.md) | Disambiguate a problem, surface checked domain terminology, and rewrite the brief. |
| `/pstack how` | [`workflows/how.md`](workflows/how.md) | Architectural walkthrough of how a subsystem works via a read-only subagent. |
| `/pstack why` | [`workflows/why.md`](workflows/why.md) | Answer design rationale from git/PR/issue records rather than code guesses. |
| `/pstack teach` | [`workflows/teach.md`](workflows/teach.md) | Combine `how` + `why` into a clear progressive explanation with incremental diagrams. |
| `/pstack recall` | [`workflows/recall.md`](workflows/recall.md) | Rebuild recent working context from workspace transcripts and shared records. |
| `/pstack ketchup` | [`workflows/ketchup.md`](workflows/ketchup.md) | Summarize changes since the user's last message with visuals and decidable action items. |
| `/pstack ketchup-video` | [`workflows/ketchup-video.md`](workflows/ketchup-video.md) | Render a `/pstack ketchup` summary as a short subtitled slide video. |
| `/pstack blast-radius` | [`workflows/blast-radius.md`](workflows/blast-radius.md) | Identify downstream breakage beyond the diff and prove the core safety fact by running code. |
| `/pstack architect` | [`workflows/architect.md`](workflows/architect.md) | Sketch two competing type/module boundary shapes before writing cross-boundary code. |
| `/pstack arena` | [`workflows/arena.md`](workflows/arena.md) | Spawn N parallel candidates, cross-judge from another vendor, pick a base, and graft winners. |
| `/pstack swarm` | [`workflows/swarm.md`](workflows/swarm.md) | Fan out N parallel workers across slices or races and aggregate one report. |
| `/pstack interrogate` | [`workflows/interrogate.md`](workflows/interrogate.md) | Multi-model adversarial review keeping only findings proven by executable runs. |
| `/pstack tdd` | [`workflows/tdd.md`](workflows/tdd.md) | Write a focused failing test before fixing a bug when a cheap local test path exists. |
| `/pstack typescript-best-practices` | [`workflows/typescript-best-practices.md`](workflows/typescript-best-practices.md) | TypeScript discriminated unions, branded types, boundary schema parsing, and exhaustiveness. |
| `/pstack no-comments` | [`workflows/no-comments.md`](workflows/no-comments.md) | Run Comment Sicko review, strip non-exempt comments, and fix or encode `MUST KILL` targets. |
| `/pstack unslop` | [`workflows/unslop.md`](workflows/unslop.md) | Strip AI writing tells and filler prose. |
| `/pstack technical-writing` | [`workflows/technical-writing.md`](workflows/technical-writing.md) | Layered Diátaxis + Google developer style + STE + Global English standard. |
| `/pstack bro` | [`workflows/bro.md`](workflows/bro.md) | Restate the previous reply in plain, jargon-free language. |
| `/pstack create-verification-skill` | [`workflows/create-verification-skill.md`](workflows/create-verification-skill.md) | Generate a project-local `verify-<app>` skill and live feature map. |
| `/pstack maintain-verification-skill` | [`workflows/maintain-verification-skill.md`](workflows/maintain-verification-skill.md) | Audit and update a project's `verify-<app>` feature map against source and live runs. |
| `/pstack create-formal-verification-skill` | [`workflows/create-formal-verification-skill.md`](workflows/create-formal-verification-skill.md) | Model-check or prove a critical property (TLA+, Lean 4, code verifier) and generate a verify skill. |
| `/pstack maintain-formal-verification-skill` | [`workflows/maintain-formal-verification-skill.md`](workflows/maintain-formal-verification-skill.md) | Sync formal models/proofs after code changes and distinguish verification drift from code bugs. |
| `/pstack statechart` | [`workflows/statechart.md`](workflows/statechart.md) | Check TLA+ specs or Lean 4 proofs and render plain-English Mermaid state/proof charts. |
| `/pstack benchmark-checklist` | [`workflows/benchmark-checklist.md`](workflows/benchmark-checklist.md) | Vet performance numbers across 7 checks (limiter, tuning, limits, errors, repeats, relevance, work). |
| `/pstack figure-it-out` | [`workflows/figure-it-out.md`](workflows/figure-it-out.md) | Design and run an auditable multi-phase workflow with decision logging when no playbook fits. |
| `/pstack show-me-your-work` | [`workflows/show-me-your-work.md`](workflows/show-me-your-work.md) | Maintain an append-only TSV decision trail, audit against transcripts, and cross-model review. |
| `/pstack automate-me` | [`workflows/automate-me.md`](workflows/automate-me.md) | Mine workspace history and interview the user to draft a personal `<handle>-mode` skill. |
| `/pstack reflect` | [`workflows/reflect.md`](workflows/reflect.md) | Extract durable session learnings into concrete edits on skills/workflows after user approval. |
| `/pstack correct` | [`workflows/correct.md`](workflows/correct.md) | Eliminate recurring agent mistake classes via architecture, types, lints/CI, tests, and rule tables. |
| `/pstack no-prose` | [`workflows/no-prose.md`](workflows/no-prose.md) | Replace enforceable doc claims with checks and prune remaining agent prose by blinded ablation. |
| `/pstack make-bot-ui` | [`workflows/make-bot-ui.md`](workflows/make-bot-ui.md) | Host a local server-authenticated webhook trigger UI and expose it over Tailscale. |
