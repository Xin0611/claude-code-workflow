# The workflow

Reconstructed 2026-08-28 from local Claude Code history: `~/.claude/history.jsonl`
(every prompt typed since 2026-02-10, 9,423 of them) and the retained session
transcripts (68 sessions, both sides of the conversation, roughly the last 30 days).
Section 4 explains the measurement; everything before it describes the steady state
of June–August 2026.

## 0. Three premises

**Skills are the unit of process.** Every step below is a skill invocation. Some I
type; most Claude invokes on its own, because the `using-superpowers` meta-skill
requires it to check for an applicable skill before doing anything — including before
asking a clarifying question.

**Two sessions, two roles.** The session that wrote the code cannot review it without
the writer's bias, so review always happens in a second session with an empty context.
The two never share state; text moves between them by pasting. This is the single
most visible feature of the history: consecutive workflow commands are overwhelmingly
in *different* sessions (§4).

**A claim is not a result.** `/counterfactual-before-claim` is appended to nearly every
prompt — 363 times in six months. It requires each factual statement in a reply to ship
with evidence that could have contradicted it: revert the fix and watch the test fail,
or show what a command's output permits and what ruled the rest out.

## 1. The skill set

| Skill | Where | What it enforces | Invoked by |
|---|---|---|---|
| `counterfactual-before-claim` | `skills/` | Every claim ships with a discriminating check (Mode A: what the code does; Mode B: what is) | both |
| `evaluate-pushback` | `skills/` | Review feedback is weighed on merit, point by point — no capitulating to whoever pushed back last | me, with a pasted review |
| `calibrate-critique` | `skills/` | A review's force matches its evidence; points are separable; unverified dependencies are named | me, in the reviewer session; review subagents |
| `synthesize-review` | `skills/` | Whole-document review: coverage gate, cross-section contradictions, constraints dropped between sections, one priority-ordered merge | me, in the reviewer session |
| `careful-prod-changes` | `skills/` | Gate on any mutation of production infrastructure | Claude |
| `verify-preconditions` | `skills/` | Before proposing an infra operation, prove its preconditions with read-only checks, shown inline | Claude |
| `verify-before-recommending` | `skills/` | Before "locking" a design decision, verify the assumption it rests on | Claude |
| `using-superpowers` | `vendored/superpowers` | Check for a skill before any action | Claude, every session |
| `brainstorming` | superpowers | Explore intent and design before building; produce a design doc | Claude |
| `writing-plans` | superpowers | Turn the design into a task-by-task plan with exact files and tests | Claude |
| `subagent-driven-development` | superpowers | Execute the plan with a fresh subagent per task, each followed by a spec review and a code-quality review | Claude (occasionally typed to kick off) |
| `executing-plans` | superpowers | Inline execution with checkpoints — the fallback when subagents are the wrong tool | Claude |
| `using-git-worktrees` | superpowers | Feature work happens in an isolated worktree | Claude |
| `test-driven-development` | superpowers | Red → green → refactor; tests never edited to pass | implementer subagents |
| `systematic-debugging` | superpowers | Reproduce, find the root cause, then fix — never the reverse | Claude |
| `verification-before-completion` | superpowers | Run the verification and read its output before claiming done | Claude |
| `requesting-code-review` | superpowers | Ask for review with the context a reviewer needs | me, reviewer session |
| `receiving-code-review` | superpowers | Treat feedback with technical rigour, not performative agreement | me, builder session |
| `finishing-a-development-branch` | superpowers | Decide how the finished branch integrates | Claude |
| `writing-skills` | superpowers | How the skills in `skills/` were written and tested | Claude, when authoring a skill |
| `review-pr` + six agents | `vendored/pr-review-toolkit` | The code review itself: code-reviewer, silent-failure-hunter, pr-test-analyzer, comment-analyzer, type-design-analyzer, code-simplifier | reviewer session |

Older phases used other skills (a pair of feature-parity auditing skills in April 2026,
for instance); they are not part of the current loop and are not included.

## 2. The loops

### 2.1 Feature work — builder session

1. **`brainstorming`.** Claude invokes it as soon as the request is creative work.
   Questions come one at a time; the output is a design document, reviewed in-thread
   before anything else happens. Reference material is consulted per decision, and each
   question marks a recommended option with the reason it fits *this* case.
2. **`writing-plans`.** A plan with one task per independently testable unit, naming the
   files and the tests. Tests are written before implementation, always.
3. **The plan-review gate.** I read the committed plan before any code is written.
   "Plan first, then execute" is sequencing, not standing permission to skip the read.
   Claude hands over the file paths and waits.
