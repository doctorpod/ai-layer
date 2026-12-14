The contract for a KB wiki page, followed by every workflow that writes one (`ingest`, `debrief`, `normalise`). `wiki-write-steps.md` says the order; this says what a finished page looks like.

## Sizing: one claim per page

Pages drift toward being source-shaped: one page per idea a source raised, laid out the way the source laid it out. Those pages are too specific for later sources to link to. Before creating or updating a concept page:

- **Look for an existing home first.** Search the KB's `wiki/` (the `obsidian` CLI, or grep `INDEX.md`'s one-line descriptions) for a page whose core claim already covers the material. If one does, add a footnoted paragraph to it rather than creating a page. Enriching is the common case.
- **Merge only on the same claim**, not the same topic. "Also about hedges" isn't enough; a genuinely different claim gets its own page.
- **State the page's point as a one-sentence claim.** No claim means you have a topic, and the material belongs on a page that makes one. A claim that names a source, date or project is too specific: generalise it, title the page after the general claim, and put the specific case under `## Evidence`. Example: "Bob Newington advised removing the leylandii" becomes `Conifers and native planting` ("Fast-growing conifers crowd out native planting and are usually worth removing"), with Bob's advice as one Evidence bullet.

## The source or subject page is a pointer

The page named after the source (or, in a debrief, the subject) carries no prose of its own, in every KB:

```markdown
# <Source or subject name>

**Summary**: What this source is and what it fed into.
**Sources**: [[the-curated-source-file]]
**Last updated**: YYYY-MM-DD

---

This source contributed to:

- [[concept-page-a]]: one line on what it added
```

Older full-prose source pages are converted by `normalise`, not by an ordinary ingest or debrief.

## Concept page format

```markdown
---
tags: ["ai-generated"]
---

# Page Title

**Summary**: One or two sentences describing this page.
**Sources**: [[source-file]]
**Last updated**: YYYY-MM-DD

---

The durable idea, in lively prose with short paragraphs and concrete images, with
[[wiki-links]] to related concepts. It names no source: this part stays true as
sources come and go.

## Evidence

- One bullet per instance where a source supports, illustrates or complicates the idea.

## Related

- [[related-concept]]
```

- **Write the idea as a standalone article, not a source summary.** Wrong: *"In this talk, Tolle explains that the ego loves its problems…"* Right: *"The ego maintains itself through problems…"* Someone who has never seen the source should find the page worth landing on cold. Generic doesn't mean short: one idea, unpacked in full. Follow `$AI_LAYER/vault/STYLE.md`.
- **The two parts check each other.** Evidence with no idea above it is source-shaped. An idea with no Evidence is unsupported.
- **Images:** for a concrete concept (a named diagram, building, map, tool or species), search Wikimedia Commons for a JPG or PNG, at most 2–3 searches. Save it to `<kb>/assets/<page-name>.<ext>`, run `python3 $AI_LAYER/vault/scripts/normalize-image.py` on it, and embed it after the `---` divider. Skip abstract concepts, and never force a poor image.

## Citations

Every factual claim traces to its source.

- **One source:** the header `**Sources**:` field covers the page. No markers needed.
- **A second source arrives:** switch to footnotes. First retrofit: put `[^1]` after *every* sentence already on the page, Evidence bullets included, pointing at the source the header names. One marker per sentence, not one per paragraph: the header was each sentence's only citation, so a sentence left unmarked goes uncited when the header is dropped. Then footnote the new claims, define each footnote once at the bottom (`[^1]: [[source-page]]`), and reuse a number when a source is cited again. Drop the header field only when every sentence has a footnote.
- **Never blend two sources into one sentence**, even if it reads better. A merged sentence can't be traced to either source.

### Flags

Put a callout straight after a claim with a problem:

```
> [!caution] Brief synopsis of the issue
> Detail: which sources conflict, why it's uncertain, where in the source to check
```

Use it for a **source conflict**, a claim with **no source**, **uncertain source quality** (poor audio, OCR errors; give a timestamp or heading), or an **implausible claim** (give the working, marked as the assistant's own check).

**Before flagging a no-source claim that a search could settle** (a fact or figure, not an anecdote or opinion), offer the user a web search, and show what it found before anything lands. A web result is unvetted, unlike every other source here.

- **Nothing found:** write the callout, and say a search was tried.
- **One fact, used once:** footnote it, `[^n]: [Title](URL), accessed YYYY-MM-DD`. The page is now multi-source, so the retrofit applies.
- **Several facts, or a source worth reusing:** don't absorb it now. Write a stub into the vault-root `inbox/`, named for the page's title, and note the claim as pending against it:

  ```markdown
  ---
  tags: ["ai-generated", "web-stub"]
  url: https://...
  last_accessed: YYYY-MM-DD
  context: "[[note-this-came-from]]"
  kb: target-kb-folder-name   # optional hint; omit if unsure
  flagged_for:
    - topic one
  ---
  ```

A sentence the assistant writes itself to bridge a gap, from no source at all, follows `$AI_LAYER/shared/snippets/surmise.md` instead.

## Closing pass

After the pages are written:

- **Glossary.** For each term or named concept in the pages just written that could stand as a glossary entry, look for a note by that name (`obsidian file file="<term>"` where the CLI exists). Has `categories: ["[[Glossary]]"]`: skip. Exists without it: propose adding it. Missing: propose a new note. Propose one at a time and wait. A new note is named for the term (lowercase with spaces; acronyms uppercase), with `categories: ["[[Glossary]]"]`, `tags: [ai-generated]`, an italic one-sentence definition, then optional detail. Add `aliases` only for genuine synonyms.
- **SPATIAL.** If the material makes location claims, check `SPATIAL.md` (format: `$AI_LAYER/shared/snippets/spatial.md`), or offer to create one for a physical site that has none.
- **Sizing review**, for each page created or touched in this pass only (a back-catalogue review is `normalise`'s job). List its inbound links. Links that point to it for clearly different reasons: propose a split. One link, from its own source page: propose merging it into a broader parent. Propose one at a time and wait.
