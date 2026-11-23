---
name: wayfinder
description: Map out a fuzzy, too-big-for-one-session project into a destination and a set of small decisions (waypoints), then work through them one at a time across sessions. Quick chart for clear, linear jobs.
---

# Wayfinder Workflow

Triggered by: "wayfinder this", "map this out", "help me find a way forward", "chart a way forward"

Adapted from Matt Pocock's wayfinder skill (https://github.com/mattpocock/skills) for vault use. For a project that's too woolly or too large to just start doing — you don't know the order, there are several unresolved decisions, and it'll span more than one session — wayfinder builds a **map**: a destination statement plus a list of small decisions (**waypoints**) to resolve one at a time.

Don't confuse this with:
- `radar` — a situation to watch, no action implied.
- `greenhouse` — an idea you already understand, deliberately parked.
- `post-mortem` — investigates something that already went wrong.

Wayfinder is for active, unclear, multi-step efforts you actually want to move forward on. For a clear, linear job, use **Mode: Quick chart**: the same map, without the grilling.

A map is a **thread**. Every thread starts as one of two things:
- a **seed**: the owner's own idea (a greenhouse entry is a seed that hasn't started). The owner agrees what done means, and the compass check is the sign-off.
- an **ask**: someone else's want, such as a ticket or a client's brief. The asker agrees what done means.

## Scope

Each map lives at `_wayfinder/<kebab-case-slug>/map.md`, the slug naming what that thread is. It sits inside its **home** (a gig or project folder) when one exists, e.g. `projects/<home>/_wayfinder/<slug>/map.md`, which keeps the map next to the rest of the home's material instead of needing every update made twice. A home can hold many maps, one per thread, each in its own slug folder: never put a map directly at `_wayfinder/map.md`. Fall back to `_wayfinder/<slug>/map.md` at the vault root only when the subject has no home of its own (e.g. a household task like `chimney-water-ingress`).

## Map format

```
---
categories: ["[[Wayfinder]]"]
aliases:
  - [human-readable version of the slug, e.g. chimney-water-ingress -> chimney water ingress]
status: active
opened: YYYY-MM-DD
updated: YYYY-MM-DD
tags:
  - ai-generated
---

## Destination
[One sentence: what "sorted" looks like. What's explicitly out of scope.]

## Decisions so far
- YYYY-MM-DD — [waypoint] → [resolution]

## Waypoints

### Open (the frontier)
- [ ] **[title]** — HITL/AFK. [one-line question this waypoint needs to answer]. Blocked by: none

### Blocked
- **[title]** — HITL/AFK. [one-line question]. Blocked by: [waypoint title]

### Parked
- [ ] **[title]** — HITL/AFK. [one-line question]. Parked: [why, and what would bring it back]

### Resolved
- [x] **[title]** — [resolution]. YYYY-MM-DD
```

**HITL** (human in the loop) — needs the user directly: a call only they can make, someone they need to contact, information only they have.
**AFK** — something the assistant can research or draft, now or in the background, without the user needing to be present.
**Parked** — deliberately set aside: not dropped, not blocked, just not being pursued now (e.g. a route that was mothballed). Parked waypoints are never part of the frontier.

**Which section.** A waypoint's section follows its `Blocked by:`. **Open** holds only waypoints with `Blocked by: none`. One whose blocker is unresolved (another waypoint not yet in Resolved, or something outside the map such as a person or another team) goes under **Blocked**. **Parked** overrides both. This applies to anything that writes a map, including other workflows adding waypoints during propagation.

**Blocked waypoints are plain bullets, not tasks.** Write a Blocked waypoint as `- **[title]** …`, with no `[ ]` checkbox, so the Tasks plugin's task lists don't show work that can't start yet. When a waypoint moves to Blocked, drop its checkbox; when it's unblocked and moves to Open, put the `- [ ]` back.

**Keep waypoints short.** A waypoint line says where it stands now and what's next, in a sentence or two, plus its `Started` date and `Blocked by:`. It is not a progress log. Detail (findings, figures, dated progress) goes in a companion note next to the map (an inventory, a research note, a log note) and the waypoint links to it. When a waypoint grows past a few lines, move the detail out and leave a link. The same applies to entries under Resolved: the outcome in a line or two, with a link for the detail. Long waypoints are where superseded facts hide.

## Mode: Chart

Use the first time a project is mapped — no `map.md` exists yet for it.

