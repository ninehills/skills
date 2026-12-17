# Setup pstack

Write the per-environment role configuration file (`~/.config/pstack/<env>.md` by default, or `.pstack/<env>.md` for a project-local override) that sets pstack's harness, model, and reasoning effort per role.

## Steps

### 0. Select the environment

Inspect `../env/*.md` (excluding `README.md`) to list available environment adapters (such as `zeron`), plus `generic` for runtimes without a dedicated adapter. If the user has not already named `env` in their request, ask which `env` to configure first (using the runtime's structured multiple-choice question tool when available, otherwise plain text) and wait for the answer. Read `../env/README.md` and `../env/<env>.md` in full before proceeding.

### 1. Detect available harnesses, models, and reasoning levels

Follow the discovery instructions in `../env/<env>.md`:

- In multi-harness environments (such as Zeron), enumerate connected harnesses first, then enumerate the available models and supported reasoning levels for each connected harness, formatting each concrete runner spec in the syntax `../env/<env>.md` defines (for example `<harness>:<model>@<reasoning>` in Zeron).
- In single-harness environments, enumerate the model identifiers and reasoning/effort levels that subagent spawning accepts.
- If automatic discovery is unavailable, ask the user to list the harnesses/models they want to use.

Never write an unverified runner spec. The aliases `inherit-parent` and `auto` are always valid.

### 2. Load current state

Check `.pstack/<env>.md` (when updating an existing project-local config or when the user asked for project-scoped config) and `~/.config/pstack/<env>.md`. If the target config file already exists, read its `# budget` line and role values as the current choices. Drop any line whose role name is not one of the nine standard roles in step 5, and tell the user which retired lines were dropped.

### 3. Budget, map, and confirm

**(a) Ask for a reasoning budget.** Use the runtime's structured multiple-choice question tool when available, otherwise plain text. Offer these three options with these exact labels, and name the current budget when an existing config records one. With no existing config, note that `large` matches the skill defaults.

- `large — xhigh reasoning`
- `medium — high reasoning`
- `small — medium reasoning`

**(b) Build the candidate role table.** Map the nine standard roles from the detected catalog, preserving any user-customized role family/harness or alias (`inherit-parent`, `auto`) on a re-run:

- Deep code, prose, and judgment roles (`feature, refactoring`, `bug-fix`, `perf-issue`, `hillclimb`, `judgment and prose`): base target effort is `xhigh`, shifted down by budget (`large` = `xhigh`, `medium` = `high`, `small` = `medium`) on the ladder `xhigh` > `high` > `medium` > `low`. Pick the strongest coding/reasoning runner from the detected catalog.
- Mechanical and fan-out worker role (`swarm workers`): base target effort is `high`, shifted down by budget (`large` = `high`, `medium` = `medium`, `small` = `low`). Pick a strong, fast coding runner.
- Diverse panel roles (`arena runners`, `interrogate reviewers`): list 2 to 3 runners across distinct model families/vendors (and distinct connected harnesses where supported), with base target effort `high` to `xhigh` shifted by budget. One subagent spawns per list entry.
- Cross-judge role (`arena cross-judge pool`): ordered preference list of 2+ strong models from distinct vendors so Arena can pick the first entry whose vendor differs from the parent session's model vendor (`inherit-parent` and `auto` never judge).

Clamp every runner's reasoning effort to `xhigh` at most, and if a chosen model's supported reasoning levels do not include the target level, pick the highest supported level at or below the target (or omit the reasoning token when the model exposes no configurable reasoning levels).

**(c) Show the roles and confirm.** Present the complete nine-role table, flagging any entry that could not be matched from the detected catalog. Ask whether to accept as-is or customize specific roles (offering detected runners at `<= xhigh` plus `inherit-parent` and `auto`, and allowing user-level `~/.config/pstack/<env>.md` vs project-local `.pstack/<env>.md` placement).

### 4. Validate

Every non-alias runner spec must exist in the detected catalog for `<env>` with a supported reasoning level at `xhigh` or below. `inherit-parent` and `auto` always pass. If any chosen entry is unavailable or disconnected, ask again before writing.

### 5. Write the configuration file

Write `~/.config/pstack/<env>.md` (or `.pstack/<env>.md` when project-scoped, creating parent directories as needed) idempotently by overwriting the whole file:

```markdown
# pstack model configuration. One line per role. Delete a line to fall back to the skill default.
# `inherit-parent` or `auto`: run the role on the parent session's harness and model.
# env: <env>
# defaults: 4
# budget: large (xhigh)
feature, refactoring: <primary-runner-xhigh>
bug-fix: <primary-runner-xhigh>
perf-issue: <primary-runner-xhigh>
hillclimb: <primary-runner-xhigh>
judgment and prose: <primary-runner-xhigh>
arena runners: <panel-runner-1>, <panel-runner-2>, <panel-runner-3>
arena cross-judge pool: <judge-runner-vendor-a>, <judge-runner-vendor-b>
swarm workers: <worker-runner-high>
interrogate reviewers: <panel-runner-1>, <panel-runner-2>, <panel-runner-3>
```

### 6. Confirm

Report the written file path and active `env`. Re-running `/pstack setup` updates it in place.

### 7. Offer a verification skill (optional)

Check whether the project has a scripted way to drive the real app for proof (a `verify-*` skill, or an existing E2E/integration harness). If not, offer once: "Want a project-local verification skill so agents can drive the app the way a user does and prove changes work? I can generate one with `/pstack create-verification-skill`." On yes, read and follow [`./create-verification-skill.md`](./create-verification-skill.md). On no, move on.

### 8. Offer a formal verification skill (optional)

Check whether the project already has a formal verification skill (a project skill that runs a model checker, prover, or code verifier). If not, offer once: "Want a formal verification skill so agents can prove a key property holds across every case in scope, beyond what tests reach? I can generate one with `/pstack create-formal-verification-skill`." On yes, read and follow [`./create-formal-verification-skill.md`](./create-formal-verification-skill.md). On no, move on.
