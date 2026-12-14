---
name: RULES
description: The rules of construction for this layer, read when a workflow, script or surface is designed or revised. Not walked at runtime.
---

# Rules of construction

Read this when you design or revise a workflow, script or surface. A design may do many things these don't mention, but it may not break one of them to do them.

- **Short and general.** A rule here applies across the layer. A detailed checklist belongs in the workflow or rubric that uses it.
- **It stays near ten.** A rule that comes in pushes a weak one out.
- **Bending is a signal.** If a design seems to need to bend a rule, stop and discuss the rule with the owner. Don't quietly weaken it.
- **It improves as the layer is used.** A shape that works in a second place becomes a pattern here. When `post-mortem` finds a root cause, it sharpens a rule here or adds one.

This is the layer-facing side of the owner's own commandments for using AI, kept in the owner's preferences repo as `COMMANDMENTS.md` (`$AI_PREFERENCES/COMMANDMENTS.md` where installed).

---

## Rules

1. **Simple and elegant.** New functionality follows an established pattern below. If none fits, it must at least work cleanly beside one. Choose the smallest change, and reuse what exists before adding anything. If a design needs a paragraph of exceptions to explain, it isn't finished.

2. **The owner decides, AI drafts.** A workflow proposes; it never commits the owner to a change they haven't seen. Where judgement or preference is involved, show the options and let the owner pick. Files the owner keeps by hand (the `AI.md` write list marks them) change only when the owner asks, never as a side effect.

3. **Diagnostic means diagnostic.** A workflow whose job is to assess never edits what it assesses, or anything else. It names gaps; it doesn't fill them.

4. **Say where every claim came from.** A claim traces to its source, or is marked as the AI's own synthesis: a lead, not a finding. AI-written content is never passed off as the owner's own thinking or experience.

5. **Don't walk past a problem.** A problem found along the way gets dealt with in the same pass: fixed, once the owner has seen the fix, or reported if the workflow can't fix it. "Out of scope" is not a reason to say nothing.

6. **Shape output for the reader.** Reports are brief and lead with what the owner needs to do next, not what the workflow did. Making long output readable is the workflow's job, not the reader's.

7. **Everything written has a reader and an exit.** Whatever a workflow writes (a file, field, tag, status or whole surface) names who reads it and what they do with it: a workflow, a script, or the owner at a named moment. Anything still owed is on a **pile**, so it also names its **reminder** (see `docs/VOCABULARY.md`). If the answer is "someone will notice", don't write it.

8. **One in, one out, for new places to look.** A new place the owner has to look (a folder type, category or tracking note) comes in only by replacing or absorbing one, or by naming its reader.

9. **Docs move with the change.** A change that adds or alters functionality updates the README, and any user doc it affects, in the same change. `scripts/check-docs.py` flags a doc whose `sources:` changed after its `checked:` date.

---

## Patterns

Shapes that have worked in more than one place. Check these first when designing something new (rule 1).

- **Say it once.** Each rule, standard or fact lives in one file, and everything that needs it reads that file rather than a copy. A copy is a second place to update, and it will drift.

- **Derive, don't store.** Work out current state from the files each time. Store only what the files can't show, such as an input that was looked at and dropped, and only ever add to that record. If a derived value must be stored to save cost, store what it came from beside it, so you can tell when it's stale.

- **Layer, don't widen.** Add new behaviour as a new piece beside or on top of what exists, connected through files of a known shape, rather than as new branches inside a workflow that works. Workflows don't call each other; any workflow that writes a shape can feed any that reads it. Chain them into a fixed pipeline only when the order is part of the method. A layer can be peeled off again, which keeps rule 8's "one out" cheap.

- **One file per thing.** Anything that changes state over time gets its own note, tagged with `categories:` and carrying its own `status:`, not a row in a shared list. A list of them is a view built when it's read (a Base for the owner, a script for the agent), never a stored file.

- **Spec, not recipe.** A workflow states the outcome, inputs, output contract, must-nots, known gotchas and a done check, not a walk through the steps. The agent plans the steps, and a recipe breaks when the case differs from the one it was written for. Keep an order only where it is part of the method, with its reason. Shape and test: `docs/workflow-spec.md`.

---

## Where things live

- **By scope:** facts about one vault or repo go in its own `_AI/`. The owner's preferences go in the preferences repo (`$AI_PREFERENCES/`). Everything else goes in this layer. Nothing lives only in a tool-specific location such as `~/.claude/`: that gets an installed stub.
- **Inside the layer, by when it's read:** followed while working goes in `vault/`, `code/` or `shared/`. Read while designing or learning goes in `docs/`.