4. **Execution.** `subagent-driven-development` by default — it was chosen over
   `executing-plans` 16 to 6 in the last month. Each task gets a fresh implementer
   subagent that runs `test-driven-development`, then a spec-compliance reviewer, then
   a code-quality reviewer. Execution is continuous: no "should I continue?" between
   tasks, reports at phase boundaries, and the only reasons to stop are a blocker Claude
   cannot resolve or an action that is genuinely irreversible.
5. **`verification-before-completion`** before any "done", and
   `counterfactual-before-claim` on every claim in the report.
6. **`finishing-a-development-branch`.** Merge, PR, or keep — decided explicitly.

Feature work lives in a worktree (`using-git-worktrees`); a non-`main` branch *means* a
worktree, and the main checkout never switches branches.

### 2.2 A bug or an unexpected result

`systematic-debugging` first — reproduce it, find the root cause, only then fix. The
fix is proven with a Mode A counterfactual: revert it and watch the test fail, restore it
and watch it pass. If the fix is more than a few lines, it goes through §2.1 from step 2.
The most common skill-to-skill transition in the transcripts is
`systematic-debugging → counterfactual-before-claim`.

### 2.3 Code review — the ping-pong

**Reviewer session** (new session, empty context):

```
/superpowers:requesting-code-review /pr-review-toolkit:review-pr review pr <N>
```

- The review runs in its own worktree, never on the builder's checkout — a review
  subagent that checks out a branch in the builder's working tree destroys in-progress
  work. Cleanup of that worktree is my call, not Claude's.
- The six review agents run; findings are calibrated (`calibrate-critique`) and posted.
- Then the reviewer **stops**. It does not propose execution, does not start fixing.
  Review is critique.

**Builder session:**

```
/superpowers:receiving-code-review /evaluate-pushback /counterfactual-before-claim
<pasted findings>
```

- Each finding is evaluated on merit before it is accepted *or* rejected — the
  reviewer's claims get verified too, and especially when they sound authoritative.
- Fixes are made as code, not described in prose; the reply to each point cites the
  commit.
- Push, then back to the reviewer session for the next round.

Rounds repeat until the reviewer's verdict is "ready to merge". Only then does a human
reviewer get involved, for judgment calls — architecture, product, cross-team
contracts — not for bug-finding. The pattern is visible in the history: 88 prompts open
with the reviewer chain, 172 with `/evaluate-pushback /counterfactual-before-claim`,
and 97% of `/evaluate-pushback` prompts carry pasted text.

### 2.4 Design-document review

The same loop for specs and plans:

- Reviewer session: `/calibrate-critique /synthesize-review <pasted section>` — long
  documents go section by section, then one synthesis pass across all section reviews
  for coverage, contradictions and dropped constraints.
- Author session: `/evaluate-pushback /counterfactual-before-claim <pasted review>`.
- When the reviews converge, the plan is executed (§2.1 step 4). The round-ending
  proposal is "execute", never "open a PR with the documents" — a PR of design artifacts
  and no code is rarely the actual need.

### 2.5 Production changes

Any mutation of production infrastructure — Terraform, Helm, kubectl, cloud CLI writes,
workflow dispatches — goes through `careful-prod-changes`. Before Claude *proposes* one,
`verify-preconditions` makes it write out the preconditions the operation depends on and
prove each with a read-only check, so the proposal arrives verified. Infrastructure
changes land in IaC first; the imperative "fix now, codify later" is refused. The
irreversible step itself is run by me.

### 2.6 Large verifications

When a batch of fixes is claimed, the verification runs as a multi-agent workflow: one
agent per claim, adversarial ("try to show this is *not* fixed"), against the live
system, with each finding re-verified by a separate agent before it is reported.

## 3. Operating rules

Each of these exists because its absence cost something. They are stored as Claude's
persistent memory and apply across sessions.

1. **Read the plan before execution.** Writing the plan and starting to execute in one
   turn skips the only review the plan gets.
2. **The AFK test.** Before pausing to ask, weigh the cost of a pause during hours away
   against the cost of continuing and being wrong. Continuing and being wrong is
   recoverable in minutes; pausing wastes the hours. Default: continue. Exception:
   irreversible actions.
3. **The reviewer critiques, then stops.**
4. **One worktree per review**, and the human decides when it is removed.
5. **A check is a claim.** A command run mid-task to confirm something is a claim about
   the world and gets the same evidence block as an answer.
6. **Verify against the surface the symptom came from.** A green test is not a fixed
   page; a fixed endpoint is not a fixed button.
7. **"Pre-existing" requires a counterfactual.** Run the same check on the untouched
   base before blaming prior state.
