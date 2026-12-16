# Poteto help

Answer the user's question about pstack, hand them a prompt they can send, and link the local skill or environment file the answer came from. For a help question, don't start the work. The user asked how, and a pstack run spends real tokens, so let them send the prompt.

A message that asks for work, such as "use pstack to fix this bug", is not a help question. Read [`../SKILL.md`](../SKILL.md) and start from its Step 0 (`env` selection).

This file maps questions to the skills, playbooks, and environment adapters that hold the answers. Read the file you route to before you quote it, and trust it when it disagrees with this map.

## Find out what they need

Infer the need from the message and the conversation. A named situation, such as "which skill reviews a PR?", goes straight to its section. If the need is still unclear, ask one multiple-choice question with these options, then answer only the section they pick:

- Get set up (environment & models)
- Start a task with `/pstack`
- Pick a skill for a situation
- Fix a run that went wrong
- Make pstack my own

Check the state that changes the answer, and mention it only when it does:

- Available environment adapters live in [`../env/`](../env/README.md) (for example [`../env/zeron.md`](../env/zeron.md)).
- No `.pstack/<env>.md` or `~/.config/pstack/<env>.md` for the user's active environment means `/pstack setup` hasn't run for that `env`, so every role uses capability-tier defaults.
- No `verify-*` skill or other app harness in the project means agents have no scripted way to drive the app. Mention `/pstack create-verification-skill` when the question is about proving a change works.
- No formal verification skill in the project means no property is checked past what tests reach. Mention `/pstack create-formal-verification-skill` when the question is about a race, an invariant, or another case tests rarely hit. When one exists and the code it covers changed after the commit it records as last in sync, mention `/pstack maintain-formal-verification-skill` if the question touches that code.

When the model config for the active `env` is missing and it matters (new user, setup or cost question, or model-dependent workflow), ask at most once per chat whether they want to run `/pstack setup` now or later.

## Get set up

1. Check [`../env/README.md`](../env/README.md) to confirm which environment adapter matches your runtime (for example `zeron` via [`../env/zeron.md`](../env/zeron.md), or `generic`).
2. Run [`/pstack setup`](./setup.md). It selects `env`, detects connected harnesses, models, and reasoning levels via `../env/<env>.md`, asks for a reasoning budget, maps a runner to each role, and writes `~/.config/pstack/<env>.md` (or `.pstack/<env>.md`). Then it optionally offers `/pstack create-verification-skill` and `/pstack create-formal-verification-skill`.
3. Start a real task with `/pstack`, supplying `env` (or answering the startup `env` prompt), a goal, and a check that can pass or fail.

Offer to word their first prompt with them, per [`../references/prompting.md`](../references/prompting.md).

If cost is the worry, say where the tokens go and how to spend fewer. pstack spends extra tokens on delegated subagents and multi-model review panels. Rerun `/pstack setup` and pick a smaller reasoning budget or lighter models. A role set to `auto` or `inherit-parent` runs on the parent session's harness and model. A shorter panel list runs fewer subagents, one per entry. Save `/pstack` for work that needs rigor.

## Start a task with `/pstack`

When `/pstack` starts, **Step 0 asks for `env` first** (unless the user already included `env=<name>` in the message), loads [`../env/<env>.md`](../env/README.md), matches the task to a playbook, tracks the playbook's steps in the task checklist, and runs the other skills as the steps need them. A good prompt states `env` (optional upfront, otherwise prompted), the goal, and how to tell it's done. It doesn't hand-script a list of skills, because a hand-written sequence tends to drop or reorder steps the playbook keeps. Read [`../references/prompting.md`](../references/prompting.md) before you help word one.

Mid-chat, start a message with "new task" when the subject changes so `/pstack` matches a fresh playbook instead of treating the message as the next step of the prior task. Playbook steps delegate code and helper slices using [`../references/delegate.md`](../references/delegate.md) and [`../references/worker.md`](../references/worker.md), passing the active `env` guide path so child subagents follow the same runtime contract without re-prompting the user.

## Pick a skill

The default answer is `/pstack`, which runs most of the others when its steps need them. Name a skill directly when the user wants more or less of something than the playbook gives. Read the skill before you recommend it, and give one example prompt.

