---
name: enrich-tasks
description: Enrich a note's dangling tasks (usually a meeting or stand-up note) by proposing a thread link and plain-word fields for each, then writing only what the user confirms. Run by heartbeat as part of processing a note, or by hand.
---

# Enrich tasks

Triggered by: "enrich the tasks", "enrich tasks", "tidy the tasks", "enrich" + a note's tasks. `heartbeat` runs it on each note it processes (including through "minute this").

> [!warning] Must not
> Never edit a note without the user's confirmation of the proposal table in this session. That holds when this workflow is run by another workflow: a change agreed there doesn't cover the edits proposed here.

Tasks stay in the note where they were written. This workflow only appends plain-word fields to their lines, so each task names its thread and who it involves, and Tasks plugin queries can find it. Facts about a task are plain words, a colon and a link:

| Part | Meaning |
|---|---|
| link to a thread note | the thread the task joins: a wayfinder map (by alias), a ticket (by alias, such as `[[CVT-344]]`, joining its work folder), or a project note (`categories:` including `[[Projects]]`, by name). No thread link makes it a dangling task. |
| `Expected by: [[person]]` | someone is expecting this from the owner, whether they asked or the owner offered. Only a link counts: "expected by Friday" is ordinary text. |
| `Waiting on: [[person]]` | the task waits on someone else. |
| `Blocked by: [[note]]` | the task can't start until that note's `status:` means done. Only notes can block a task. |
| 📅 date | due by this date. |

`- [/]` is started, `- [x]` with a ✅ date is done, and `- [-]` is dropped.

A note's `status:` means **parked** when it's `inactive`, `backlog`, `parked` or `paused`, and **done** when it's `done`, `closed` or `resolved`. For a Question (`categories:` including `[[Questions]]`), `pending` is live and every other status means done.

## Step 1: Find the dangling tasks

- **Scope:** the note the user named. Read the note itself.
- **Dangling:** an open task (`- [ ]` or `- [/]`) with no link to a thread note (a wayfinder map, a ticket or a project note). Skip notes whose tasks are out of play: a parked or done `status:`, `ignore_tasks: true`, templates, and notes inside a work folder (`delivery/work/`), whose checkboxes are internal. A heartbeat input note is never skipped for its `status:`, which there records what heartbeat still owes the note.
- None found: say so in one line and stop.

## Step 2: Know the threads

Find the live threads the tasks might belong to, so each can be matched to a thread and duplicates spotted: the wayfinder maps (`**/_wayfinder/*/map.md`, by alias), the tickets and work folders (by ticket alias, such as `[[CVT-344]]`), and the project notes (`categories:` including `[[Projects]]`, by name) whose `status:` isn't parked or done. Read their open waypoints, checklists and tasks for duplicates.

## Step 3: Propose, all at once

One table, one row per task. For each, propose:

| Column | Propose |
|---|---|
| Still live? | keep; done (if the vault shows it's done); or drop (if it's stale or no longer wanted) |
| Duplicate of | the existing waypoint, checklist line or task it repeats, if any. Suggest drop, with "covered by ..." |
| Thread | the thread link to add, or "dangling" |
| `Expected by:` | a person link, if the note shows someone is expecting this from the owner, whether they asked or the owner offered |
| `Waiting on:` | a person link, if the task is really waiting on someone else |
| `Blocked by:` | a note link, if the task can't start until that note's `status:` means done |
| 📅 | only if the note gives a deadline or an event. Then ask "by when?" for the date |

Base every proposal on the note's own words, links and context, and on the threads from Step 2. Don't invent people, deadlines or links. If unsure, leave the cell blank and say why.

The user confirms or corrects the whole table in one reply. Don't go task by task unless they ask.

**Stop. Write nothing until the user replies to the table. If they don't reply to it, nothing is written.**

## Step 4: Write what was confirmed

- **Never change the task's own words,** and never move a task out of its note.
- Append to the end of the description, before any Tasks plugin emoji fields: the thread link, then `Expected by: [[person]]`, `Waiting on: [[person]]`, `Blocked by: [[note]]`. The Tasks fields (⏫ 📅 🆔 ⛔ ✅) stay last, as the plugin needs; a new 📅 goes with them.
- **Done:** change `[ ]` to `[x]` and add `✅ YYYY-MM-DD` (today).
- **Dropped:** change `[ ]` to `[-]`.
- A task kept as dangling with nothing to add is left as it is.

Example:

```
- [ ] Prod MG for meeting
- [ ] Prod MG for meeting [[cdp data ingest]] Expected by: [[Michael Greenall]] 📅 2026-11-09
```

## Step 5: Report

One line per note: how many tasks got a thread or fields, how many were marked done, how many were dropped, and how many are still dangling.
