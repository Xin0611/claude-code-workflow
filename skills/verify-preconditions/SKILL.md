---
name: verify-preconditions
description: Use BEFORE proposing, recommending, or executing any infra/cluster/config operation (kubectl/aws/helm/terraform mutation, addon or config update, node/pool/quota change) — or any recommendation that asserts current state (node/IP/quota counts, capacity, eligibility, schema/version support, file-vs-live parity, that an apply won't clobber existing config). Forces writing the operation's load-bearing preconditions as explicit claims and proving each with a read-only check, shown inline, BEFORE the proposal is presented — so it arrives already-verified and the operator has nothing to catch. Triggers on "recommend/propose a fix", "should we run X", "here's the command", or any step that assumes infra state. Complements careful-prod-changes (which gates the mutation itself); this gates the claims behind the proposal.
---

# Verify Preconditions Before Proposing

## The failure this prevents

Proposing a plausible-looking operation whose hidden preconditions were never checked — "we have ~18 nodes" (but are they *eligible* for this workload?), "OVERWRITE is safe, config is null" (but the live object may be hand-tuned), "the schema supports that field" (inferred, not read). The operator then has to catch it in review, repeatedly. **The fix is not "review harder" — it's: prove the preconditions yourself, before proposing, so there is nothing left to catch.**

## The rule

Before presenting ANY operation, command, or recommendation that asserts cluster/infra/config state:

1. **Write the load-bearing preconditions as explicit claims.** Every "X is true / we have N / this won't touch Y" the operation depends on. Unwritten = unchecked.
2. **Prove each with a read-only check, and show the command + result inline.** Don't assert; demonstrate. If you can't run the check, say so and treat that precondition as *unverified* — never as fact.
3. **Run the counterfactual on each:** "if this is false, what breaks, and how bad?" Verify hardest where the failure is worst — unschedulable pods, data loss, clobbered config, outage.
4. **Only then present** — evidence attached, residual "couldn't verify" flagged explicitly. Then hand the mutation itself to `careful-prod-changes` (pre-flight → scope → action → post-verify).

## Precondition classes that bite (check these by default)

- **Eligibility / usable count, not the gross total.** "We have N nodes / IPs / vCPU / attach slots" → is it the set actually *usable for THIS workload*? Tolerations vs taints, AZ-binding, schedulable-not-cordoned, per-instance/driver limits, reserved headroom. Count the usable N.
- **Clobber / drift on apply.** Will `apply` / `OVERWRITE` / `--reset-values` / `helm upgrade` revert manual state? Check `managedFields`/field-managers, look for a separate `*-custom` ConfigMap, diff committed-file ↔ live, confirm the target isn't hand-tuned. "Config is null" ≠ "nothing to preserve."
- **Schema / API acceptance.** Does the config schema / CRD actually accept the fields *and their sub-structure*? Read the schema (`aws eks describe-addon-configuration`, CRD `openAPIV3Schema`); don't infer it.
- **Blast radius / co-tenancy.** What ELSE rides on the target — co-located critical pods, single-replica services, PDBs, dependent workloads? Enumerate before any drain/restart/delete/cordon.
- **Version / feature gate.** Is the field/flag/behavior available on THIS version (k8s, addon, CSI/CNI driver, Karpenter)? "It supports X" is version-specific.
- **Temporal drift.** Cluster state moves. Stamp every number "as of <snapshot, time>" and re-check immediately before executing — never act on a stale read, and never present a delta against a soft/mixed-snapshot baseline.

## Red flags — you're about to skip a check

| Thought | What you skipped |
|---|---|
| "We have ~N, so it's fine" | N of WHAT — is it the *eligible* N? |
| "Config is null / nothing to preserve" | field-managers + custom ConfigMap + file↔live drift |
| "The schema / addon supports it" | you inferred the schema; READ it |
| "maxSurge keeps it up / it's near-inert" | conditional on placement / PDB / drift you haven't proven |
| "This is just an intermediate step" | intermediate steps cause the incidents |
| "It worked last time / the docs say" | live state drifts; verify against live |
| "−88 here, +13 there" | are both numbers from the *same* snapshot? do they reconcile? |

## Output contract

A proposal where **every load-bearing claim carries its verification command + result inline**, the counterfactual is stated, and residual unknowns are flagged honestly. A careful reviewer finds nothing — because you already found it. If a check fails, change the operation before presenting it; do not present the operation and the caveat as equals.
