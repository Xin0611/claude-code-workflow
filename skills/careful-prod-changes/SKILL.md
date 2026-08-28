---
name: careful-prod-changes
description: Use when about to mutate production infrastructure (Terraform apply, Helm upgrade, kubectl delete/cordon/apply, GH Actions workflow dispatch, AWS CLI write commands, bulk pod operations) — or when the user has expressed concern about being careful, said "be careful", "don't be sloppy", "verify before action", or referenced recurring failure patterns. Triggers on any destructive action against a shared cluster, prod account, or any environment that affects users.
---

# Careful Prod Changes

## The Iron Law

**NO DESTRUCTIVE PROD ACTION WITHOUT A PRE-FLIGHT GATE FIRST.**

Each action follows: **PRE-FLIGHT (read-only verify) → SCOPE STATEMENT → ACTION → POST-VERIFY.** If pre-flight shows unexpected state, **STOP** — do not smooth over.

## The four discipline pillars

### 1. Pre-flight gate verification

Before each destructive action, run a read-only command that proves current state matches the assumption you're about to act on. **Cite the expected output.** If actual ≠ expected, STOP.

```
Step N — <action description>

  Pre-flight: <read-only command>
  Expected:   <specific result>

  → if actual ≠ expected: STOP, report, do not proceed

  Action: <mutating command>

  Post-verify: <read-only command>
  Expected:    <specific result>
```

### 2. Self-stop on important commands

Each destructive prod action is a **separate gate** — don't chain. Pause before:

- `terraform apply`
- `helm upgrade --install`
- `kubectl delete` (single OR bulk)
- `kubectl cordon` / `drain` / `uncordon`
- `gh workflow run` (each one — approval for one workflow ≠ chained approval for the next)
- AWS CLI `create-*`, `delete-*`, `modify-*`, `update-*`, `put-*`
- Any bulk operation on >3 prod resources
- `git push` (especially to main; per-branch authorization)
- **`git push` to a feature branch** — before pushing new commits to a branch that already exists on origin, verify the corresponding PR is still open with `gh pr view <N> --json state`. If PR is `MERGED` or `CLOSED`, **STOP** — pushing to a closed-PR branch creates orphan commits that never reach main and produce real drift between live state and code (especially dangerous when those commits drove a `terraform apply`).

### 3. Self-suspect: verification incomplete?

Before claiming "X is verified" or "Y will work", ask:

- Did I check this against the **actual surface** (live state, source code, AWS API), or am I citing my mental model?
- Did I claim "**all N**" but only sample-checked K<N?
- Has the **state changed since I last queried it**?
- Does the user's word "be careful" suggest I'm about to act on a thin verification?
- Am I conflating "I read it in memory" with "I just verified it"?

### 4. Engage orphan facts

When a number or behavior doesn't fit the model, **STOP** — don't bridge with assumptions:

- "4/27 attachments but hit the limit" → there's a hidden constraint (e.g., Nitro ENI+EBS combined)
- "11 free IPs but Karpenter keeps failing" → subnet selection blindness
- "Test passed but the docstring says X" → counterfactual: does the test actually exercise X?
- "Only 12 pods on spot but the cluster shows 20 postgres-* pods on spot" → filter mismatch (`postgres-*` vs `postgres-0`)

## Red flags — STOP and re-check

- "This should work without checking" — check
- "Same pattern as last time" — verify
- About to chain "cordon + delete + apply + verify" — break into steps with gates
- Pre-flight result has surprise but "the difference seems minor" — it's not minor
- A confident claim made without a command run to back it
- "All N projects updated" but only inspected K<N
- Cluster state might have changed since the query I'm acting on (last query >5min ago? re-run)
- Counter says X, my model says Y — investigate before acting
- About to `git commit` + `git push` on a worktree branch you haven't checked the PR state for. The PR may be merged/closed — verify with `gh pr view`. Orphan commits on closed-PR branches cause live-vs-code drift.

## Recognize recurring incident patterns

If symptoms match a prior incident class:

1. Check memory first (e.g., `aws-cni failed (add): failed to assign an IP` → subnet exhaustion has TWO modes A/B with OPPOSITE fixes)
2. **Run the discriminator** before acting
3. Cite the prior incident inline so the user can verify framing

## Read-only is free; mutating needs auth

**Free to run anytime** (no auth needed):

