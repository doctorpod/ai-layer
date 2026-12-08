---
sources:
  - code/workflows
  - vault/workflows
  - shared/workflows
  - scripts
  - shared/config.example.yml
checked: 2026-12-08
---

A portable AI workflow layer that installs into any project via symlink. It gives your AI assistant a structured set of workflows for two contexts: **coding repos** and **Obsidian vaults**.

Inspired by [Matt Pocock](https://www.mattpocock.com) - Thanks Matt!.

**Where a file goes.** Followed by the assistant while it works: `vault/`, `code/` or `shared/`. Read while designing the layer or learning it: `docs/`. Facts about one vault or repo stay in that target's own `_AI/`, and the owner's personal preferences live in a separate preferences repo, linked in as `_AI/preferences`.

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
- **Scribe** — carry out an inline `% scribe` instruction and write the response back in place

**Tracking and planning**
- **Capture log note** — file content as a dated log note in the right gig log folder
- **Minute** — log a change and run heartbeat on it straight away
- **Heartbeat** — sweep every new log or journal note: run its steps, record what's still owed, and commit; then show one parked greenhouse idea to drop, keep or mark important
- **Wayfinder** — map a too-big project into a destination and small decisions worked through across sessions
- **Sweep tasks** — tidy a note's dangling tasks with a thread link and plain-word fields, writing only what you confirm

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
- **Greenhouse** — park early-stage ideas for later review (heartbeat brings one back each day)
- **Validate AI setup** — check the AI layer is correctly installed

---

## Rules of construction

`docs/RULES.md` holds the rules every workflow, script and surface must keep, and the patterns to reuse: simple and elegant first, the owner decides, everything written has a reader, derive rather than store, layer rather than widen, and so on. It's checked when something is designed or revised, not walked at runtime. It stays near ten rules, and `post-mortem` sharpens it when something goes wrong.

`docs/workflow-spec.md` is the shape a workflow takes: an outcome, inputs, an output contract, must-nots, known gotchas and a done check, rather than a recipe of steps. Rules that several workflows share live in `shared/snippets/`: for example, `wiki-page.md` is the KB wiki page contract that `ingest`, `debrief` and `normalise` all follow.

---

## Install — coding repos

Run from the root of your coding repo:

```bash
bash ~/Dev/ai-layer/scripts/install-target.sh --code
```

Set up `_AI/delivery`, where the work folders live — a symlink into your vault, or a real folder for a repo with no vault home:
```bash
ln -s <vault>/<gig or project>/delivery _AI/delivery   # or: mkdir -p _AI/delivery/work
```
Gitignore `_AI/`, and add the vault folder to `additionalDirectories` in `.claude/settings.local.json`. Full setup: [`code/README.md`](code/README.md).

> **Symlink vs copy:** The symlinks mean all your repos share one layer — updates propagate instantly. That's ideal for personal use. For shared team repos, copy the folders instead or use a git submodule.

Make the AI boot file (e.g. `CLAUDE.md`) in your repo root:
```markdown
See `_AI/local/AI.md` for project context and available workflows.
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
bash ~/Dev/ai-layer/scripts/install-target.sh --vault
```

Make the AI boot file (`CLAUDE.md` or `AGENTS.md`) in the vault root:
```markdown
See `_AI/local/AI.md` for vault context and available workflows.
```

Create `_AI/GOALS.md` — the vault's purpose and focus areas.

To block accidental commits of sensitive content, install the pre-commit hook:
```bash
cp _AI/local/scripts/pre-commit-sensitivity-check.sh .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
```

Fill in this vault's line under `places:` in `shared/config.yml` (the install adds it with a TODO).

---

## Machine config (once per machine)

Some workflows need values specific to this machine, such as paths to notes outside the current vault. Copy the example and fill it in:

```bash
cp ~/Dev/ai-layer/shared/config.example.yml ~/Dev/ai-layer/shared/config.yml
```

`shared/config.yml` is git-ignored. Every install sees it at `_AI/shared/config.yml`. Each top-level key is named after the workflow or script it configures (`compass:`, `heartbeat:`), with its settings nested underneath. A workflow that needs a value that isn't set stops and asks; it never guesses.

Two keys serve every session:
- `preferences:` is the path to the owner's preferences repo (reading rules, coding preferences, voice, commandments). `install-target.sh` links it into each target as `_AI/preferences`.
- `places:` lists every vault and repo on this machine with one line on what each holds, so a session knows where to look beyond its own target. `greenhouse-today.py` also reads it to find each home's `_greenhouse/`, and keeps its own record in `shared/greenhouse.log` (git-ignored) beside the config. `install-target.sh` adds a line for each new target, unless given `--no-places` (for throwaway installs such as a smoke test).

---

## Claude Code users — native skills (optional)

Instead of relying on request matching against each workflow's `description:`, install native slash commands that delegate to the workflows:

```bash
bash ~/Dev/ai-layer/scripts/install-skills.sh
```

This scans `code/workflows/`, `vault/workflows/`, and `shared/workflows/` and writes skill stubs into `~/.claude/skills/`. It also writes `~/.claude/CLAUDE.md` as a one-line stub that loads the owner's `READING.md` from the preferences repo, so the reading rules apply in every session. It never overwrites a `CLAUDE.md` it didn't write. You get:

| Skill | Routes to |
|-------|-----------|
| `/grill-me` | `_AI/shared/workflows/grill-me.md` |
| `/rubber-duck` | `_AI/shared/workflows/rubber-duck.md` |
| `/readback` | `_AI/shared/workflows/readback.md` |
| `/validate-ai-setup` | `_AI/shared/workflows/validate-ai-setup.md` |
| `/create-plan` | `_AI/local/workflows/create-plan.md` |
| `/execute-plan` | `_AI/local/workflows/execute-plan.md` |
| `/review` | `_AI/local/workflows/review.md` |
| `/ingest` | `_AI/local/workflows/ingest.md` |
| `/lint` | `_AI/local/workflows/lint.md` |
| `/normalise` | `_AI/local/workflows/normalise.md` |
| `/connect` | `_AI/local/workflows/connect.md` |
| `/debrief` | `_AI/local/workflows/debrief.md` |
| `/sync-guide` | `_AI/local/workflows/sync-guide.md` |
| `/gap-check` | `_AI/local/workflows/gap-check.md` |
| `/fetch` | `_AI/local/workflows/fetch.md` |

Skills are thin wrappers — all logic stays in the workflow files. Context-specific skills resolve via `_AI/local` (which symlinks to either `code/` or `vault/` depending on the target). Shared skills resolve via `_AI/shared`.
