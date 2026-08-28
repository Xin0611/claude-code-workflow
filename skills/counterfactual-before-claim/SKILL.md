---
name: counterfactual-before-claim
description: Use before writing any factual claim into a test docstring, commit body, PR body, review reply, issue comment, tracker entry, or status report. Covers claims about what code DOES ("this test pins branch X", "this fix catches case Y", "symmetric with Z") and equally claims about what IS — file and match counts, "N commits behind", "X is present/absent", "nothing found", scope figures, "the other repo handles it". Applies especially when the number or detail is scaffolding for a larger point rather than the thing being asked, and when a grep, find, or log returned output you are about to describe. Apply when writing fresh claims, not only when pushed back on.
---

# Counterfactual Before Claim

> *"each round catches the previous round's class AND introduces a new instance of the same general class … the meta-test 'does this test exercise the branch its docstring claims?' remains the recurring slip."* — a reviewer naming the pattern this skill exists to prevent

## If you remember nothing else

**Every factual claim ships inside a tagged block with a required shape. Two
shapes, and which one you need depends on the claim:**

```
⟦CBC · Mode A⟧  what the code DOES          ⟦CBC · Mode B⟧  what IS
harness:  the exact invocation, verbatim     evidence:   the exact command + output
red:      the case that MUST fail  → seen    permits:    ≥2 readings that output allows
green:    the case that MUST pass  → seen    ruled out:  the command that killed the rest
varied:   the ONE thing red/green differ in
```

**A Mode A block with no `red:` line, or a Mode B block with one `permits`
entry, is not a verification.** Those two are the load-bearing slots: without
them the block records that you ran *something*, not that it could have
contradicted you.

**And a check is a claim.** The commonest failure is not a badly shaped block —
it is no block, because the check was for yourself rather than an answer to
someone. If a command's output will change what you do or say next, it ships
with a block.

If you skip this, the failure cascades: each review round catches the unchecked
claim and asks for the next round.

## Label every block this skill produces

**Every verification block MUST open with a `⟦CBC⟧` tag naming the mode and the subject:**

```
⟦CBC · Mode B⟧ are the production pins still at rc2?
evidence:  …
permits:   …
ruled out: …
```

```
⟦CBC · Mode A⟧ does this test fail when the fix is reverted?
harness:   pytest tests/test_x.py::test_y — the shipped test, unmodified
red:       fix reverted   →  FAILED (AssertionError: …)     ← REQUIRED
green:     fix restored   →  PASSED
varied:    presence of the fix
```

**REQUIRED — a Mode A block ships with all four lines, or it is not a
verification.** `red:` is the load-bearing one: it is the run you expected to
fail, and observed failing. **A block with no `red:` line has not discriminated
anything** — the same way one entry in Mode B's `permits` means you did not
look for a second.

| slot | what goes in it | what it catches |
|---|---|---|
| `harness:` | **the exact invocation, pasted verbatim** — command, file, and where it ran | a test that exercises something other than the thing you ship. Paste rather than describe: "how it differs" presumes you already know it differs, and the subshell failure below was precisely *not knowing*. A verbatim line makes a wrong shell or a wrong file visible to a reader who does |
| `red:` | the input or condition that MUST break it, and what you observed | a check that cannot fail, and so proves nothing |
| `green:` | the input or condition that MUST work | a check that always fails |
| `varied:` | the ONE dimension `red` and `green` differ in | **this is what makes `red`'s failure attributable.** If the two arms differ in more than one thing, red may have failed for the wrong reason — a typo'd command, a different environment — and the block looks discriminating while proving nothing. Secondarily it surfaces arms that vary an axis the mechanism does not turn on |

The tag exists so a reader can scan a long response and see instantly which
statements were *verified* and which are ordinary prose. Without it, a verified
claim and an asserted one look identical on the page — and the whole value of
running the check is that the reader can tell them apart.

Two rules that make the tag mean something:

- **Never write `⟦CBC⟧` above a block you did not actually run.** The tag is a
  claim about your own process, and it is subject to this same skill. A tag on
  unverified work is the worst possible output of this file.
- **Do not tag ordinary prose.** If most of a response is tagged, the tag has
  stopped discriminating. Tag the claims that were checked; leave the rest plain
  and let it read as what it is.

When a response contains no `⟦CBC⟧` block at all, that is legitimate — but it
means every factual statement in it is unverified, and it should read that way.

### Why these four slots — five observed failures, all with this skill loaded

Not hypotheticals. Five claims shipped in one session **while this file was in
context**, each with a real command and real output, each non-discriminating:

