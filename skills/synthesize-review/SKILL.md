---
name: synthesize-review
description: Use when reviewing a long, multi-section artifact (a spec, plan, design doc, RFC, runbook, or any document written section by section) — OR when merging several independent per-section reviews of such an artifact into one coherent result. Triggers on "review this whole spec", "review this plan", "this is long, go section by section", "here are the section reviews, pull them together", "does this doc hang together", "anything contradict across sections", or any request to review an artifact too long to hold as a single thesis. Does the document-GLOBAL work that per-section review structurally cannot: a coverage gate so no section is silently skipped, cross-section contradiction detection, constraint-tracking (promises made early and dropped later), an unverified-dependency sweep, and a single priority-ordered merge of every section's asks. Pairs with calibrate-critique, which handles the per-section calibration; this skill handles what only a whole-document view can see.
---

# Synthesize Review

> A long artifact fails differently than a short one. The dominant defects aren't weak local arguments — `calibrate-critique` already handles those per section. They're *gaps between sections*: a section quietly skipped, section 9 contradicting the data model in section 2, a constraint promised in the preamble that no later section honors. None of these are visible from inside any single section. They're only visible from above.

## What this skill is for

This is the **document-global pass.** It assumes per-section review either already happened (you've been handed the section outputs to merge) or will happen under `calibrate-critique` (you run that per section, this once at the end). This skill deliberately does *not* re-do per-section calibration — that work belongs to `calibrate-critique` and duplicating it here just fatigues the reviewer across a long doc, which is exactly how sections get skipped.

It does five things, and only these five:

1. **Coverage gate** — prove every section was actually read and accounted for.
2. **Cross-section contradiction detection** — find places where sections disagree.
3. **Constraint-tracking** — find promises made early and silently dropped later.
4. **Unverified-dependency sweep** — collect, document-wide, every claim the artifact rests on but never establishes.
5. **Merged ask-list** — one priority-ordered set of actions, deduplicated across sections.

If the output doesn't contain all five, it isn't done.

## Why per-section review can't do this

Section-by-section review has a signature failure: it *feels* thorough while having quietly skipped the three densest sections, because attention degrades across a long document and nothing forces a check. And every cross-cutting defect — contradiction, dropped constraint, document-wide dependency — is by construction invisible to a reviewer looking at one section at a time. A reviewer reading §9 in isolation cannot know it contradicts §2. Only a pass that holds the whole artifact (or all the section reviews) at once can catch it. That pass is this skill.

## The five passes

### 1. Coverage gate — do this first, mechanically

Before any analysis, **inventory every section.** List each section heading, in order. Then account for each one with a single line — even "nothing flagged" is a valid entry, but the entry must exist:

```
§1 Overview          — context only, nothing flagged
§2 Data model        — see contradiction C1; ask A2
§3 Auth flow         — flag F1 (unverified: GoTrue session TTL)
§4 …                 — …
§7 Appendix          — boilerplate, not reviewed in depth (flagged as un-reviewed)
```

The rule: **a section may be skipped, but a skip may not be silent.** "Didn't review §7 in depth" is fine; §7 missing from the inventory is not. This single mechanism is what prevents the dense-section blind spot — the inventory makes an omission visible to both you and the reader.

If you were handed per-section reviews rather than the raw artifact, the gate runs against *those*: every section that exists in the artifact must have a corresponding review, and any section with no review is itself a finding ("§5 has no review — was it covered?").

### 2. Cross-section contradiction detection

Walk the artifact (or the section reviews) for claims that conflict. The common shapes:

- **Direct contradiction** — §2 says credits are reserved synchronously; §6 says the reserve is write-behind. Both can't hold.
- **Interface drift** — §3 defines an API returning `{balance, reserved}`; §8 consumes `{available}`. The contract changed and a consumer didn't follow.
- **Terminology collision** — "commit" means the credit-commit phase in §4 and a git commit in §9; or two sections use the same name for different things, or different names for the same thing.
- **Assumption mismatch** — §2 assumes single-tenant; §7's namespace-per-project design assumes multi-tenant.

For each, name both sites and state which (if either) you believe is right — calibrated, per `calibrate-critique` §3. If you don't know which is correct, say so; the value is in surfacing the conflict, not necessarily resolving it. Contradictions are document-defects regardless of how well-argued either section is on its own.

### 3. Constraint-tracking — promises made, then dropped

Long artifacts open with constraints — stated requirements, invariants, scope boundaries, non-goals — and then lose them. Extract the constraints declared early (preamble, goals, requirements sections) and check each one survives through the sections that should honor it:

- A stated requirement ("all mutations must be auditable") that a later section's design violates without acknowledgment.
- A non-goal ("we are explicitly not handling refunds in v1") that a later section quietly implements anyway, or an in-scope item that no section ever addresses.
- An invariant asserted up front ("credit balance is never negative") that a later failure-path allows to break.

This is *not* the same as contradiction detection: a dropped constraint isn't two sections disagreeing, it's the document promising something globally and then no section delivering it. List each dropped or violated constraint with the declaring site and where it should have been honored.

### 4. Unverified-dependency sweep — document-wide

This is the document-global version of `calibrate-critique` §9. Per-section, that skill flags dependencies local to each section. Here, collect them across the whole artifact and dedupe — the same unverified assumption ("PR #N handles refunds") often recurs in three sections, and the right output is one flag covering all three sites, not three scattered ones.

The job remains: **surface, don't verify.** Each entry names the claim the artifact rests on, every section that depends on it, and the honest basis (not confirmed here, not cited there):

> "§4, §6, and §9 all assume PR #N refunds correctly. Unverified — confirm once; if wrong, three sections are affected."

If confirming a dependency is itself an action you want taken before the artifact is relied on, the *action* goes in the merged ask-list (pass 5); the dependency itself stays in the flag list.

### 5. Merged ask-list — one priority-ordered set

Per-section reviews each produce their own "what I'm asking you to change" list (per `calibrate-critique` §10). Merging them naively yields a flat pile where a typo fix sits next to a load-bearing architectural ask. Instead:

- **Deduplicate** — the same ask raised in three sections is one ask.
- **Promote document-global findings** — contradictions, dropped constraints, and confirm-before-relying dependencies usually outrank section-local asks, because they invalidate multiple sections at once.
- **Order by blast radius, then severity** — what breaks the most if unaddressed, first.

Close with the same two-list structure `calibrate-critique` uses, but at document scale:

- **What I'm flagging (document-wide)** — contradictions noted, dependencies to confirm, dropped constraints, sections left un-reviewed. No action strictly required, but the reader now sees them.
- **What I'm asking you to change** — the merged, deduplicated, priority-ordered action set.

## Self-check before sending

- **No section inventory.** If the output doesn't list every section and account for each, the coverage gate was skipped — and a dense section was probably missed. This is the single most important check.
- **Silent skip.** A section the artifact contains that appears nowhere in the review. Either review it or flag it as un-reviewed, but it must appear.
- **Per-section calibration re-litigated here.** If this pass is re-arguing the merits of individual claims, it's doing `calibrate-critique`'s job and not its own. Stay on the cross-cutting work.
- **Contradictions stated as one-sided defects.** A contradiction is a conflict between two sites; name both, don't just criticize one.
- **Dependencies scattered, not deduped.** The same unverified assumption flagged separately in each section instead of once across all affected sites.
- **Flat ask-list.** Asks merged without dedup or priority, so architectural and trivial sit at the same level.
- **Constraint-tracking absent.** No evidence the early requirements/non-goals were carried forward and checked against later sections.

If any appear, rewrite before sending.

## What this is NOT

This is not a replacement for per-section review — run `calibrate-critique` per section (in parallel across sections or models if your harness supports it), then this once over the whole. Nor is it a verification pass: like `calibrate-critique` §9, it surfaces unconfirmed dependencies but does not go confirm them. And it is not license to flag a contradiction you're unsure about as a definite defect — calibrate it. The value of this skill is *breadth and coherence*: seeing the whole when the per-section passes could only see the parts.
