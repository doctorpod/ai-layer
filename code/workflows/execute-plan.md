---
name: execute-plan
description: Implement one planned slice from a work folder's plan, in a fresh session. Marks the slice in progress, makes its changes in step order, and passes every validation gate it names. Use when the user says "execute plan <key> <slice>", "implement slice", or points at a file in `_AI/delivery/work/<key>/slices/`, even without naming this workflow.
---

# Workflow: Execute Plan

Run in a **fresh context**, never in the session that created the plan. A planning session carries its own guesses and dead ends; implementing from the written plan alone is what tests whether the plan and slice say enough.

## Outcome

One slice of a plan is implemented, every validation gate it names has passed, and the slice is marked `state: in progress`.

## Inputs

- **The slice:** in the work folder's `slices/`, found by number, name or path ("Execute plan CVT-358 02"). Resolve the work folder as **Work folders** in `$AI_LAYER/code/AI.md` says. If the slice is ambiguous or not named, list the slices with their `state` and ask.
- **Its context:** read `plan.md` and the slice in full before changing anything, then `_AI/OVERVIEW.md` and every file the plan's context section names. Use the project's real files for its patterns, not training knowledge: the plan was written against this codebase, and its conventions win.
- **The gate commands:** `_AI/VALIDATION.md`.

## Output contract

- **Code:** the changes the slice's steps describe, made in the slice's step order. Each gate runs at the point the slice names, and a failure is fixed before the next step. The order matters because each step is planned to leave the code in a state its gate can check.
- **Slice:** set its frontmatter to `state: in progress` before the first change, so anyone looking at the work folder can see it's under way. Change nothing else in the slice: the rest of its checklist (review, PR, merged) is the owner's.
- **Report**, in this shape:

```
Implemented: <slice title>
- <file>: <what changed>
Gates: <gate>: passed; ...
Deviations: <what differs from the slice, and why> (or "none")
Follow-up: <work found outside this slice> (or "none")
```

## Must-nots

- **Don't skip a gate or call a step done while it fails.** The gates are the slice's own definition of working; a step past a red gate builds on a broken state, and the review that follows assumes they passed.
- **Don't implement a step from another slice.** One slice becomes one PR, which keeps each review small enough to check properly.

## Known gotchas

- **The slice is out of date with the code.** Earlier slices or other merges may have moved things. Follow the slice's intent, and list each departure under Deviations. If the intent itself no longer fits, stop and ask: that's a planning problem, not an implementation one.
- **Work found beside the slice.** List it under Follow-up rather than fixing it here (CODEX: stay inside the task, but don't walk past).

## Done when

Every step in the slice is implemented, every gate it names has passed on the final code, the slice says `state: in progress`, and the report is given.
