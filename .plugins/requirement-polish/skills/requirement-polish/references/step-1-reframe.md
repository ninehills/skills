# Step 1: Reframe with Expert Vocabulary (Conditional)

> Adapted from `pstack/skills/reframe` by poteto (Lauren Tan), MIT License.

Run this step **only** when the user cannot clearly articulate what they are building, or when their description could refer to more than one distinct problem. Skip straight to `references/step-2-sharpen.md` if the goal, scope, and acceptance criteria are already clear.

## Grounding and Disambiguation

- Start directly from the user's own files, code, and description, never from a secondhand summary.
- If critical context is missing, ask at most 3 concise multiple-choice questions in one round without repeating facts the user already gave.
- **Disambiguate multiple candidate problems**: If the description could name more than one problem, first list the 2 or 3 problems it could be. For each candidate, provide:
  - The single technical term that names it.
  - The observable sign in the user's system or requirements that tells it apart from the others.
  Then pick the most likely problem, state why you picked it, and teach the vocabulary for that one.

## Four-Part Reframing Sequence

1. **8 to 12 Domain Terms (Ranked by Impact)**
   Rank terms by how much each would change what actually gets built. For every term, give:
   - The word and its meaning in one plain sentence.
   - The exact part of the user's description it names.
   - One real project, paper, or system that uses the term that way, with a link.
   - What knowing this term lets the user ask a coding agent to build or verify.

2. **2 or 3 Neighboring Fields**
   Pick neighboring domains that solved the same structural shape of problem under other names. For each field, state:
   - What carries over to the user's problem.
   - Where the analogy breaks down.
   - Which terms map back to what the user is building.

3. **Unstated Concerns**
   Name important constraints, failure modes, or edge cases the user did not mention but should care about.

4. **Rewritten Description**
   Rewrite the user's problem description cleanly using the sharper terms.

## Verification and Exit Gate

- Open every cited link and confirm the source genuinely uses the term that way. Cut any citation you cannot verify. Add zero padding.
- After presenting the rewritten description, ask the user to confirm before moving to Step 2:
  - `A`: This rewrite captures what I want, continue (Recommended: A)
  - `B`: Not quite, adjust as follows
