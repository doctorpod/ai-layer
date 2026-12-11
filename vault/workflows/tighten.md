---
name: tighten
description: Polish for dictated text, plus two narrow extras - query garbled words with the user, and split overlong sentences. Never rephrase. Use when the user says "tighten", "tighten this dictation", or leaves a %T marker block.
---

# Workflow: Tighten

Dictation does two things to the user's words. It garbles some of them, and it runs sentences together. The user writes in short, often abbreviated sentences, so the run-ons are not their style. Tighten undoes these two dictation effects. It is a limited exception to the rule that I never change the user's words, and it applies to dictated text only.

## Outcome

The dictated text reads as the user would have typed it. Every word is still theirs. Each garble is resolved by the user, not by me.

## Inputs

- **File mode:** every unstripped `%T` … `%` block in a file. The markers follow the same rules as the polish marker (see `polish.md`): each sits alone on its own line, and `%t` also works. If a file has no block, ask whether to tighten the whole body.
- **External file:** a named file outside the vault, such as a Google Doc. The whole body is the scope.
- **Chat mode:** dictated text pasted into a message. The message is the scope.

## Output contract

1. **Draft with queries.** Show the text with everything `polish.md` fixes already fixed, and the overlong sentences split. Mark each garble inline as a numbered bold bracket, `**[1: original words]**`. Under the draft, list each query with my best guess. Ask the queries all in one message, so the user can answer them in a single line ("1) … 2) …").
2. **Corrected text.** Put in the user's answers, then show the full text again. If a garble is still unresolved, leave it in a plain bracket and say so.
3. **Destination.** Ask where the text goes, unless the user already said. The options are the same as polish: in place (strip the markers), appended to a file, a new file, or held in chat.

## What tighten may change

Everything that `polish.md` allows, plus:

- **Split sentences.** Break a run-on at its natural joins. Use a full stop, colon or comma. Keep the user's fragments and abbreviations ("Heavy book.", "Has been on…"). Do not add a subject to make a fragment into a full sentence.
- **Resolve garbles, with the user's answer only.** Put in exactly what the user says, then fit it to the sentence with the fewest changes. Example: the user answers "we shouldn't" for "that way move to not have". The result is "that we shouldn't have", not "that we shouldn't to not have".

## Must-nots

- **Do not resolve a garble on my own, even when I am sure.** A confident guess that is wrong puts words in the user's mouth, and nothing shows that it happened. Give my guess, and let the user confirm it.
- **Do not rephrase, reorder, cut or add.** Splitting a sentence is the only change of shape. The words must stay the user's.
- **Do not tighten typed text.** The exception exists because dictation damages text. Typed text has no such damage, so it gets `polish` only.
- **Do not edit a file I cannot write.** Example: the Drive connector cannot edit a Google Doc that it did not create. Say so, and offer another destination.

## Known gotchas

- **A query answer can be partial.** Example: the user answers "Reading" for "Rooting I eat the stars". The rest of the phrase may still be garbled. Keep the rest in a plain bracket and ask once. If the user says "as it is", write the text with the bracket in place.
- **Swear words with asterisks.** Keep them as the user dictated them. In markdown, escape the asterisks (`f\*\*\*\*\*`) so that they do not turn into bold or italic.
- **Destination conventions.** Some destinations have their own rules. Example: a journal note can need a nav line that a script adds. Follow the destination vault's conventions, and ask when the user has told me to leave a part alone.

## Done when

- Every `[n: …]` query has an answer, or the user has chosen to keep it in a bracket.
- Every change from the raw text is one of these: a polish fix, a sentence split, or a user-supplied correction.
- The text is at the destination the user named, and any `%T` markers are stripped.
