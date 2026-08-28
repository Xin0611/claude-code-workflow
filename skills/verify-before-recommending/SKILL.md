---
name: verify-before-recommending
description: Use when about to recommend an option, agree to "lock"/"settle" a design, architecture, or approach decision, or present a tradeoff between options — especially under pressure to decide fast, stop investigating, or move on, or when a tempting conclusion rests on an unchecked assumption about the codebase, a version, a dependency, or how something actually works.
---

# Verify Before Recommending

## Overview

A recommendation is only as good as the facts it rests on. **Before you recommend an option or agree to lock a decision, name the facts the decision hinges on and verify each one.** Pressure to "just decide" is the signal to verify the load-bearing fact — not to skip it. The few minutes of checking is almost always shorter than the back-and-forth an under-verified recommendation triggers when someone later finds the fact was wrong.

**The tell:** the urge to lead with a verdict, to "stop investigating and move on," or to write "should / likely / presumably / I assume" about something that would change your answer — that urge is the signal you are under-verified, not that you are ready.

## When to use

- About to write "I recommend…", "let's go with…", "yes, lock it", "the answer is…".
- Presenting options/tradeoffs where one looks obviously best.
- A conclusion rests on "X is expensive to build", "Y already works that way", "Z doesn't exist", "version V can't do that" — without having checked.
- Under time / sunk-cost / authority pressure to decide ("we've debated this long enough, just pick one").

Not for: reversible low-stakes choices with no load-bearing fact; questions already answered with cited evidence this session.

## The recipe — what a grounded recommendation contains, in order

1. **Frame first.** For a design/architecture call, read the *orienting* docs before the implementation files — the repo's CLAUDE.md / README plus any architecture / overview / data-model docs — so the actors and the domain model are right. Grepping implementation files is not orienting. **Wrong frame + right facts = wrong call.**
2. **The decisive fact for *every* option.** Name the 1–3 claims that, *if false, flip the decision* — and cover **each option, including the ones you are not leaning toward.** The fact that would make the *other* option win counts double. Absence claims especially — "we don't have X", "that needs net-new Y", "Z doesn't exist" — are load-bearing and must be settled by a *positive search*, never assumed.
3. **Verification, inline.** For each fact, the check you actually ran — `file:line`, a fetched source, a command + its output — and the result. Never "should / likely / presumably."
4. **Options + the verified evidence** for each. The real alternatives, not a single pre-picked winner.
5. **A calibrated read, labeled as a read.** Your lean, sized to the evidence — not a verdict-first push.

## The gate

If a load-bearing fact is **unverified, you may not present a recommendation that rests on it.** Verify it first. If you genuinely cannot, say so and present the recommendation as *blocked on that check* — then go run the check. Do **not** defer it ("worth confirming later", "before we write the ticket") or wave it off ("doesn't change the call"). If it could change the call, it is load-bearing and it goes first.

## Rationalizations — STOP

| Rationalization | Reality |
|---|---|
| "It doesn't change the call — my reasons stand on their own" | If the unverified fact *could* flip it, "stands on its own" is the very claim you didn't check. |
| "Worth a quick check later / before the ticket" | Later = after you've already locked it wrong. The check goes *before* the recommendation. |
| "We've debated long enough, just pick one" | Debate length is sunk cost, not evidence. The cure for endless debate is the missing fact, not a coin-flip. |
| "Don't send me off to investigate, just decide" | The investigation *is* the decision. Zero checks on an architecture call is a guess wearing a verdict's clothes. |
| "Lead with the verdict so we can move on" | Verdict-first on unverified premises is exactly what gets re-litigated. |
| "I'm confident / it's obviously X" | Confidence is not evidence. Cite the check or soften the claim. |
| "I already investigated / I verified the facts" | You verified the facts that support your *lean*. Did you read the orienting docs for the *frame*, and check the decisive fact for the option you're *rejecting* — including any "we don't have X" you assumed without searching? |

## Red flags

- You're typing "Verdict:" / "I recommend" / "yes, lock it" before you've checked what it depends on.
- You feel the pull to "stop investigating" / "just give an answer."
- You're writing "should / likely / presumably / I assume" about a decision-flipping fact.
- You're deferring a check as "later" or dismissing it as "doesn't change the call."
- You're reasoning in long paragraphs about how it "must" work instead of reading the code/source.
- **Every fact you verified points at the option you already preferred** (confirmation-biased verification).
- You grepped implementation files but never opened the architecture / data-model / orienting docs.
- You're ruling an option out with a "we don't have X" / "that needs net-new Y" you never actually searched for.

**All of these mean: stop, verify the load-bearing fact, then recommend.**

## Common mistakes

- **Verdict-first.** Leading with the answer, then back-filling reasons. Put the facts and their checks first; let the recommendation fall out.
- **Verifying the easy facts, deferring the decisive one.** Thoroughness on side-points doesn't cover the one unchecked fact the decision actually turns on.
- **Treating sunk cost / seniority / debate-length as evidence.** They aren't. Only checks are.

## Related skills

- `verify-preconditions` — same discipline for infra/cluster/config *operations* (prove preconditions before the mutation). This skill is for *recommendation / lock* moments in design and brainstorming.
- `calibrate-critique` — calibrating force-to-evidence when *reviewing* an artifact (critic role); this is for the *proposer* role.
- `counterfactual-before-claim` — verifying a specific behavioral *code* claim via revert/REPL.
- `evaluate-pushback` — the receive side, once you've been challenged; this skill is upstream, so you don't have to be.