| The user wants to | Skill |
|---|---|
| Do any non-trivial task with rigor | [`/pstack`](../SKILL.md) |
| Check that the agent understood their goal and the problem before it starts | [`/pstack in-your-own-words`](./in-your-own-words.md) |
| Get a prompt rewritten deeper, not bigger, before sending it: what a top professional would add, their raw material and methods, and an outside check. It returns the prompt and doesn't do the task | [`/pstack sharpen`](./sharpen.md) |
| Learn the expert words for what they're building, including words borrowed from neighboring fields, with every cited source checked, and get their description rewritten with them | [`/pstack reframe`](./reframe.md) |
| Know how code works now, or where new code should live | [`/pstack how`](./how.md) |
| Know why code is shaped this way, or where a number came from | [`/pstack why`](./why.md) |
| Understand a change or subsystem, explained plainly | [`/pstack teach`](./teach.md) |
| Catch up on their own recent work on a topic | [`/pstack recall`](./recall.md) |
| Catch up on what changed in this chat since their last message, in plain words and small visuals, with every item waiting on them listed and decidable from the reply alone | [`/pstack ketchup`](./ketchup.md) |
| Catch up like `/pstack ketchup`, in a short subtitled video of slides, with the waiting calls as text under it | [`/pstack ketchup-video`](./ketchup-video.md) |
| Know what a small diff could break outside itself | [`/pstack blast-radius`](./blast-radius.md) |
| Settle types and module shape before code that crosses a function boundary | [`/pstack architect`](./architect.md) |
| Get several attempts at one brief, merged into the best one | [`/pstack arena`](./arena.md) |
| Run parallel checks over slices, or race workers across isolated sandboxes or worktrees | [`/pstack swarm`](./swarm.md) |
| Have different models review a diff and try to break it | [`/pstack interrogate`](./interrogate.md) |
| Fix a bug test-first when a cheap local test exists | [`/pstack tdd`](./tdd.md) |
| Apply TypeScript rules to `.ts` or `.tsx` work | [`/pstack typescript-best-practices`](./typescript-best-practices.md) |
| Strip comments before review, using a reviewer that didn't write them | [`/pstack no-comments`](./no-comments.md) |
| Clean AI tells out of prose | [`/pstack unslop`](./unslop.md) |
| Write docs, an RFC, a README, a PR description, or a commit message to a standard | [`/pstack technical-writing`](./technical-writing.md) |
| Hear the last reply again in plain words | [`/pstack bro`](./bro.md) |
| Give agents a scripted way to drive the app and prove behavior | [`/pstack create-verification-skill`](./create-verification-skill.md) |
| Bring a verification skill and its feature map back in line with the app | [`/pstack maintain-verification-skill`](./maintain-verification-skill.md) |
| Formally verify a race, invariant, or other property that tests rarely reach | [`/pstack create-formal-verification-skill`](./create-formal-verification-skill.md) |
| Bring a formal verification back in line after the code it covers changed, and learn whether a failure is drift or a bug | [`/pstack maintain-formal-verification-skill`](./maintain-formal-verification-skill.md) |
| Show a TLA+ model or a Lean 4 proof as Mermaid charts, with the shortest path to each rule break or unproven gap | [`/pstack statechart`](./statechart.md) |
| Vet a performance number before reporting or acting on it | [`/pstack benchmark-checklist`](./benchmark-checklist.md) |
| Run a large or cross-cutting change, or one to review after stepping away | [`/pstack figure-it-out`](./figure-it-out.md) |
| Keep a decision log during a run, and review it afterward | [`/pstack show-me-your-work`](./show-me-your-work.md) |
| Configure harnesses, models, and reasoning budget for an environment | [`/pstack setup`](./setup.md) |
| Turn their own working habits into a personal mode skill | [`/pstack automate-me`](./automate-me.md) |
| Turn what a finished task taught into skill edits | [`/pstack reflect`](./reflect.md) |
| Stop agents from repeating the same mistakes in this repo | [`/pstack correct`](./correct.md) |
| Audit agent-facing prose, replace enforceable rules with code and checks, and prune the rest by blinded ablation | [`/pstack no-prose`](./no-prose.md) |
| Build a page whose buttons wake an agent or automation bot over a webhook | [`/pstack make-bot-ui`](./make-bot-ui.md) |
| Find their way around pstack | `/pstack help` |

