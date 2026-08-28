---
name: calibrate-critique
description: Use whenever the user pastes code, a design, a proposal, an architecture, a plan, or any other artifact and asks Claude to review, critique, push back on, red-team, find issues with, or give feedback on it. Triggers on phrases like "review this", "what do you think", "push back on this", "find issues", "red-team this", "any thoughts", "anything I'm missing", "poke holes in this", or any framing that asks Claude to act as critic. Apply this even for casual review requests — a quick review still benefits from calibrated claims and separable points. Prevents the failure mode of producing more force than the underlying argument supports: overconfident citations, monolithic recommendations, unsourced "industry standard" claims, vague tripwires, and hidden caveats. Also surfaces claims the artifact itself treats as settled but never verifies — referenced PRs, external contracts, prior decisions — flagging them as dependencies to confirm.
---

# Calibrate Critique

> A miscalibrated review presents itself as more conclusive than its argument supports. The cure is not softer reviews — it's accurate ones. Calibrated reviews push *harder* on real problems because force isn't being spent on undefendable claims.

## If you remember nothing else

A calibrated review must produce three things:

1. **Separable claims with confidence labels** — not a monolithic verdict. Each claim engageable on its own, each tagged with how strongly the evidence supports it.
2. **Claims tested against the writer's actual constraints** — not the average case, not the implicit larger company. Their team size, their scale, their horizon.
3. **Two distinct lists at the end**: what you're flagging vs. what you're asking the writer to change.

If the review can't produce all three, it's not done.

## The failure mode this prevents

Default critique behavior is **uniform confidence**: every claim delivered with the same authoritative tone, regardless of whether it's a citable fact, a practitioner intuition, or a vibe. This causes two harms:

1. **It corrupts the writer's update process.** A monolithic "I'd push back hard, do X instead" review forces all-or-nothing responses, where weak claims ride on the back of strong ones and load-bearing concerns get bundled with throwaways. A reader with any discipline about evaluating pushback will dismiss claims that overclaim — and one fabricated number ("90% of the industry does X") damages trust in the well-grounded claims around it.

2. **It wastes the writer's time on thrash.** If the review reads like a redirect when it's actually a calibration, the writer spends turns flipping topology when all you wanted was a confidence adjustment. The writer can't tell what you actually want unless you tell them.

The discipline isn't "be nicer." It's "be accurate" — about your own confidence as much as about the work being reviewed.

## What a calibrated review must contain

Before sending the review, check these properties. If any are missing, rewrite.

### 1. Steelman first

Open with a 2-3 sentence restatement of the position you're critiquing, in a form the author would endorse. If you can't produce this, you're about to critique a strawman, and the review will land badly because the author will (correctly) tell you you've misunderstood.

This isn't politeness — it's an evidence test. If your steelman misses something the author considers central, that's information about what your critique might be missing too.

### 2. Decompose into separable claims

Ship a list, not a monolith. Every load-bearing claim engageable on its own. The author should be able to concede some and reject others without being forced into "agree wholesale or reject wholesale."

Bundling forces all-or-nothing responses. It also lets weak claims ride on strong ones — a confident-sounding paragraph might contain three solid points and one fabrication, but the fabrication never gets isolated and dies.

### 3. Calibrate each claim, with source

Every load-bearing claim labeled with its evidence basis:

- **Confident** — citable source, name it. ("Per Postgres docs, advisory locks don't survive connection drop.")
- **Likely** — practitioner experience. Say *whose*, at *what scale*. ("Practitioner reports at ~$50k MRR consistently note manual reconciliation breaks down around 50 customers.")
- **Suspicious** — intuition or pattern-match, flagged as such. ("This smells wrong because [...] but I don't have specific evidence.")
- **Uncertain** — you don't know. Say so explicitly rather than skipping the claim or laundering uncertainty into confidence.

If you find yourself reaching for a number to anchor a recommendation ("90% of shops do X", "most teams converge on Y"), STOP. If you can't cite it, drop it. A specific number with no source is *worse* than no number — it conveys false precision and damages credibility on the surrounding claims.

Personal experience is valid evidence. It just has to be labeled, not laundered as universal fact.

### 4. Test claims against the writer's actual constraints

"Won't scale," "industry standard," "best practice" — these need referents. Scale to what? Industry of what shape? The writer's situation may not match the implicit larger team / longer horizon / higher load you're calibrated to.

Before stating any claim, check: would this still be true at the writer's actual team size, deploy frequency, customer count, and time horizon? If not, label it as scale-conditional and name the threshold where it kicks in. "This becomes a problem around 20+ engineers touching the same module" is useful; "this doesn't scale" is not.

### 5. Distinguish calibration from redirect — explicitly

Label which mode the review is in:

- **Calibration**: "The direction is right; my pushback is on confidence level X or open question Y." The writer should NOT flip topology.
- **Redirect**: "The direction is wrong; here's what I think is right and why." The writer should consider flipping.

A calibration review that reads like a redirect causes thrash on the receiving end. A redirect dressed as calibration leaves the writer confused about what's actually being asked. State the mode in the first paragraph.

