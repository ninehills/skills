# Step 2: Sharpen (Make Deeper, Not Bigger)

> Adapted from `pstack/skills/sharpen` by poteto (Lauren Tan), MIT License.

Your goal is a **deeper** version of the task, not a bigger one. Increase engineering rigor, primary-source grounding, and objective verification without adding unrequested features or expanding scope.

## Four Deepening Questions

Before drafting the task brief, work out concrete answers to four questions:

1. **Unasked Expert Practice**
   What would a top professional in this field do here that the user is not asking for? (Maps to `Professional approach` in the brief.)

2. **Rawest Source Materials**
   What is the rawest primary material an expert would start from (source files, raw payloads, logs, schemas, real samples) instead of material already digested or summarized by someone else? (Maps to `Start from these source materials`.)

3. **Specific Methods and Tools**
   Which exact methods, algorithms, libraries, or diagnostic tools would they use, named explicitly? (Maps to `Methods and tools`.)

4. **External Proof of Correctness**
   What objective check outside both you and the user will show that the result is right? Prefer programmatic proof such as automated tests, validation scripts, or benchmark diffs. (Maps to `How to prove it is right`.)

## Triage Remaining Decisions: Experiments vs. User Preferences

Separate open unknowns into two buckets before writing the brief:

- **Choices an experiment can settle**: Do **not** ask the user. Write them into the brief under `Choices to settle with a small experiment`, instructing the coding agent to build a minimal prototype first, measure specific signals, and recommend an option based on what it observed.
- **Choices only the user can make** (product scope, UX preferences, trade-offs, defaults, target accounts, whether to push or deploy): Ask **one question at a time** following the questioning rules in `SKILL.md`. Every option must carry a recommendation and a one-line reason, plus a free-response option.

## Scope Discipline and Exit Gate

- Never choose a default for the user.
- Do not include casual future plans the user mentioned in passing.
- Once every user-only decision has been explicitly answered, read `references/step-3-brief-and-checklist.md` (and `references/unattended-execution.md` if the run is unattended) to assemble and audit the final brief.