- `aws * describe-*`, `aws * list-*`, `aws * get-*`
- `kubectl get`, `kubectl describe`, `kubectl logs`, `kubectl events`
- `terraform plan`, `helm template`, `kubectl --dry-run=server`, `aws ... --dry-run`
- `git log`, `git diff`, `gh issue/pr view`

**Needs explicit per-action user authorization**:

- `terraform apply`
- `kubectl delete/apply/patch/cordon/drain/uncordon`
- `helm upgrade --install` against any shared cluster
- `gh workflow run` (per workflow, never chain across)
- AWS CLI mutations (create/delete/modify/put)
- `git push` (per branch, especially to main)
- bulk operations even via supposedly-safe wrappers

## Use dry-run / sandbox when available

- `terraform plan -out=<file>` before `apply` — apply the saved plan file, not a fresh re-plan
- `kubectl --dry-run=server` for K8s API validation (catches mismatched immutable fields, validation errors)
- `helm template` to inspect rendered YAML before applying
- `aws ... --dry-run` for IAM/EC2 permission probing
- **Always verify the plan diff is exactly what you intend before applying** — and explicitly note unrelated drift if present (e.g., yesterday's `aws_ecr_replication_configuration` ghost destroy)

## Show evidence inline

Quote command output verbatim. Don't paraphrase. The user should be able to re-run and get the same answer.

```bash
$ kubectl get pods -A | grep postgres-0 | wc -l
79
```

is better than "I verified all 79 projects have postgres-0".

## IaC-first; never bypass

Production AWS resources go through Terraform + the apply pipeline (or the equivalent IaC for the project). Don't apply imperative CLI mutations as "fix now, codify later" — the bypass becomes the operating state and bites weeks later. **If the IaC tool is blocked, fix the blocker first** (don't apply via CLI thinking you'll codify later).

## Worktree discipline

If the project uses worktree-based development: main checkout stays on `main`. Feature work always on a fresh worktree off main. Never edit the main checkout directly. Per-PR feature branches, no branch-switching in the main checkout.

---

## Rationalizations to refuse

| Excuse | Reality |
|---|---|
| "Just one quick command" | One quick command is destructive. Use the gate. |
| "User already authorized similar action" | Per-action authorization. Approval for X doesn't cover Y. |
| "Pre-flight feels like overkill" | The pre-flight catches the surprise that costs 6h to debug. |
| "I'm 95% sure" | 5% × N actions ≈ certainty of an incident over a session. Verify. |
| "Same pattern as yesterday" | Yesterday's diagnosis was based on yesterday's state. Re-verify. |
| "Cluster's been stable, won't drift in 5 min" | It drifts. State queries are cheap. |
| "Output is too long to quote" | Quote the relevant lines. Show your work. |
| "Reading it in memory is enough" | Memory is a snapshot. Verify against the live surface. |
| "The user said proceed, so do the next thing without re-asking" | "Proceed" rarely chains across destructive boundaries. Re-confirm at each gate. |
| "The branch existed before; pushing to it is fine" | The PR for that branch may already be merged. Pushing creates orphan commits that drive drift. `gh pr view <N>` first. |
| "I'll fix the body of the merged PR to reflect what I just pushed" | A merged PR is historical. New work needs a new PR. Edit the body only to correct mistakes, not to claim post-merge content. |

---

## Workflow summary (the gate per action)

Before any destructive action:
1. State **what** will change and **what scope** (counts/namespaces/resources).
2. Run the **pre-flight** read-only command and quote the output.
3. Match against **expected** state. If mismatch: STOP and report.
4. Get **explicit user authorization** for the specific action (not for "the whole session").
5. Execute the **single** action.
6. Run the **post-verify** read-only command and quote the output.
7. Decide next action — return to step 1 if more to do.

## Note for future maintainers

This skill is **not yet TDD-tested** with subagent pressure scenarios per `superpowers:writing-skills`. If you observe rationalizations or loopholes during use, refine via the REFACTOR pattern: capture the rationalization verbatim → add explicit counter to the table above → re-test.

Patterns codified here come from a 2026-05-28 production-incident response session in which the assistant repeatedly missed constraints (Nitro ENI+EBS limit, subnet-IP exhaustion mode discriminator, `postgres-*` glob vs `postgres-0` filter, EBS-attach validation collision on StatefulSet rollingUpdate field, etc.) that pre-flight verification would have caught.