8. **Dispatching a subagent is a decision.** Pick the model tier and the agent type
   deliberately, per task; the smallest models are excluded from judgment work.
9. **Decide, record, proceed.** Do not stop on a non-wall; hard-stop only for
   destructive or irreversible actions.
10. **Data before the question.** Send the evidence as a plain message first; the
    question widget carries only the question. Mark a recommended option and say why
    it fits this case, not in general.
11. **Scripts longer than three lines go in a file**, not in an inline shell string.
12. **Explain the system before asking for a decision** — the constraint chain and the
    trade-off, then the choice.

## 4. How this was measured

Two sources on the local machine, with different reach:

| Source | Holds | Reach |
|---|---|---|
| `~/.claude/history.jsonl` | every prompt typed: text, pasted content, project, session, timestamp — no assistant side | 2026-02-10 → today, never pruned |
| `~/.claude/projects/<project>/<session>.jsonl` | both sides, every tool call, subagent transcripts under `<session>/subagents/` | pruned after 30 days by file mtime (a long-lived session keeps older records) |

Two facts about the transcript format make the analysis possible. A prompt that starts
with several `/skill` tokens is expanded into one `<command-name>` record *per token*,
in order — a chain is N skill loads, not one command with arguments. And each skill
Claude invokes on its own is a `Skill` tool call, greppable as
`"name":"Skill","input":{"skill":"…"}`. The two scripts in `tools/` do exactly that.

What the history shows (all figures 2026-02-10 → 2026-08-28 unless stated):

- 1,555 prompts begin with a slash command; 537 of them are chains of two or more.
  Top chains: `/evaluate-pushback /counterfactual-before-claim` 172;
  `/superpowers:requesting-code-review /pr-review-toolkit:review-pr` 88;
  `/calibrate-critique /synthesize-review` 68;
  `/superpowers:receiving-code-review /evaluate-pushback /counterfactual-before-claim` 49.
- Pasted content accompanies 97% of `/evaluate-pushback` prompts, 91% of
  `/superpowers:receiving-code-review`, 84% of `/calibrate-critique` — and 7% of
  `/superpowers:brainstorming`.
- Consecutive workflow commands are cross-session: `/calibrate-critique →
  /evaluate-pushback` 114 times, the reverse 92, `requesting-code-review →
  receiving-code-review` 40. The only frequent same-session transitions are
  `requesting-code-review → systematic-debugging` and `systematic-debugging →
  brainstorming`, 10 each.
- In the last 30 days Claude invoked `writing-plans` 20 times, `brainstorming` 18,
  `subagent-driven-development` 16, `systematic-debugging` 12 and
  `finishing-a-development-branch` 8, against 9, 4 and 4 typed invocations of the first,
  third and fourth. The build and debug skills are auto-invoked; the review skills are
  typed, because they carry a paste.
- Inside subagents: `calibrate-critique` 15 invocations (review agents),
  `test-driven-development` 5 (implementers).

How it evolved (prompts per month containing the command):

| command | Mar | Apr | May | Jun | Jul | Aug |
|---|---|---|---|---|---|---|
| `/superpowers:systematic-debugging` | 0 | 69 | 21 | 18 | 1 | 2 |
| `/superpowers:brainstorming` | 5 | 34 | 5 | 8 | 0 | 3 |
| `/superpowers:requesting-code-review` | 2 | 24 | 84 | 70 | 27 | 19 |
| `/evaluate-pushback` | – | – | 54 | 114 | 68 | 103 |
| `/counterfactual-before-claim` | – | – | 30 | 135 | 70 | 128 |
| `/calibrate-critique` | – | – | 31 | 65 | 40 | 52 |
| `/synthesize-review` | – | – | – | 34 | 41 | 45 |

Three eras: March–April, the stock superpowers loop, typed by hand; May, the three
review-discipline skills (`evaluate-pushback`, `calibrate-critique`,
`counterfactual-before-claim`) written and the ping-pong established; June onward,
`synthesize-review` and `verify-preconditions` added and the typed build/debug commands
fading as Claude invokes them itself. Session volume was not flat over the period, so
the decline in typed `systematic-debugging` is partly auto-invocation and partly less
new work in July — the two are not separable from this data.

## 5. Adopting it

1. Install `superpowers` and `pr-review-toolkit` from the marketplace.
2. Copy `skills/*` to `~/.claude/skills/`.
3. Keep two terminals: one session that builds, one that reviews. Never review in the
   builder.
4. Prefix every pasted review with the chain from §2.3 or §2.4, and end every prompt
   that expects a factual answer with `/counterfactual-before-claim`.
5. After a month, run `tools/measure-skill-usage.py` and see whether the loop you think
   you run is the one you run.
