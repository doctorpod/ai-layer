---
name: sweep
description: Sweep every new input note in the vault (log notes, or journal notes), or one named note. Deals with each one completely, records what's still owed in its status, and commits.
---

# Sweep

Triggered by: "sweep", "run a sweep", "sweep the logs", "sweep this note", "sweep" + a note. The last two run single-note mode.

Input notes are what makes things change in a vault: log notes, or journal notes in a vault that keeps a journal. A sweep makes sure every new or edited one is dealt with completely: tracking surfaces updated, tasks threaded, any debrief it owes kept in view. It's run by hand several times a day, or on one note straight after it's written ("minute this" runs it in single-note mode).

Every rule for processing an input note lives here. Other workflows point here and keep no copy.

**Quiet by default.** A sweep does its bookkeeping without narrating it. It speaks only to ask for a decision that's the owner's (a confirmation a step needs, a question about a note), and at the end to report what changed about what to do next (Step 4), followed by one greenhouse line (Step 5). No per-note announcements, no lists of files touched, no commit line unless the commit failed.

A sweep runs the vault's `steps` on each note: `propagate` (below) or a vault workflow, followed in full with its own confirmations. Everything mechanical is done by `$AI_LAYER/vault/scripts/sweep.py`; spend effort only on judgement.

## States

Two frontmatter fields on an input note, both defined here and nowhere else:

| Field | Means | Written by | Cleared by |
|---|---|---|---|
| `swept: <hash>` | A sweep has looked at the note as it stands. A hash of its body, ignoring link paths, so moves don't count but any edit (a ticked task included) does. No stamp, or one that no longer matches, puts the note in "To process". | `sweep.py` only (`finish` or `mark`) | an edit to the body, which makes it stop matching |
| `status: needs-debrief` | It changes what's true about a subject, so it owes a debrief. The only value `status:` takes. | sweep, when `propagate` stops for a debrief | `debrief`, which removes `status:` once it has taken the note as a source |

A note with a matching stamp and no `status:` owes nothing. A skipped or stopped note gets no stamp, so it stays listed. Neither field describes the note's tasks.

## Step 1: Open with what's owed

Run `python3 $AI_LAYER/vault/scripts/sweep.py .` from the vault root. Its output is everything this run needs:

- **`Steps:`** the vault's steps, then any `Config:` problems. If it exits saying there's no config or no entry for this vault, stop (in single-note mode, take its fallback) and tell the owner to add one from the commented example in `$AI_LAYER/shared/config.example.yml`.
- **Owes a debrief** and **To process**, each note with why it's listed: `new`, `content` or `tasks ticked` (changed lines marked `+` and `-`), `edited` (changes unknown), or a status as written.
- Each note's body, its **Home** and its **Linked** surfaces; then each home's wayfinder maps. Don't re-read a note unless it's shown in part and you need the rest.
- **`uncommitted`** flags, and **Uncommitted elsewhere** at the end: the owner's changes, which Step 3 asks about.

If the debrief pile isn't empty, open with one line naming the notes in it, so parked work is seen on every run. Don't start on the debriefs: a debrief is the owner's call, run separately.

If there's nothing to process, say so in one line (after the debrief line, if any), then go to Step 5: no finish, no report.

## Step 2: Work through each note

Take the notes to process one at a time, oldest first. For each:

1. Say nothing about the note unless you need the owner for it. A note tagged `ai-generated` (written by a past session, not the owner) always needs the owner: before running its steps, say it's AI-generated and ask whether to go ahead, so nothing a past session wrote reaches the surfaces unseen. When you raise a note, name it, its date and why it's listed.
2. Run the vault's steps on it in order. For an edited note, work from the marked changes; earlier propagation covers the rest.
   - Run `enrich-tasks` whenever it's a step and the note has dangling tasks (open tasks with no thread link, as `enrich-tasks` defines them).
   - Any workflow a step follows keeps its questions and confirmations (enrich-tasks' proposal table, greenhouse's offer to fold into a close match), but not its telling the owner what it wrote: enrich-tasks' Step 5 report, greenhouse Capture's compass line and filename-and-summary confirm (the compass line still goes in the entry). Step 4 covers what matters.
   - If `propagate` stops for a debrief, carry on with the remaining steps, but don't run the debrief.
3. Record the outcome, changing no other frontmatter:
   - `propagate` stopped for a debrief: set `status: needs-debrief`, and the note is swept.
   - every step ran to the end (for enrich-tasks, the owner answered its table, even if some tasks were kept dangling): the note is swept.
   - otherwise it isn't swept.

