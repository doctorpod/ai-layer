---
name: workflow-spec
description: The shape a workflow takes, read when a workflow is written or revised. A workflow is a spec of what done looks like, not a recipe of steps.
---

# Workflow spec

A workflow says what a finished job looks like and what must not go wrong. It doesn't walk the agent through the work step by step: the agent can plan the steps, and a recipe breaks as soon as the situation differs from the one it was written for. First tried on `execute-plan` (PR #6): the spec matched the recipe on a normal case, and did better on an out-of-date one.

Keep a sequence only where the order is part of the method. Put it in the output contract, or in a must-not with its reason.

## Template

```markdown
---
name: <name>
description: <what it does, then "Use when ..." with the phrases that should trigger it. Routing reads this line.>
---

# Workflow: <Name>

<Optional: one line of context the agent needs before it starts, such as "run in a fresh session", with the reason.>

## Outcome

<One or two sentences: the state of the world when the job is done.>

## Inputs

- **<input>:** where it is, and how to find it when the user doesn't name it.

## Output contract

- **<output>:** what is written or said, where, and in what shape. Give a fixed shape for a report.

## Must-nots

- **<don't>.** Why. Each one gives its reason, so the agent can judge an edge case.

## Known gotchas

- **<situation>.** How to tell, and what to do.

## Done when

<A check the agent can run against the files and the conversation.>
```

## Writing one

- **Point, don't copy.** A rule more than one workflow follows lives in `shared/snippets/` and is linked (Say it once, in `RULES.md`).
- **Drop what the agent does anyway**: "read the file before editing it", "then move on to the next step".
- **Keep the examples that change behaviour**, such as a wrong and right pair. Cut the ones that only illustrate.
- **Test it.** Run the old and new versions on the same case in a throwaway copy, three runs each, and compare what they write and say. Keep the new one only if it loses nothing.