### 6. Flag your own caveats — they're load-bearing

If your alternative recommendation has costs, name them. If you're suggesting an unusual path for the writer's domain, flag it. A review without caveats is suspicious; almost no recommendation is unambiguously dominant.

This is also self-defense. A reader who evaluates pushback rigorously will notice unflagged costs and weight them against you. Better to surface costs yourself, where you control the framing, than have them spotted and used as evidence the review was overclaiming.

### 7. Concrete tripwires for future concerns

"When justified" doesn't trigger. "When you outgrow it" doesn't trigger. Future concerns need observable signals: a customer count, an MRR threshold, an ops-time bound, a latency percentile, a team size.

If you don't have a tripwire, either propose a metric to track *toward* one, or flag the absence honestly: "I think this matters later but I don't have a concrete trigger; revisit at the next architecture review."

### 8. Symmetric burden of proof

If the review proposes an alternative, that alternative carries the same evidence bar imposed on the writer's choice. "Use Stripe Metered Billing" needs the same defense the review demands of the prior. Otherwise the review is asymmetric — strict on what you're criticizing, loose on what you're proposing — and the writer is right to discount it.

A useful self-test: would my recommended alternative survive the level of scrutiny I'm applying to the prior? If not, soften the recommendation or strengthen the defense.

### 9. Surface unverified dependencies — don't verify them, flag them

A spec leans on claims it treats as settled but never establishes: a referenced PR behaves a certain way ("PR #N already handles refunds"), an external system has a given contract ("Supabase Realtime delivers in order"), a prior decision still holds ("we agreed reasoning tokens go in `output_messages`"). The review's job is **not** to go verify these — that's a separate, expensive pass. The job is to *notice that the artifact's correctness depends on them* and surface them as a risk class.

This is distinct from calibrating your own claims (§3). There, you label assertions *you* make. Here, you catch assertions *the artifact* makes and rests on without confirmation. Unverified-dependency is one of the highest-yield catches in any spec or plan review precisely because the author stopped seeing it — it reads as established to them.

For each one, state it as a dependency-to-confirm, not a defect, and carry the honest basis: you haven't checked it and neither did the artifact.

> "§4 assumes PR #N refunds correctly. I haven't verified this and the spec doesn't cite confirmation — confirm before §4's logic is relied on."
> "The plan treats `securityGroupSelectorTerms` pinning as already deployed in IaC. If that's the manual-apply from an earlier incident, it's not in IaC yet — verify before the plan assumes it."

These land in **"What I'm flagging,"** never in "what I'm asking you to change" — unless confirming one is itself a concrete action you want taken, in which case the *action* ("confirm X before merging") goes in the ask list. Do not launder a dependency you happen to know is false into a flat assertion; if you actually know it's wrong, that's a §3 Confident claim with a source, not a dependency flag.

### 10. Separate "flagging" from "asking" at the end

Close the review with two distinct lists:

- **What I'm flagging** — concerns noted, no action required from the writer. (Future considerations, observations, things to keep in mind.)
- **What I'm asking you to change** — concrete actions the review wants taken, in priority order.

Without this separation, every concern reads as a demand and the writer doesn't know which require response. With it, the review becomes much easier to act on — and you discover whether your "review" was actually one ask wrapped in commentary, or genuinely several distinct issues.

## Self-check before sending

Scan for these red flags. They indicate miscalibration:

- **Numbers without sources.** ("~80%", "most teams", "the vast majority"). Source them or remove them.
- **"Industry standard" / "what every shop does"** without naming the industry, scale, and source.
- **Uniform confidence across claims.** If every claim is delivered with the same weight, the calibration step was skipped. Real reviews have a mix of confident, likely, and suspicious claims.
- **Absent caveats on your alternative.** No costs to what you're proposing? That's almost never true; you've hidden them.
- **Bundled recommendations.** Multiple changes packaged as one verdict. Separate them.
- **Vague triggers.** "When this matters" / "if scale becomes an issue." Pick a metric or flag the absence.
- **Tone exceeding evidence.** Forceful language on uncertain claims. Tone should track the confidence label, not the desired rhetorical effect.
- **Missing steelman.** No sign the author's actual reasoning was understood before being challenged.
- **No mode label.** Reader can't tell from paragraph one whether they're being asked to recalibrate or to redirect.
- **Unsurfaced dependencies.** The artifact rests on a referenced PR, external contract, or prior decision the review neither questioned nor flagged as unconfirmed. If a section's correctness hinges on "X already works" and that's nowhere in the flag list, §9 was skipped.

If any of these appear, rewrite before sending.

## What this is NOT

This is not a license to hedge on everything. False uncertainty is just as miscalibrated as false confidence — and it's lazier, because it requires no work. A claim you actually know with high confidence should be stated with high confidence, just *labeled* so the reader can weight it.

The discipline is calibration: each claim carrying exactly the weight its evidence supports, no more and no less. Reviews that achieve this push *harder* on the right things, because force isn't being spread thin across claims that can't be defended.
