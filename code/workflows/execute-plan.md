---
name: execute-plan
description: Implement one slice of a plan.
---

# Workflow: Execute Plan

Run in a **fresh context**, never in the session that created the plan.

## Outcome

One slice of a plan is implemented, every validation gate it names has passed, and the slice is marked `state: in progress`.

## Inputs

- **The slice:** in the work folder's `slices/`, found by number, name or path ("Execute plan CVT-358 02"). Resolve the work folder as **Work folders** in `_AI/local/AI.md` says. If the slice is ambiguous or not named, list the slices with their `state` and ask.
- **Its context:** `plan.md` and the slice, read in full before changing anything. Then `_AI/OVERVIEW.md` and every file the plan's context section names. Use the project's real files for its patterns, not training knowledge.
- **The gate commands:** `_AI/VALIDATION.md`.

## Output contract

- **Code:** the changes the slice's steps describe, made in the slice's step order. Each gate runs at the point the slice names, and a failure is fixed before the next step.
- **Slice:** frontmatter `state: in progress`, set before the first change. Nothing else in the slice changes; the rest of its checklist (review, PR, merged) is the owner's.
- **Report:** what changed, file by file; which gates ran and passed; anything that deviated from the slice, and why; follow-up work found that's outside this slice.

## Must-nots

- Never skip a validation gate, and never call a step done while its gate fails.
- Never implement a step from another slice.
- Never mention `_AI/` paths, plan or slice files, or workflow names in code, comments, docstrings or commit messages (see `_AI/local/AI.md`).

## Known gotchas

- **The slice is out of date with the code.** Earlier slices or other merges may have moved things. Follow the slice's intent, and list each departure under deviations in the report. If the intent itself no longer fits, stop and ask.
- **Work found beside the slice.** Report it as follow-up; don't fix it here (`CODEX.md`: stay inside the task, but don't walk past).

## Done when

Every step in the slice is implemented, every gate it names has passed on the final code, the slice says `state: in progress`, and the report is given.