| claim shipped | the check actually run | slot that catches it |
|---|---|---|
| "the snippet builds" | ran a *different command* than the one documented | `harness:` |
| "0 placeholders introduced" | globbed all 110 files — answered "how many exist" | (see *A check is a claim*) |
| "plan ≡ script, byte-identical" | extracted **two** fenced blocks, compared the concatenation | `red:` |
| "the SIGPIPE is a race" | ran in a **subshell**, where it does not reproduce | `harness:` |
| "the dedupe works" | put the marker at the **end** — the one position that cannot fail | `varied:` |

**Corrected 2026-08-04 against the session transcript.** An earlier draft of
this section said all five produced a tagged block. That was itself an
unverified claim, and it was wrong by a factor of five. Parsing the transcript:
28 blocks emitted across the session, and **only ONE of the five failures had
one** (the SIGPIPE claim). The other four were bash calls whose output was read
and reported as prose.

So the dominant failure is **not** a badly shaped block. It is **no block** —
and the pattern in the transcript is sharp: every one of the 28 blocks answers a
question someone asked, and all five failures were checks run on my own work
mid-task. **Self-directed checks do not get classified as claims.** That makes
*A check is a claim* the load-bearing rule and the slots the second line of
defence, not the reverse.

The slots are still a required shape rather than another anti-pattern bullet —
the file already learned once that a noun phrase in a list does not fire — but
set expectations at **reduction, not elimination**, and see the measurement note
below.

**Honest limits.** `varied:` makes the dedupe failure *visible*, not impossible:
that test did have two arms, which differed in report content while the
mechanism turned on marker position. Naming the axis is a prompt, not a proof.
And the placeholder miscount is not covered by any slot, because it was never
written up as a claim at all — see below.

## A check is a claim

A command you run mid-task to confirm something — "is it gone?", "did that
land?", "how many are left?" — is a claim about the world and gets a block.

This is the gap the shape rules cannot reach: scaffolding does not get checked
*because it is not the answer*. Two of the five failures above were exactly
this. If the output of a command is going to change what you do or say next, it
is load-bearing, and it ships with a block.

## Two claim types. The rest of this file only covers one of them.

**Classify before choosing a procedure.** The wrong procedure reads as "not applicable"
and the discipline silently does not run — which is how this skill sat loaded through six
failures in a single session without firing once.

| The claim is about… | Example | Procedure |
|---|---|---|
| what the code **does** | "this test pins the retry branch" | **Mode A** — revert, watch it fail. The rest of this file. |
| what **is** | "15k source files", "the checker is present", "8 docs reference it", "30 commits behind" | **Mode B** — below |

Mode A's procedure is undefined for "there are 15,000 source files." There is no fix to
revert. So the claim ships unchecked, and it *feels* exempt rather than skipped.

## Mode B — descriptive claims

A command answers one question. A claim often answers the neighbouring one. Every Mode B
failure has this shape: a real command ran, produced real output, and then a *different*
question got answered from it.

**REQUIRED — the claim ships with the tag and these three lines, or it does not ship:**

```
⟦CBC · Mode B⟧ <the question this block answers, in one line>
evidence:  <the exact command and its output>
permits:   <every reading that output is consistent with — at least two>
ruled out: <the command that eliminated the others>
```

The tag is not decoration. It is how a reader separates the checked statements
from the prose around them without re-running anything.

One entry in `permits` means you have not looked for a second. That is the failure itself,
not a shortcut past it.

**When `evidence:` comes from a multi-stage pipeline, the pipeline is part of the
claim.** Plant a difference and show the pipeline detecting it before trusting
its silence. A `sed | diff` that reports "identical" looks the same whether the
files match or the `sed` extracted the wrong thing — silence from a broken
extractor is indistinguishable from agreement. This is the rule the
"plan ≡ script, byte-identical" failure needed; it is a Mode B claim whose
*evidence* was broken, not a Mode A claim missing a red arm.

**This is an output-shape rule, not a remember-to-check rule** — deliberately. Under a
single question with no competing objective, agents check correctly (**9 of 9 — a nine-run
sample, which is suggestive and not a rate**). The
failures happen mid-task, in details volunteered to *support* a conclusion rather than
answer a question. Scaffolding does not get checked, because it is not the answer. A
required shape survives that; recall does not.

Cost is zero when you actually ran the command — you are pasting what you already have.
It only bites when you didn't, which is the case worth catching.

### The four that recur

| Evidence | It also permits | Rule out with |
|---|---|---|
| a fix commit is absent from history | the file never existed here at all | `ls <path>` |
| `find \| wc -l` returns a big number | the count is deps, build output, or cache | `find \| head`; exclude `.venv`/`__pycache__` |
| a grep returns N matches | N matches **of that spelling**; other spellings exist | list the distinct spellings in the corpus first |
| a log looks about that long | any adjacent number | `git rev-list --count` — eyeballing is not counting |

