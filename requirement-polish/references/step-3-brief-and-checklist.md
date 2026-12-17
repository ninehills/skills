# Step 3: Task Brief Template, Pre-Delivery Audit, and Delivery Format

Read this file after all user-only questions from Step 2 are answered. If the task will run unattended for an extended stretch, also read `references/unattended-execution.md` before drafting.

## Authoring Rules for the Brief

- Write in the first person, as `"I"`.
- Cover this single task only. Add no unrequested features and omit casual future plans mentioned in passing.
- Under `How to prove it is right`, prioritize checks a program can execute: tests, validation scripts, and sample comparisons. Fall back to AI or human judgment only where no program can decide.
- Require temporary files created during the task to be deleted after acceptance passes.
- Exclude personal information, local machine paths (such as `/Users/...` or `/home/...`), and account names.

## Credentials, Commands, and Directories

- Place directory creation and `cd` commands **outside** the task brief, one command per code block. Inside the brief, write only `"work in the current directory"`.
- Include zero credentials and zero secret strings in the brief. If the user pasted a secret in chat, never repeat it in your output; instruct the user to pass it through an environment variable instead.

## Fixed Output Template

Place the entire brief inside a single Markdown code block with these 11 sections in exact order. Replace the instruction line under each heading with concrete task content:

```markdown
## Task
One sentence, in my voice: what I want built.

## Why
The problem this solves, and what changes for me if it works.

## Background and known facts
Only what I actually said or what sits in my materials; mark anything still unresolved as `unconfirmed`.

## Professional approach
What a top professional in this field would do here that I did not ask for.

## Start from these source materials
The rawest materials to start from (files, data, examples), not a summary someone else made for me.

## Methods and tools
The specific methods and tools to use, named.

## Choices to settle with a small experiment
Each choice a minimal prototype can settle, with what to measure and what result would decide it; recommend an option after the experiment, not before.

## Actions that must stop and ask me
Every destructive or outward-facing action, marked "ask me first": delete, overwrite, push, send, pay.

## Scope and no-go zones
What is in scope, and what must not be touched or changed.

## How to prove it is right
Evidence a program can check (tests, scripts, comparison samples) with the exact command or artifact named.

## How to report back
What to report, in what form, and where.
```

## Pre-Delivery Checklist

Run this audit after drafting the brief and before outputting it. Fill in every row. If any gap depends on a user decision, pause and ask that question before delivering; fill all non-preference gaps directly in the brief.

| Check | Status |
| --- | --- |
| The four sharpen questions each map to a named section: top professional -> `Professional approach`, rawest material -> `Start from these source materials`, specific methods and tools -> `Methods and tools`, external proof -> `How to prove it is right`. | Met / Added / Not applicable (reason) |
| Every choice an experiment can settle is written as a minimal prototype to run first, not asked of me. | Met / Added / Not applicable (reason) |
| Every decision only I can make was asked, and no default was chosen for me. | Met / Added / Not applicable (reason) |
| The task was made deeper, not bigger: no extra features, no expanded scope. | Met / Added / Not applicable (reason) |
| The unattended-work safeguards are included, or marked not applicable with the reason. | Met / Added / Not applicable (reason) |
| The completion condition cannot be quietly loosened; a stall forces a written reason, not a declaration of success. | Met / Added / Not applicable (reason) |

## Delivery Sequence

Output the final response in this exact order:

1. **Setup commands** (if any): one code block per command, with no commentary before them.
2. **Task brief**: the complete 11-section brief inside one code block.
3. **Pre-delivery checklist**: the completed audit table.
4. **Plain-language handoff**: one short paragraph stating what the brief asks the coding tool to build, which of the user's answers were incorporated, which actions will pause for confirmation, and how acceptance will be judged. Stop cleanly after this paragraph with no second explanation.
