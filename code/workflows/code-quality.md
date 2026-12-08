---
name: code-quality
description: Review a diff for code quality and structure only, not for whether it does what the slice asked (that's `review`). Checks the repo's documented standards, a baseline of code smells, file growth and scattered special cases, and looks for restructures that delete complexity. Report only. Use after `review` when there's time, or on its own: "code quality", "quality pass", "is this well structured", "deep code review", "thermonuclear review".
---

# Workflow: Code Quality

The Standards half of a two-axis review; `review` is the Spec half. They stay separate so a hurried `review` stays short, and so neither axis hides the other. The two-axis idea comes from Matt Pocock's `code-review` skill (github.com/mattpocock/skills, MIT).

## Outcome

The owner knows the few structural problems in the diff that are worth fixing, ranked, each with a concrete remedy, and whether anything should block the PR.

## Inputs

- **The diff:** `git diff --merge-base <fixed point>` plus untracked files (`git ls-files --others --exclude-standard`). The fixed point is what the user names, `main` by default. A bad ref or an empty diff ends the run there.
- **The repo's standards:** every file that says how code should be written here: `_AI/OVERVIEW.md` and its anti-patterns, `CODING_STANDARDS.md`, `CONTRIBUTING.md`, linter config, ADRs. A documented standard always beats the baseline below.
- **The surrounding code:** the files the diff touches, in full, and their neighbours where needed to see whether a canonical helper or a better home already exists.

## What to look for

- **A restructure that deletes complexity.** Could the change be reframed so whole branches, flags, helpers or layers disappear? Apply the deletion test to anything suspect: if deleting it makes complexity vanish, it was a pass-through; if complexity reappears across callers, it earns its keep. A refactor that moves complexity around without reducing what a reader must hold is not a fix.
- **Scattered special cases.** New conditionals, booleans or modes bolted onto an unrelated or already busy flow. Treat it as a design problem, not a nit: the logic wants its own home.
- **A file crossing 1,000 lines because of this diff.** Ask whether to decompose first. Waive only for a clear structural reason.
- **Wrong layer or duplicated helper.** Feature logic in a shared path, details leaking through an interface, or a bespoke helper where the codebase already has one.
- **Contracts that hide the real invariant.** Casts, `any`, needless optionality, silent fallbacks. Make illegal states unrepresentable.
- **Needless sequencing or half-applied updates**, where the cleaner structure is obvious.
- **The smell baseline** (Fowler, *Refactoring* ch. 3), each a judgement call, suppressed where a repo standard endorses it or tooling enforces it: Mysterious Name, Duplicated Code, Feature Envy, Data Clumps, Primitive Obsession, Repeated Switches, Shotgun Surgery, Divergent Change, Speculative Generality, Message Chains, Middle Man, Refused Bequest.
- **A break of `$AI_LAYER/docs/RULES.md`**, for changes to this layer or anything built on its patterns.

## Output contract

A report in this shape, most important first:

```
Code quality: <diff description> (since <fixed point>)

Blockers: <n> (or "none")
1. <file:line> — <problem>. <remedy>. [blocker | worth fixing | judgement call]
...
Verdict: <clear to PR | fix blockers first>
```

- **Few, high-conviction findings.** Lead with structural regressions and missed simplifications; drop cosmetic notes when bigger issues exist. Name smells as "possible Feature Envy", not as violations.
- **Say it straight.** If the change makes the code messier, or misses an obvious simplification, say so plainly; don't soften a structural problem into a suggestion.
- **Blockers** are: a file pushed past 1,000 lines, ad-hoc branching that tangles an existing flow, feature checks scattered across shared code, an unnecessary wrapper or cast-heavy contract, a duplicated canonical helper or logic in the wrong layer, and a clear simplification left on the table. Each can be waived with a stated reason.

## Must-nots

- **Don't edit anything.** This is diagnostic (`RULES.md` rule 3): the owner decides which findings to act on, and a review that edits can't be trusted to report what it found.
- **Don't judge whether the diff does what the slice asked.** That's `review`'s axis, and mixing them lets one hide the other.
- **Don't flood the report.** A long list of nits buries the one finding that matters.

## Done when

The report is given, every finding names a file and a remedy, and the verdict says whether anything blocks the PR.
