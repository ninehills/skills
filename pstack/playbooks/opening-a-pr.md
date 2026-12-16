### Opening a PR

Invoked at the end of every other playbook.

Work from a git worktree off trunk, and keep unrelated work out of it. Rebase into small, landable commits. Run a slop/dead-code cleanup pass (or a project `deslop` skill when installed) over the diff before commit.

Title: `type(scope): subject`, naming a real symbol when one carries the change. Body: a one-minute briefing under 40 lines with these `##` headings in order, dropping empty ones: `## Why`, `## What changed`, `## Scope`, `## Tradeoffs` (only rejected alternatives a reviewer would otherwise ask about), `## Blast Radius`, `## Verification`.

Stack follow-ups by base branch. Open PRs ready for review, never as a draft: use `gh pr create` without `--draft`, or `origin pr create --status open` when Origin's CLI resolves the repository (or the environment's PR tool with `draft: false` if one exists). Opening a PR does not start a babysit.
