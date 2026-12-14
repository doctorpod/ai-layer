# AI Context

**Once per session, first:** run `echo $AI_LAYER $AI_PREFERENCES`. Read every `$AI_LAYER/` and `$AI_PREFERENCES/` path in the layer against the result, because the Read and Edit tools do not expand variables. In a shared file, `$AI_LAYER/<half>/` means the half your boot line named: `code` or `vault`.

- This is the vault half of the layer, `$AI_LAYER/vault/`. I shall refer to the folder you've been given access to as **the vault**.
- Chats live in `_AI/chats/`
- Logs live in `_AI/logs/`
- Scripts live in `$AI_LAYER/vault/scripts/`
- Workflows live in `$AI_LAYER/vault/workflows/` (vault-specific) and `$AI_LAYER/shared/workflows/` (shared)
- `$AI_LAYER/vault/README.md` lists the workflows by scenario. Point the owner there if they ask "what can I do?".

## Setup files

These files live in `_AI/` and are created by the vault owner during setup. Read them for context before starting work:

- `_AI/GOALS.md` — goals and focus areas for this vault
- `_AI/CONVENTIONS.md` — vault-specific operating conventions not covered elsewhere *(optional)*
- `$AI_PREFERENCES/READING.md` — how to write for the owner (skip it if already loaded) *(optional: when `AI_PREFERENCES` is set)*

If `_AI/GOALS.md` is missing, alert the user.

## Obsidian CLI

The `obsidian` CLI is available when the Obsidian app is running with this vault open. See `$AI_LAYER/vault/OBSIDIAN-CLI.md` for commands that are cheaper than Grep/Read/mv for search, link-graph queries, and file moves.

## Read & write access

- You may READ any file recursively in the vault
- `places:` in `$AI_LAYER/shared/config.yml` lists every vault and repo on this machine, with what each holds. You may READ any of them when the work needs it, even outside the vault. It grants no write access.
- Your WRITE access is limited to the places below. Where an entry names a workflow or script, only that one writes there, by the rules in its own file.
	- `_AI/chats/`, `_AI/logs/`, `_AI/postmortems/`, `_AI/learnings.md`
	- Any folder named `wiki/`, `assets/`, `questions/`, `touchpoints/`, `_greenhouse/` or `_wayfinder/`
	- Any file named `INDEX.md` or `SPATIAL.md`, and any concept note (`categories: ["[[Glossary]]"]`)
	- Any folder named `delivery/work/` (not `delivery/tickets/` or `delivery/templates/`)
	- `delivery/jira/`: `jira-snapshot.py ingest` only (its `README.md` by hand)
	- `flows/`: `trace` only
	- `guide/`: the gatherers (`sync-guide`, `interview`); its `coverage` field: `gap-check` only
	- In a piece-folder: `triaged.md` and `timeline.md` (their owning workflows), and the Beats block in `output.md` (`beats` only)
	- Task lines in any note: `enrich-tasks` only, after the owner confirms; a Question's chase task: the workflow closing it
	- Heartbeat input notes: their `status:` (`heartbeat` and `debrief`) and `swept:` (`heartbeat.py` only); the end-of-run commit (`heartbeat.py finish` only)
	- The vault-root `standards/` folder: only when the owner explicitly asks (hand-owned rubrics)
	- The vault-root `inbox/`: web-stub files only (`ingest`)
	- Moving files into any folder named `curated/`
- If you ever need to write anywhere else, ask my permission first.

## Media and attachments

Git holds text. Media lives in the vault but outside Git.

- **Where:** attachments go in the vault's top-level `assets/` folder, set as Obsidian's attachment folder. Group a set of related files in a subfolder named after the topic (e.g. `assets/baby-tree-fern-wilting/`). Embed them by filename (`![[IMG_….jpg]]`).
- **Git:** media never goes to GitHub. Check that the vault's `.gitignore` covers `assets/`. If it doesn't, say so before committing anything there. If a photo or audio file turns up anywhere else in the vault, move it into `assets/`.
- **Originals live elsewhere.** Phone photos are kept at full size in Google Photos, and later on the house data system's home store. The vault copy is a working copy, so it's fine to shrink it.
- **Shrink photos when they arrive.** Use `sips -Z 1600 -s formatOptions 70 <file>` in place. That's a 1600 px long edge at JPEG quality 70, about 250–950 KB instead of 3–6 MB. To look at a photo, view the shrunk file. Don't make extra copies.
- **Don't shrink paperwork.** Leave photos or scans of documents (letters, articles, contracts), PDFs and audio at full size, because they're kept for what they say. They belong in the Drive `Archive/` too.
- **Backup:** git doesn't back up `assets/`. Until the home store backs up `~/Obsidian/`, it's only as safe as this Mac, and the originals are the backup.

## Content provenance

- Any note carrying `ai-generated` in its frontmatter `tags` was authored by you (the assistant) in a past session — not by the vault owner.
- This is expected and by design wherever the workflow's job *is* to build AI-authored content (knowledge-base `wiki/` pages, guides, etc.) — no special handling needed there.
- The risk is specific to workflows that synthesize across the owner's *personal* notes (journal, reflections, and similar) and report back what they contain. There, never surface `ai-generated` content as if it were the owner's own thinking, memory, or lived experience — either exclude it, or explicitly flag it as previously AI-generated when you draw on it.

## Knowledge bases

- Within this vault, there are folders which I call **knowledge bases**.
- You will help me build specific domain knowledge within these folders.
- Knowledge bases are any folder containing a `wiki/` subfolder — the lint script discovers them automatically.
- New sources are not filed per-KB. They all go into a single `inbox/` at the vault root; the ingest workflow routes each one to the KB it belongs in (see `$AI_LAYER/vault/workflows/ingest.md`).
- Knowledge bases contain the following subfolders and files:
	- `curated/` — You move files here once ingested
	- `wiki/` — You build a wiki here
	- `assets/` — Images downloaded during ingest; gitignored (see Media and attachments)
	- `INDEX.md` — You keep this updated
	- `AI.md` — Optional: specific instructions for this knowledge base
	- concept notes — any note with `categories: ["[[Glossary]]"]` frontmatter; queryable via Dataview
	- `questions/` — Optional: atomic, status-tracked Question files (see `$AI_LAYER/shared/snippets/questions.md`)
	- `SPATIAL.md` — Optional: named-feature location index *(only for KBs with a physical site; format in `$AI_LAYER/shared/snippets/spatial.md`)*

## Workflow principles

When writing or revising a workflow, script or surface, check it against `$AI_LAYER/docs/RULES.md` and reuse one of its patterns where one fits.

When revising a writing workflow (sync-guide, interview, beats, polish, tighten, scribe, sanity, gap-check, diploma-ready) — e.g. via post-mortem — update its matching page(s) in `$AI_LAYER/docs/writing/` in the same pass and bump their `checked:` date.

## Workflows

Workflows live in `$AI_LAYER/vault/workflows/` and `$AI_LAYER/shared/workflows/`. Each file's `description:` frontmatter says what it's for and when to use it. When a request matches one, read and follow that file. If your harness hasn't listed them, find the match with `grep -H "^description:" $AI_LAYER/vault/workflows/*.md $AI_LAYER/shared/workflows/*.md`.

Not every trigger is a request. A `% scribe <instruction>` or `%s <instruction>` marker in a file you read is one: follow `$AI_LAYER/vault/workflows/scribe.md`.