### Worked example — the one that motivated Mode B

```
evidence:  find pkg -name '*.py' | wc -l   →  15112
permits:   (a) 15,112 source files
           (b) a few source files plus a virtualenv of dependencies
ruled out: find pkg -name '*.py' -not -path '*/.venv/*' | wc -l   →   0
claim:     the tree contains ZERO source files; all 15,112 .py are venv deps
```

Shipped without the `permits` line, the claim was wrong by 15,112 — and it was
scaffolding for a larger argument, never the question being asked.

## The failure mode this prevents

LLMs (and humans) write tests that *pass* and then write docstrings asserting *what made them pass*. The two are not the same thing.

A test of "code raises InvalidKeyError" may pass because the test input triggers `ValueError` upstream of the algorithm check — and the test would pass even if the InvalidKeyError handler were removed. The docstring asserting "exercises the InvalidKeyError branch" is then false, but the test green-lights the claim anyway.

The same shape recurs in docstring claims about semantics: "this catches rolled-back writes" sounds defensible until you check MVCC visibility and discover rolled-back rows are invisible to any subsequent SELECT regardless of WHERE clause. The test passes; the claim is wrong.

**The claim layer is a SEPARATE verification surface from the test-passing layer.** Both need their own evidence.

## When the discipline applies

Apply this skill whenever about to write any of these claim shapes:

- **Test docstring claims**: "this pins branch X", "this catches failure case Y", "this exercises the Z guard"
- **Commit-body claims**: "this catches case W too", "this is symmetric with B", "this closes silent-failure path P"
- **PR-body mappings**: "issue I closed by commit C" (verify the test in C actually fails when C is reverted)
- **Review-reply confirmations**: "fixed" — verify the fix is what the reviewer asked for, not a sibling change that looks similar

Apply this when writing fresh claims, not just when pushed back on. The discipline catches the slip at write-time, not at review-time.

## When the discipline does NOT apply

- **Pure-implementation work with no behavioral claim.** "Add the function" doesn't need a counterfactual; "this function now handles case Z" does.
- **Typo fixes / cosmetic changes.** The commit body says what changed, not what it accomplishes behaviorally.
- **Describing existing behavior** (not claiming new properties). A doc update that says "the auth layer rejects empty tokens with 401" is verified by reading the code, not by a fix-revert counterfactual.

## The two verification layers

### Test-content layer — counterfactual on the test itself

Process:
1. Stash the fix (or revert it locally with `git stash`/`git checkout HEAD^ <file>`).
2. Run the test. Observe: does it fail?
3. If yes → the test genuinely exercises the fix. Restore the fix; the docstring claim holds.
4. If no → the test passes via a different path. Either rewrite the test to actually exercise the claimed branch, or rewrite the docstring to describe what the test really pins.

