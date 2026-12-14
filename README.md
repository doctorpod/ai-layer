---
sources:
  - code/workflows
  - vault/workflows
  - shared/workflows
  - scripts
  - shared/config.example.yml
checked: 2026-12-14
---

A portable AI workflow layer that any project finds through one environment variable, `AI_LAYER`. It gives your AI assistant a structured set of workflows for two contexts: **coding repos** and **Obsidian vaults**.

Inspired by [Matt Pocock](https://www.mattpocock.com) - Thanks Matt!.

**Where a file goes.** Followed by the assistant while it works: `vault/`, `code/` or `shared/`. Read while designing the layer or learning it: `docs/`. Facts about one vault or repo stay in that target's own `_AI/`, and the owner's personal preferences live in a separate preferences repo, found through `AI_PREFERENCES`.

---

## Contexts

### Code workflows

Drop the `code/` layer into any coding repo and get:
- **Create plan** — synthesizes a plan and its slices (one per PR) from decisions captured by Grill me
- **Execute plan** — a disciplined implementation pass over one slice in a clean context
- **Review** — a post-implementation check against the slice before raising its PR
- **QA failure** — log a QA failure against a work folder, diagnose the root cause, and deliver the fix as a new slice
- **Code quality** — a structure and standards review of a diff, run after review when there is time, or on its own; report only

How a change flows from ticket to merged PRs: [`code/README.md`](code/README.md).

### Vault workflows

Drop the `vault/` layer into any Obsidian vault and get:

**Knowledge base**
- **Ingest** — add new sources to your knowledge base
- **Debrief** — process first-hand notes into wiki pages
- **Lint** — audit KB structure for orphans, broken links, and pending cautions
- **Normalise** — find near-duplicate, over-broad, or source-shaped wiki pages and propose merges or splits
- **Connect** — discover cross-KB insights and write bidirectional links
- **Create summaries** — update a note's Summary section from the notes that reference it

**Writing**
- **Sync-guide** — build/maintain a piece's guide from its brief and vault sources
- **Interview** — interview the writer one thread at a time and save verbatim answers into the guide
- **Beats** — lay out a beat sheet from guide notes to draft prose against
- **Gap-check** — check a draft against its guide (or any reference) and report what's missing
- **Sanity** — flag contradictions and non-sequiturs in your own writing, without editing it
- **Polish** — light copy-edit of your own prose: spelling, punctuation, structure only
- **Tighten** — polish for dictated text: also asks you about garbled words and splits run-on sentences
- **Scribe** — carry out an inline `% scribe` instruction and write the response back in place

**Tracking and planning**
- **Capture log note** — file content as a dated log note in the right gig log folder
- **Minute** — log a change and sweep it straight away
- **Sweep** — deal with every new log or journal note, or one you name: run its steps, record what's still owed, and commit; then show one parked greenhouse idea to drop, keep or mark important
- **Wayfinder** — map a too-big project into a destination and small decisions worked through across sessions
- **Enrich tasks** — tidy a note's dangling tasks with a thread link and plain-word fields, writing only what you confirm

**Reflection**
- **Reflect** — surface patterns, observations, and open loops across a scope of notes
- **Gratitude** — prompts grounded in recent journal notes, with approved entries appended to today's daily note
- **Post-mortem** — find the root cause of something that went wrong and propose a workflow tweak

**Specialist and housekeeping**
- **Trace** — turn an exported app log into per-journey sequence diagrams with what each class decides and why
- **Diploma ready** — check a permaculture design against the Diploma design rubric
- **Fetch** — async message passing via dated chat logs

### Shared workflows

Both contexts also include (from `shared/`):
- **Grill me** — relentless interrogation that captures decisions into a durable ADR-style record
- **Rubber duck** — talk a problem through with honest, brief pushback
- **Readback** — check your own explanation against the evidence until it's right
- **Greenhouse** — park early-stage ideas for later review (a sweep brings one back each day)
- **Validate AI setup** — check the AI layer is correctly installed

---

## Rules of construction

`docs/RULES.md` holds the rules every workflow, script and surface must keep, and the patterns to reuse: simple and elegant first, the owner decides, everything written has a reader, derive rather than store, layer rather than widen, and so on. It's checked when something is designed or revised, not walked at runtime. It stays near ten rules, and `post-mortem` sharpens it when something goes wrong.

[`docs/VOCABULARY.md`](docs/VOCABULARY.md) holds the five words that describe any vault (capture, pile, reminder, log, reference), and the three rules that go with them.

`docs/workflow-spec.md` is the shape a workflow takes: an outcome, inputs, an output contract, must-nots, known gotchas and a done check, rather than a recipe of steps. Rules that several workflows share live in `shared/snippets/`: for example, `wiki-page.md` is the KB wiki page contract that `ingest`, `debrief` and `normalise` all follow.

---

## Environment variables (once per machine)

Add two lines to `~/.zshenv`, so every shell and tool sees them, then open a new shell:

```bash
export AI_LAYER="$HOME/Dev/ai-layer"
export AI_PREFERENCES="$HOME/Dev/ai-preferences"
```

`AI_LAYER` is this repo. `AI_PREFERENCES` is the owner's preferences repo (reading rules, coding preferences, voice, commandments). `install-target.sh` stops and prints these two lines if either variable is missing. Workflows write layer paths as `$AI_LAYER/...`. The first line of each `AI.md` tells the session to resolve both variables once, because the Read and Edit tools do not expand them. Scripts never read the variables: they find layer files from their own location, and the target from the working directory.

---

## Install — coding repos

Run from the root of your coding repo:

```bash
bash $AI_LAYER/scripts/install-target.sh --code
```

Set up `_AI/delivery`, where the work folders live — a symlink into your vault, or a real folder for a repo with no vault home:
```bash
ln -s <vault>/<gig or project>/delivery _AI/delivery   # or: mkdir -p _AI/delivery/work
```
Gitignore `_AI/`, and add the vault folder to `additionalDirectories` in `.claude/settings.local.json`. Full setup: [`code/README.md`](code/README.md).

> **One layer for every repo:** every target reads the same working copy through `AI_LAYER`, so updates reach them all at once. That's ideal for personal use. For a shared team repo, point `AI_LAYER` at a copy or a git submodule instead.

The install writes the AI boot file, `CLAUDE.md`, if the repo has none. If it has one, add this line to it:
```markdown
Everything starts at $AI_LAYER/code/AI.md
```

Create `_AI/OVERVIEW.md` — project description, architecture, key files, and anti-patterns.

Create `_AI/VALIDATION.md` — the commands to run at each validation gate. Use this format:
```markdown
## Validation gates
1. `npm run lint` — after any JS/TS change
2. `npm test` — after each logical unit of change
3. `npm test` — full suite, must pass before done
```

Fill in this repo's line under `places:` in `shared/config.yml` (the install adds it with a TODO).

---

## Install — Obsidian vaults

Run from the root of your vault:

```bash
bash $AI_LAYER/scripts/install-target.sh --vault
```

The install writes the AI boot file, `CLAUDE.md`, if the vault has none. If it has one (or uses `AGENTS.md`), add this line to it:
```markdown
Everything starts at $AI_LAYER/vault/AI.md
```

Create `_AI/GOALS.md` — the vault's purpose and focus areas.

To block accidental commits of sensitive content, link the pre-commit hook:
```bash
ln -sf "$AI_LAYER/vault/scripts/pre-commit-sensitivity-check.sh" .git/hooks/pre-commit
```

Fill in this vault's line under `places:` in `shared/config.yml` (the install adds it with a TODO).

---

## Machine config (once per machine)

Some workflows need values specific to this machine, such as paths to notes outside the current vault. Copy the example and fill it in:

```bash
cp "$AI_LAYER/shared/config.example.yml" "$AI_LAYER/shared/config.yml"
```

`shared/config.yml` is git-ignored. Every install reads it at `$AI_LAYER/shared/config.yml`. Each top-level key is named after the workflow or script it configures (`compass:`, `sweep:`), with its settings nested underneath. A workflow that needs a value that isn't set stops and asks; it never guesses.

One key serves every session:
- `places:` lists every vault and repo on this machine with one line on what each holds, so a session knows where to look beyond its own target. `install-target.sh` adds a line for each new target, unless given `--no-places` (for throwaway installs such as a smoke test). Other keys name a place by its folder name alone, such as `repos:` in a `sweep:` entry, so each path is written once.

---

## Claude Code users — native skills (optional)

Instead of relying on request matching against each workflow's `description:`, install native slash commands that delegate to the workflows:

```bash
bash $AI_LAYER/scripts/install-skills.sh
```

This scans `code/workflows/`, `vault/workflows/`, and `shared/workflows/` and writes skill stubs into `~/.claude/skills/`. It also writes `~/.claude/CLAUDE.md` as a one-line stub that loads the owner's `READING.md` from the preferences repo, (from `AI_PREFERENCES`), so the reading rules apply in every session. It never overwrites a `CLAUDE.md` it didn't write. You get:

| Skill | Routes to |
|-------|-----------|
| `/grill-me` | `$AI_LAYER/shared/workflows/grill-me.md` |
| `/rubber-duck` | `$AI_LAYER/shared/workflows/rubber-duck.md` |
| `/readback` | `$AI_LAYER/shared/workflows/readback.md` |
| `/validate-ai-setup` | `$AI_LAYER/shared/workflows/validate-ai-setup.md` |
| `/create-plan` | `$AI_LAYER/code/workflows/create-plan.md` |
| `/execute-plan` | `$AI_LAYER/code/workflows/execute-plan.md` |
| `/review` | `$AI_LAYER/code/workflows/review.md` |
| `/ingest` | `$AI_LAYER/vault/workflows/ingest.md` |
| `/lint` | `$AI_LAYER/vault/workflows/lint.md` |
| `/normalise` | `$AI_LAYER/vault/workflows/normalise.md` |
| `/connect` | `$AI_LAYER/vault/workflows/connect.md` |
| `/debrief` | `$AI_LAYER/vault/workflows/debrief.md` |
| `/sync-guide` | `$AI_LAYER/vault/workflows/sync-guide.md` |
| `/gap-check` | `$AI_LAYER/vault/workflows/gap-check.md` |
| `/fetch` | `$AI_LAYER/vault/workflows/fetch.md` |

Skills are thin wrappers — all logic stays in the workflow files. Each stub holds the absolute path of its workflow file in this repo.