If a workflow file under `workflows/` is missing from the table, read its H1 heading and opening paragraph to route. Principle files live under `../principles/<name>.md`.

Close calls:

- `/pstack how` explains what the code does. `/pstack why` explains the reasons. `/pstack teach` runs one or both and explains the result plainly.
- `/pstack arena` gives every worker the same brief and merges the best parts. `/pstack swarm` splits work into slices or a race and returns one report.
- `/pstack interrogate` reviews the diff. `/pstack blast-radius` looks for breakage outside the diff and proves the one fact that makes the change safe.
- `/pstack recall` rebuilds context across recent chats. `/pstack ketchup` covers only this chat since the user's last message. Resuming one specific chat or branch is the Session pickup playbook.
- `/pstack figure-it-out` designs one rigorous run. The Autonomous run playbook drives one task to a finish condition.
- `/pstack correct` starts from recurring agent mistakes and encodes fixes. `/pstack no-prose` audits existing docs, rules, and skills top-down and deletes prose that fails blinded ablation.

## Playbooks and principles

Playbooks are step lists inside `/pstack`, not standalone skills, so they have no separate slash command. Inside `/pstack`, describing the task picks one, and these phrases name one directly:

- "babysit this pr" or "check on pr 123" runs Babysit. It drives the PR to merge-ready and stops there. It doesn't merge unless the user asks to merge, land, or ship.
- "land the stack" runs Shipping.
- "take over this branch" runs Session pickup.
- "pause safely" runs Pause safely.
- "full autopilot on this queue" runs Autopilot-full. "autopilot, don't merge" runs Autopilot-stack.
- "run the eval playbook" runs Eval.

The Playbooks section of [`../SKILL.md`](../SKILL.md) lists all twenty-two playbooks. For work that spans phases or stacked PRs, asking `/pstack` for a plan runs the [Multi-phase plan playbook](../playbooks/multi-phase-plan.md), which writes the plan and doesn't implement it. For a design question, the Prototype playbook or `/pstack architect` settles it in code first.

Principles are one-rule skills that `/pstack` indexes inline and reads in full when applied. Users can also steer with principle names directly, as in "apply prove it works. show me the real output."

## Fix a run that went wrong

| Symptom | Fix |
|---|---|
| Wrong subagent tool or model format was used | Make sure the matching `env` (e.g. `zeron`) was selected at `/pstack` startup and [`../env/<env>.md`](../env/README.md) was read. |
| A question got treated as the next step of the last task | Start the message with "new task", or say the turn doesn't need the mode. |
| A new model choice had no effect | Verify `~/.config/pstack/<env>.md` (or `.pstack/<env>.md` if present, which takes precedence) matches the active `env`. |
| Runs cost more than expected | Rerun `/pstack setup` with a smaller budget (`medium` or `small`) or fewer panel runners. |
| Parallel agents overwrote each other | Give each agent its own git worktree (`cwd`), or isolate them on separate cloud/remote sandboxes per `../env/<env>.md`. |
| An unattended run moved but finished nothing | Define done as an executable predicate that passes or fails, never a duration. |
| The reply claims success from a green build | Ask for the real command, flow, stored value, or profile (`principle-prove-it-works`). |

For a run that drifts, [`../references/prompting.md`](../references/prompting.md) has one-line steers, and [`../references/recipes.md`](../references/recipes.md) has copy-ready prompt templates.

## Make pstack my own

- Add a new `<name>.md` under [`../env/`](../env/README.md) whenever you bring pstack to a new agent runtime or orchestrator.
- [`/pstack automate-me`](./automate-me.md) drafts a personal mode skill from the user's own history, to use alongside `/pstack`.
- [`/pstack reflect`](./reflect.md) after a session turns its lessons into skill edits the user approves.
- `/pstack write a skill for <workflow>` runs the authoring playbook. The eval playbook tests a skill change blind.
- Fix a misbehaving skill in its own PR, not inside the feature work where it went wrong.

## Reply

Lead with the answer. Give at most one example prompt in a code block, adapted from [`../references/recipes.md`](../references/recipes.md) when one fits, then the link to that file. Keep it short unless the user asked for the whole map.
