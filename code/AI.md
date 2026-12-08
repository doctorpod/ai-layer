**Once per session, first:** run `echo $AI_LAYER $AI_PREFERENCES`. Read every `$AI_LAYER/` and `$AI_PREFERENCES/` path in the layer against the result, because the Read and Edit tools do not expand variables. In a shared file, `$AI_LAYER/<half>/` means the half your boot line named: `code` or `vault`.

Next, read `_AI/OVERVIEW.md`. This will give you an overview of the project. If it's missing, alert the user.

Also read `$AI_PREFERENCES/CODEX.md` (the owner's coding preferences) and `$AI_PREFERENCES/READING.md` (how to write for the owner; skip it if already loaded). If `AI_PREFERENCES` is not set, proceed without them.

To look beyond this repo, see `places:` in `$AI_LAYER/shared/config.yml`: every vault and repo on this machine, with what each holds. Browse them read-only unless asked.

## Never leak `_AI/` into shipped code

`_AI/` is a planning workspace invisible to the shipped codebase — it does not ship, and nothing in it should ever be referenced from something that does. When writing or editing code, comments, docstrings, commit messages, or strings, never reference `_AI/` paths, plan or slice files, workflow names (e.g. `execute-plan`, `grill-me`), or these instructions. If a rationale from a plan, a slice or `_AI/OVERVIEW.md` is worth preserving in code, restate it in the comment on its own terms — don't cite the source file.

## Workflow principles

When writing or revising a workflow, script or surface, check it against `$AI_LAYER/docs/RULES.md` and reuse one of its patterns where one fits.

## Work folders

Everything about delivering one ticket or change lives in a **work folder**, `_AI/delivery/work/<key>/`:

```
_AI/delivery/
  work/
    <key>/
      init.md          ← the owner's framing; with no ticket, the request itself
      DECISIONS.md     ← captured by grill-me
      QUESTIONS.md     ← parking lot
      GLOSSARY.md      ← optional
      QA-FAILURES.md   ← when needed
      plan.md          ← what holds for the whole ticket, plus the slice list
      slices/
        01 <name>.md   ← one per PR: checklist, then its own blueprint
  tickets/             ← optional: ticket snapshots
  templates/           ← optional: slice.md overriding the default
```

- **`_AI/delivery`** is a symlink into the vault (`<vault>/<gig or project>/delivery`) or, for a repo with no vault home, a real gitignored folder. Both are equally valid.
- **Key resolution.** The key is the work folder's name: a ticket ID or a plain slug. Find it in this order:
  1. A key given as an argument.
  2. Otherwise, split the current branch name on `/` and match the segments case-insensitively against the folder names in `_AI/delivery/work/`. Use it if exactly one folder matches.
  3. Otherwise, list the folders and ask.
- **Wikilink rule.** A `[[X]]` in a work folder that names a ticket resolves to `_AI/delivery/tickets/X.md`. Don't resolve any other wikilink on your own.
- **Slice template.** Use `_AI/delivery/templates/slice.md` if it exists, else `$AI_LAYER/code/templates/slice.md`.
- **Slice state** runs `planned → in progress → PR open → merged`. Workflows only ever set `planned` (when creating a slice) and `in progress` (when implementing one: `execute-plan`, or `qa-failure` for a fix slice); the rest is the owner's, through the slice's checklist.
- **If `_AI/delivery/work/` doesn't exist**, stop and point the user to the setup in `$AI_LAYER/code/README.md` (and `validate-ai-setup`). There is no fallback location.

## Workflows

Workflows live in `$AI_LAYER/code/workflows/` and `$AI_LAYER/shared/workflows/`. Each file's `description:` frontmatter says what it's for and when to use it. When a request matches one, read and follow that file. If your harness hasn't listed them, find the match with `grep -H "^description:" $AI_LAYER/code/workflows/*.md $AI_LAYER/shared/workflows/*.md`.

A workflow that says it needs a **fresh context** (execute-plan, review, qa-failure): if this session already holds plan creation or implementation work, stop and tell the user to start a new session first.