1. **Scan first** — check `_wayfinder/` for a close match, and check whether a home for this subject already exists elsewhere (e.g. under `projects/`). If a matching wayfinder map exists, offer to add to it instead of starting a new one. If no map exists yet but a home does, place the new map inside that home (see Scope) rather than at the vault root. A single ticket's thread is its work folder, or its own checklist when it has none: chart a map for an ask only when it's bigger than one ticket or still woolly, and then its tickets hang off the map.
2. **Name the destination.** This is the first act, before any waypoint exists. Say whether the thread is a seed or an ask, and so who has to agree what done means: the owner for a seed, the asker for an ask (for an ask, the destination stays a draft until the asker has agreed it). Use `grill-me` rules: one question at a time, offer a best-guess answer, ask the user to confirm or correct. Keep going until the destination is a single concrete sentence with a clear boundary (what's in, what's explicitly not).
3. **Compass check.** Run the quick check in `_AI/local/workflows/compass.md` against the destination. Show the one line, and include it in the map (step 5) just under the Destination as `**Compass:** …`.
4. **Surface the waypoints.** Same grilling approach: work out what's actually unknown or blocking — decisions, missing information, people to contact, things to research. Each becomes one waypoint: a short title, a one-line question it needs to answer, HITL/AFK classification, and any blocking dependency.
5. **Write `map.md`.** Destination, empty "Decisions so far", waypoints sorted into Open/Blocked/Parked/Resolved (Parked and Resolved start empty). Set `aliases:` to the slug with hyphens replaced by spaces (e.g. `chimney-water-ingress` → `chimney water ingress`), so the map can be wikilinked in plain English from journal entries and project notes.
6. **Confirm** — tell the user the file path and read back the frontier (the open, unblocked waypoints) — that's what's actionable next.

## Mode: Quick chart

Use for a clear, linear job, where the steps and their order are already known (triggers: "quick chart", "quick map", or Chart mode when the owner can list the steps straight off).

1. **Scan first**, as in Chart.
2. **Destination**: one line, plus the compass line (`**Compass:** …`, from the quick check in `_AI/local/workflows/compass.md`). Say who agrees what done means (seed or ask) and confirm the line with the owner. No grilling.
3. **Waypoints**: the steps as a list, in order. The first is Open; each later one is Blocked by the one before unless the owner says they can run in parallel. Classify each HITL/AFK.
4. **Write `map.md`** in the usual format, and **confirm** as in Chart.

If the job turns out woolly while doing this, switch to Chart mode.

## Mode: Work the frontier

Use when a `map.md` already exists and the user wants to keep moving (triggers: "next waypoint", "work the wayfinder", "wayfinder this" naming an existing project).

1. Read the map. List the frontier — open, unblocked waypoints. If any Open waypoint names an unresolved blocker, move it to Blocked first and say so.
2. Take one waypoint at a time, in conversation. When work on an Open waypoint begins (this session or outside it), add `Started YYYY-MM-DD` to its line if it isn't already there; the frontier page uses it to tell started from could-start:
   - **HITL** — grill it out (`grill-me` rules) until it's actually resolved, not just discussed. Don't manufacture a decision on the user's behalf.
   - **AFK** — offer to research it now (WebSearch, past notes) or flag it for later; do the research and report findings.
3. **On resolution** — move the waypoint to Resolved with the outcome and date, append a line to "Decisions so far", update the `updated:` frontmatter, and check whether any Blocked waypoint is now unblocked (move it to Open if so, restoring its `- [ ]`).
4. **Refresh before finishing.** Before ending the session, reread every waypoint touched this session (and any whose facts it changed, such as a size, price or plan reused elsewhere in the map), plus the Destination and any Decisions that mention the same facts:
   - Rewrite each as it stands now: current state and next step. Delete text that's been overtaken (an old plan, a superseded figure, "still to do" items now done) rather than appending a correction after it. Dated history belongs in "Decisions so far" or a companion note, not in the waypoint.
   - Apply **Keep waypoints short**: move detail out to a companion note and link it.
   - If the work left on a waypoint is a different job from the one it was opened for, resolve it and open a follow-on waypoint for what remains.
   - Re-check sections: anything now blocked, unblocked or parked moves (see **Which section**).
   - Update `updated:`.
5. Prefer resolving one or two waypoints per session over trying to clear the whole map — the discipline is incremental progress, not a single marathon session.

## Mode: Add waypoint

Use when a new decision or unknown surfaces mid-project.

1. Classify it HITL/AFK and set `Blocked by:`. If the blocker isn't resolved, file it under Blocked; otherwise Open (see **Which section**).
2. Update the `updated:` frontmatter.

## Mode: Review

Use when the user asks to review wayfinder projects.

1. Read all `_wayfinder/*/map.md` files.
2. Summarize: destination + frontier size + last updated, per project.
3. Flag anything that looks stalled (no updates in a long time) or resolved-in-spirit (all waypoints resolved — offer to close it).

## Project sync

Applies only when a wayfinder map is nested inside a home (see Scope) — a root-level map with no home has nothing to sync with.

When resolving a waypoint establishes something true about the project itself — a fact, a decision, a contact made — not just bookkeeping on the map, offer to route it into the project properly: `debrief` if it's first-hand material worth verifying, `ingest` if there's source material to fold in. Don't let a real project fact live only in "Decisions so far" if the project's own wiki should know it too.
