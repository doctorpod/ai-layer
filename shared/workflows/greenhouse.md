---
name: greenhouse
description: Park early-stage ideas you like but don't want to act on now, for later review.
---

# Greenhouse Workflow

Triggered by: "greenhouse this", "park this in the greenhouse", "add to greenhouse", "review greenhouse"

A greenhouse item is an idea worth keeping but not acting on right now: a **seed**, the owner's own thread that hasn't started yet. Greenhouse says *"here's a concrete thing I'd like to do, deliberately not now."* Don't put situations-to-watch here.

## Scope

Greenhouse entries live in a `_greenhouse/` folder at the project root.

- Code project → `_greenhouse/` at the repo root.
- Vault → `_greenhouse/` at the vault root.

## Note format

Freeform markdown — this folder is for early-stage thinking, not durable decisions, so don't over-formalize it. Existing entries vary, but conventionally:

- Filename: kebab-case slug, descriptive, no date prefix (e.g. `default-stroke-width.md`)
- A title heading, optionally prefixed (`# Backlog: <title>`, `# Parked: <title>`, or just `# <title>`)
- A body explaining what the idea is, written so it can be picked up cold with no memory of the conversation it came from. Common headers seen in practice: "What / What it should do", "Why parked / Deferred because" — none of this is enforced, use what fits.
- If the idea has a clear origin (a review, a commandment, a post-mortem, a plan that ran out of scope for it), reference it inline so the source isn't lost.

## Mode: Capture

Use when an idea comes up that's worth keeping but not worth acting on right now.

1. **Scan first** — check `_greenhouse/` for a close match. If one exists, offer to fold this into it instead of creating a duplicate.
2. **Write the idea in your own words** — enough context that future-you, cold, can understand what it is and why it was parked.
3. **Compass check (in a vault only)** — run the quick check in `$AI_LAYER/vault/workflows/compass.md` against the idea, show the one line, and add it to the entry as `**Compass:** …`.
4. **Confirm** — tell the user the filename and one-line summary.

## Mode: Review

Use when the user asks to review the greenhouse, or as a closing step of a broader review.

`heartbeat` also shows one entry a day, from the vault's greenhouse and those of its code bases, and records the owner's drop, keep or important in the entry's frontmatter (`surfaced:`, `due:`, `rating:`; its Step 5). Review is the whole-folder pass.

1. Read all entries in `_greenhouse/`.
2. Summarize in chat: title + one-line gist per entry. Flag any that look resolved by since-completed work, or stale enough to be worth pruning.
3. Invite the user to resolve, prune, or promote any item: charting it as a wayfinder map (vault) or a plan (code) starts the thread.

## Mode: Resolve

Use when a greenhouse idea has actually been acted on. Charting a seed (`wayfinder`) starts its thread, and resolves the entry: the map is where it lives from then on.

1. Prepend a blockquote at the top of the file noting what resolved it:
   ```
   > **Resolved** by <plan or slice name, commit, or decision>.
   ```
2. Leave the file in place — resolved entries stay as a record. Don't delete or archive them.
