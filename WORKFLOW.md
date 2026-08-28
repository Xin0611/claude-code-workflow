# The workflow

Everything below is a skill invocation. The text of every skill named here is in this
repository: mine under `skills/`, the plugin ones under `vendored/`. Current as of
2026-08-28.

## 0. Three premises

**Skills are the unit of process.** Some skills I type; most Claude invokes on its own,
because the `using-superpowers` meta-skill requires it to check for an applicable skill
before doing anything — including before asking a clarifying question.

**Two sessions, two roles.** The session that wrote the code cannot review it without the
writer's bias, so review always happens in a second session with an empty context. The
two never share state; text moves between them by pasting.

**A claim is not a result.** `counterfactual-before-claim` is appended to nearly every
prompt. It requires each factual statement in a reply to ship with evidence that could
have contradicted it: revert the fix and watch the test fail, or show what a command's
output permits and what ruled the rest out.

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

## 2. The loops

### 2.1 Feature work — builder session

1. **`brainstorming`.** Claude invokes it as soon as the request is creative work.
   Questions come one at a time; the output is a design document, reviewed in-thread
   before anything else happens. Each question marks a recommended option with the
   reason it fits *this* case.
2. **`writing-plans`.** A plan with one task per independently testable unit, naming the
   files and the tests. Tests are written before implementation, always.
3. **The plan-review gate.** I read the committed plan before any code is written.
   "Plan first, then execute" is sequencing, not standing permission to skip the read.
   Claude hands over the file paths and waits.
4. **Execution.** `subagent-driven-development` by default. Each task gets a fresh
   implementer subagent that runs `test-driven-development`, then a spec-compliance
   reviewer, then a code-quality reviewer. Execution is continuous: no "should I
   continue?" between tasks, reports at phase boundaries, and the only reasons to stop
   are a blocker Claude cannot resolve or an action that is genuinely irreversible.
   `executing-plans` is the inline alternative when subagents are the wrong tool.
5. **`verification-before-completion`** before any "done", and
   `counterfactual-before-claim` on every claim in the report.
6. **`finishing-a-development-branch`.** Merge, PR, or keep — decided explicitly.

Feature work lives in a worktree (`using-git-worktrees`); a non-`main` branch *means* a
worktree, and the main checkout never switches branches.

### 2.2 A bug or an unexpected result

`systematic-debugging` first — reproduce it, find the root cause, only then fix. The
fix is proven with a Mode A counterfactual: revert it and watch the test fail, restore it
and watch it pass. "Pre-existing" is a claim too — it needs the same check run against
the untouched base. If the fix is more than a few lines, it goes through §2.1 from
step 2.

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
contracts — not for bug-finding.

### 2.4 Design-document review

The same loop for specs and plans:

- Reviewer session: `/calibrate-critique /synthesize-review <pasted section>` — long
  documents go section by section, then one synthesis pass across all section reviews
  for coverage, contradictions and dropped constraints.
- Author session: `/evaluate-pushback /counterfactual-before-claim <pasted review>`.
- When the reviews converge, the plan is executed (§2.1 step 4). The round-ending
  proposal is "execute", never "open a PR with the documents".

### 2.5 Production changes

Any mutation of production infrastructure — Terraform, Helm, kubectl, cloud CLI writes,
workflow dispatches — goes through `careful-prod-changes`. Before Claude *proposes* one,
`verify-preconditions` makes it write out the preconditions the operation depends on and
prove each with a read-only check, so the proposal arrives verified. When a design
decision is about to be locked, `verify-before-recommending` makes Claude check the
fact the decision turns on first. The irreversible step itself is run by me.

## 3. Chaining skills in one prompt

A prompt that starts with several `/skill` tokens loads each of them, in that order,
before Claude reads the rest of the prompt. The chains this workflow uses:

| Prompt | Session | Loads |
|---|---|---|
| `/evaluate-pushback /counterfactual-before-claim <paste>` | author / builder | evaluate on merit, then verify every claim in the reply |
| `/superpowers:receiving-code-review /evaluate-pushback /counterfactual-before-claim <paste>` | builder | the code-review variant of the above |
| `/superpowers:requesting-code-review /pr-review-toolkit:review-pr review pr <N>` | reviewer | request framing, then the six-agent review |
| `/calibrate-critique /synthesize-review <paste>` | reviewer | per-section calibration, then the whole-document pass |
| `/superpowers:systematic-debugging /counterfactual-before-claim <symptom>` | builder | root cause first, then a proven fix |

Append `/counterfactual-before-claim` to any prompt whose answer you will act on.

## 4. Setup

1. Install `superpowers` and `pr-review-toolkit` from the marketplace.
2. Copy `skills/*` to `~/.claude/skills/`.
3. Keep two terminals: one session that builds, one that reviews. Never review in the
   builder.
4. Prefix every pasted review with the chain from §3.