Example (round-4 C1 of PR #N):
```python
# Test feeds a truncated RSA-shaped PEM to trigger InvalidKeyError.
# Counterfactual reveals: the truncated PEM trips cryptography's
# load_pem_private_key with bare ValueError BEFORE PyJWT's algorithm
# check fires. The test passed via the pre-existing ValueError
# branch. Docstring claim "exercises PyJWTError" is false.
#
# Fix: generate a REAL RSA key inline; PyJWT then reaches the
# algorithm check and raises InvalidKeyError. Re-run counterfactual:
# narrow catch → test fails; widened catch → test passes.
```

### Docs-content layer — REPL-emulate the cited semantic

Process:
1. Identify the claim's cited mechanism (MVCC visibility, exception-class hierarchy, regex anchor behavior, transaction isolation, etc.).
2. REPL-emulate it. 5-line script. Don't trust the documentation you remember.
3. If the actual semantic matches the claim → the claim holds; include the REPL snippet in the commit body.
4. If not → rewrite the claim to match the actual mechanism (often: the code IS correct but provides a DIFFERENT property than the docstring asserts).

Example (round-5 I2 of PR #N):
```python
# Docstring: "the idempotency-key check catches rolled-back writes
# too" — defensible-sounding, never verified.
#
# REPL emulation:
#   >>> conn.execute("BEGIN; INSERT ... key='A' ...; ROLLBACK")
#   >>> conn.execute("SELECT COUNT(*) FROM ledger")
#   0
#   >>> conn.execute("SELECT * FROM ledger WHERE key='A'")
#   None
#
# Under MVCC, rolled-back rows are invisible to any subsequent
# SELECT regardless of WHERE clause. Neither row-count nor keyed
# lookup detects them. The genuine benefit of the keyed lookup is
# shared-state pollution immunity from concurrent test inserts —
# rewrite docstring to match.
```

## Red flags to scan for in your draft

Before sending, check the draft for these. They indicate the claim has not been verified.

- **"This catches X too"** without showing how X differs from the case the existing test already covered. The "too" implies an additional property; verify it.
- **"Symmetric with Y"** without a diff showing the two paths handle the same exceptions / inputs / outputs. The word "symmetric" almost always overclaims.
- **"Doubles as a parity check"** when only one of the two things being compared is imported. Importing X and comparing X to X is a self-comparison, not parity.
- **"Closes the silent-failure path"** without showing the new failure surface gets covered. Closing one shape and opening an adjacent one is the recurring shape.
- **A count you did not produce with a counting command.** Eyeballing a `git log` is not
  counting — `git rev-list --count` is. `find | wc -l` counts *files*, not *source* files;
  run `find | head` before you describe what they are. This flag existed in an earlier
  version of this file and still did not fire, because it was a noun phrase in a list
  rather than an instruction naming the substitute command.
- **A magnitude offered as scaffolding.** "There are ~15k files, so a teammate would…" —
  the number is not the point you are making, which is exactly why it goes unchecked.
  Supporting details need the same evidence as conclusions.
- **Exception-class references** ("PyJWT raises X") without a `type(exc).__name__` check.
- **Regex behavior assertions** ("rejects garbage") without REPL evidence on the specific garbage.

If any of these are in the draft, run the counterfactual. If you can't, soften.

## The output pattern

When the counterfactual passes, write the claim with the evidence inline:

```
fix(billing-auth): catch ValueError on malformed PEM

Empirically verified via REPL:
  >>> jwt.encode({...}, garbage_pem, 'ES256')
  ValueError: Could not deserialize key data...
  is PyJWTError: False  # ← the existing except chain didn't catch
  is InvalidKeyError: False

Added a `except ValueError` branch between KeyError and PyJWTError.
Counterfactual on the new test: narrow except chain → 500; widened
→ 401 (test passes).
```

The REPL output ANCHORS the claim. Reviewers can re-run the same 3 lines.

## Anti-patterns to avoid

- **"Should work" reasoning chains** without a check. Long paragraphs about how the code MUST behave because of the type system / framework contract / language semantic — without ever running the code. Five lines of REPL beats five paragraphs of reasoning.
- **Confirmation-bias verification** — running the case you know will pass. This
  line used to be the only guard against it, and it did not fire once in five
  failures. It is now the `red:` slot in the Mode A shape, because a required
  field in a template you are already filling in beats a bullet you are meant to
  remember. **Build the failing case first, watch it fail, then build the
  passing one.** If you cannot make your own check fail, the check is worthless.
- **Aspirational docstrings.** Writing what the test *should* pin, not what it does pin. If you're not sure, the test isn't done.

## The bottom line

**A test that passes is evidence that the code does *something*. The docstring is a separate claim about *what* the code does. Both need verification.**

Counterfactual evidence in the commit body is cheap insurance against the next review round. Skipping it is the recurring slip that turns 1 review round into 5.

## Measuring whether this works, and what to do if it doesn't

The slots have **no GREEN test**. They were designed against five known failures
by the agent that made them, so self-testing passes trivially. Expect
**reduction, not elimination**, and measure rather than assume:

- **Per session, count:** Mode A blocks whose `red:` reports a failure that was
  *actually observed*, and non-discriminating checks caught by a reviewer.
- **Ritual tripwire.** If reviewer catches do not fall over ~5 working sessions,
  **or any `red:` line ships describing an expected failure that was never run**,
  the shape has become ritual. Do not add a fifth slot — escalate.
- **A clean forward test is available and is not blocked by contamination.**
  Contamination blocks *self*-testing, not testing: an instance that has not read
  this file can author trap tasks from a one-line brief (a marker placed where it
  cannot fail, a subshell, an over-broad glob) and run a fresh agent against old
  skill vs new.

**Escalation: role separation.** The believer cannot de-bias their own
construction — that is the mechanism, and no slot removes it. The classical
answer is that someone who does not hold the belief builds the test. For claims
that gate shipping, have the reviewing instance author the `red:` arm, given the
claim and the artifact but **not** the construction reasoning. It costs latency
and tokens, so scope it to load-bearing claims; the slots stay the cheap default.

## Related skills

- `evaluate-pushback` — sibling discipline for the receive side: when feedback comes in, verify each claim before fixing OR rejecting.
- `receiving-code-review` — broader workflow for processing review feedback.
