---
tags: [ai-layer-docs]
sources:
  - vault/workflows/tighten.md
checked: 2026-12-11
---

# tighten workflow

*Polish for dictated text, plus two extras: it asks you about garbled words, and it splits run-on sentences. Your words stay yours.*

## When to reach for it

You dictated the text. Some words came out garbled, and the sentences run on far longer than you would type them. For typed text, use [[polish workflow|polish]].

## How to invoke

- `/tighten`, or say "tighten", with a file that has a `%T` … `%` block in it. The block follows the same rules as the [[polish marker]], with `T` in place of `P`.
- Name a file outside the vault, such as a Google Doc. The whole body is the scope.
- In chat: paste the dictated text into a message.

## What it writes

It works in two rounds:

1. **A draft with queries.** It shows the text with polish's fixes made and the long sentences split. Each garble is a numbered bracket, with its best guess listed below the text. You answer all the queries in one line.
2. **The corrected text.** It puts in your answers and shows the text again. Then it writes the text to the destination you choose, the same as polish.

## What it may change

Everything polish may change, and also:

- **It splits sentences** at their natural joins. It keeps your fragments and abbreviations. It never adds a subject to a fragment.
- **It corrects garbles, using your answer only.** It never puts in its own guess, even when it is sure.

It never rephrases, reorders, cuts or adds.

## Worked example

You dictate:

```
%T
Talking with Ian last night at bingo need to walk as well as do strength training. Pinsteus walk now. Has been on a fitness regime for a few weeks now he has a home gym freeways growing machine
%
```

Round 1 shows:

> Talking with Ian last night at bingo. Need to walk as well as do strength training. **[1: Pinsteus walk now.]** Has been on a fitness regime for a few weeks now. He has a home gym: **[2: freeways growing machine]**.
>
> 1. I can't guess this one.
> 2. "free weights, rowing machine"?

You answer "1) Hence this walk now 2) free weights, rowing machine". Round 2 gives:

```
Talking with Ian last night at bingo. Need to walk as well as do strength training. Hence this walk now. Has been on a fitness regime for a few weeks now. He has a home gym: free weights, rowing machine.
```

"Has been on…" stays a fragment, because that is how you write.

## Compared with…

- **[[polish workflow|polish]]**: polish never changes the shape of a sentence. It only flags a garble as `[unclear: …]`. Tighten splits sentences and asks you to fix each garble.

## Related

- [[polish workflow]] · [[polish marker]]
- Workflow file: `$AI_LAYER/vault/workflows/tighten.md`