Whenever the owner is asked about a note, they can answer with:

- **"skip":** move to the next note; it isn't swept.
- **"nothing needed":** the note is swept without running the steps.
- **"stop":** end the loop here and go to Step 3 with what's done so far.

Keep two running lists: the notes swept, and every other file the sweep or its steps touched.

### The `propagate` step

Work out where else the note belongs, and apply it there.

1. Start from the surfaces in the script's output: the note's linked surfaces, then its home's wayfinder maps. For each, decide whether the note changes it, and how:
   - `_wayfinder/` maps (per `$AI_LAYER/vault/workflows/wayfinder.md`) and `_greenhouse/` entries (per `$AI_LAYER/shared/workflows/greenhouse.md`)
   - question notes in the `questions/` of the knowledge base the note's subject belongs to: answer, dismiss, or open one, per `$AI_LAYER/shared/snippets/questions.md`. Only linked ones are listed, so look further only when the note bears on a knowledge base's open questions.
2. Cross-link both ways: the note names the places it fed; those places cite the note.
3. If the edits touch four or more files, confirm the plan with the owner before applying. Otherwise apply them without comment.
4. Note, for Step 4, any change to what's next: a waypoint opened, resolved, or moved in or out of Blocked; a question opened or closed; a task added, ticked or dropped.

**Boundary: propagate never touches the wiki.** No `wiki/` pages, no concept notes, no `INDEX.md`. It moves logistics and status, the small facts that live on the surfaces above ("John moved the meeting to Wednesday", "the quote came back at £4k"). If the note changes what's true about a subject (correcting a fact, adding a claim, not just moving a status), stop: keep the edits already made, and the note gets `needs-debrief` in Step 2.3. Debrief carries it into the wiki against a source. Don't run it.

## Single-note mode

Given one note ("sweep this note", "minute this", or the owner pointing at a note), run Step 1 without its opening report and take only that note's block, then Step 2 on that note alone, then Steps 3 and 4. Skip Step 5.

If the vault has no `sweep:` entry, or the note isn't one of its input notes, run `propagate` and then `enrich-tasks` on it (if it has dangling tasks), set no `status:`, and finish with Step 4. Nothing is stamped or committed, so if there's nothing to report, the one line is `Applied <note>; nothing changes what's next.`

## Step 3: Finish

If any file in either list was flagged `uncommitted` or listed under Uncommitted elsewhere in Step 1, list those and ask before including them. Leave out any the owner says no to. Then run, from the vault root:

`python3 $AI_LAYER/vault/scripts/sweep.py finish . --swept <note> ... --files <file> ...`

It stamps the swept notes, then commits only the named files. Run it whenever there was something to process, even if every note was skipped (no `--swept`). Say nothing about a commit that went through. If the commit is blocked, say why in Step 4; the files stay staged.

## Step 4: Report

Report only changes to next actions, one line each, each with a link to where it lives:

- tasks added, given a thread, ticked or dropped (from `enrich-tasks` and `propagate`)
- waypoints opened, resolved, unblocked or newly blocked
- questions opened, or closed with an answer
- notes that now owe a debrief
- notes skipped or stopped on, which stay owed
- a blocked commit, and why

If there are none, report one line: `Swept N notes; nothing changes what's next.` Never list the files touched or the notes swept one by one.

## Step 5: One greenhouse entry

Run `python3 $AI_LAYER/vault/scripts/greenhouse-today.py .` from the vault root. It prints nothing, or one parked idea from the `_greenhouse/` of this vault or of a code base in its `repos:`, picked so every entry comes round in turn. It stamps the pick in the entry's frontmatter, so an ignored entry still moves to the back. It picks at most one entry a day per vault.

If it prints an entry, read the entry and end with one line: its title, a one-sentence gist of what the idea is, when it was parked, and `drop, keep or important?`. The owner doesn't have to answer.

When the owner answers, run `python3 $AI_LAYER/vault/scripts/greenhouse-today.py <answer> <entry>`:

- **drop:** the script resolves the entry, as greenhouse's Resolve mode does. It isn't picked again.
- **keep:** it comes back later, and later each time it's kept.
- **important:** it comes back sooner. From the second time, the script says so: offer to chart it with `wayfinder`, which starts its thread.

Don't commit the entry's change: it may be in a code base's repo, not this vault's.
