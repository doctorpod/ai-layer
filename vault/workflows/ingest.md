---
name: ingest
description: Ingest new sources from the vault-root inbox/ into a knowledge base. Checks each source, routes it to a KB, talks it through with the user, then writes it into the wiki. Use when the user says "ingest", "process the inbox", or points at a file in inbox/ to add to a KB.
---

# Workflow: Ingest

## Outcome

Each source in the vault-root `inbox/` that the user means is checked, talked through, written into the wiki of the KB it belongs to, and moved to that KB's `curated/`.

## Inputs

- **The sources:** files in the single vault-root `inbox/`, which has no KB of its own. A file tagged `web-stub` is a pointer: fetch its `url` and treat the page as the source.
- **The KBs:** each KB's `INDEX.md`, to find where a source belongs. A user-named KB, or a stub's `kb:` field, is a strong hint, still checked for fit.
- **The page contract:** `$AI_LAYER/shared/snippets/wiki-page.md`, and the order of writing in `$AI_LAYER/shared/snippets/wiki-write-steps.md` (substitute `source` for `[NOUN]`, `INGEST` for `[WORKFLOW]`).

## Output contract

- **A routing for each source**, agreed before any is processed. The anchor KB is the one whose scope covers the source's strongest claim. When several sources wait, list them with a proposed KB each and confirm. If a source fits no KB, say so: it may need a new KB (the user's call) or not belong in the wiki at all.
- **A conversation before any writing:** the key takeaways first, then the open items one at a time, each resolved before the next.
  - **First-person sources** (transcripts, field notes, meetings the user was at): uncertain claims, such as misheard names, unclear numbers and garbled context.
  - **External sources:** gaps the user may know about (who someone is, whether a status has changed). A gap a public search could settle gets a web search, with the result shown for the user to confirm. Only a gap that's private, or that search can't settle, becomes a `[!caution]` callout or a Question (`$AI_LAYER/shared/snippets/questions.md`).
  - **Load-bearing claims of an external source** (figures, cause and effect, anything a decision might rest on): checked against arithmetic and physics, against existing wiki pages, and against the rest of the source. A claim that fails is raised one at a time with the working, marked as the assistant's check. The user chooses to drop it, write it flagged, or search for an independent figure.
- **Wiki pages** to the contract in `wiki-page.md`, in the order of `wiki-write-steps.md`, then its closing pass. One source often touches 10–15 pages. The source page goes in the anchor KB. Concept pages go in whichever KB owns the concept, and every touched KB's `INDEX.md` is updated. Use full-path wikilinks only where a filename clashes across KBs.
- **The cross-workflow check** (`$AI_LAYER/shared/snippets/cross-workflow-check.md`, with `in this source` for `[CONTEXT]`), then **learnings** (`$AI_LAYER/shared/snippets/learnings.md`, with `INGEST`).

## Must-nots

- **Don't write any wiki content before the conversation.** The user knows things the source doesn't, and a claim corrected after it's written leaves traces across many pages.
- **Don't process a source before its routing is agreed.** A wrong anchor puts the file in the wrong `curated/`, and moving it later breaks links.
- **Don't ask several questions at once.** One item, one answer, then the next: a batch gets skimmed and half-answered.
- **Don't create, split or merge a page the user hasn't agreed** in the closing pass. Those change the KB's shape, which is the owner's call.

## Known gotchas

- **The source is an advert.** Two or more of: claims sourced only from the vendor, a product or course plugged mid-text, urgency tied to an offer, no independent sources, the publisher is the vendor. Stop, name the signals, and ask whether to go on or bin it.
- **The file is only the wrapper.** A clip may hold a title, description, chapter list or paywall stub, not the content. A video or podcast needs its transcript, and an article its body text. Stop, say what's there and what's missing, and suggest a fix (re-clip, paste the transcript, fetch the page). A description is the uploader's pitch, not the source's argument.
- **Most load-bearing claims fail the plausibility check.** Say so, and ask whether to go on or bin the source.
- **The source type is unclear.** Speaker labels, Q&A shape and authorial voice usually tell you. If not, ask.

## Done when

Every source the user meant is in its anchor KB's `curated/`, its pages meet `wiki-page.md`, every touched `INDEX.md` lists them, the log line is written, and the closing pass, cross-workflow check and learnings are done.
