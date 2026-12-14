---
name: challenge
description: "Adversarial code/diff/design review: identify core correctness assumptions, trace downstream failure paths beyond grep, falsify with minimal repros, and separate confirmed failures from cleared risks."
disable-model-invocation: true
---

# Challenge

Audit a change, diff, or design by trying to break it before it ships. Listing callers is not the job; finding failure modes grep will not show you is.

## Method

1. **Identify the load-bearing assumption.** State the one or two assumptions on which this change's correctness or safety depends.
2. **Trace downstream consumers and failure paths.** Follow what symbol search misses: exit codes, JSON/wire schemas, sibling state machines, cross-module invariants, error/recovery transitions, and code two or three hops downstream. Cite exact `file:line` evidence for every claim.
3. **Falsify, do not narrate.** Propose — and when execution is permitted, run — the smallest concrete repro or experiment that falsifies each material hypothesis. State how far each safety claim got:
   - `stated` (unverified claim)
   - `cited` (exact `file:line` read)
   - `traced` (step-by-step path walk)
   - `executed` (real code/test ran and demonstrated the outcome)
4. **Challenge repeated premises.** After two failed fixes sharing a premise, stop patching and challenge that premise directly.

## Required Output Structure

- **Load-bearing assumption(s):** What must hold for this change to be safe, and the verification level reached (`stated`/`cited`/`traced`/`executed`).
- **Confirmed failures:** Concrete failure path, exact `file:line`, minimal repro/trigger, and minimal fix.
- **Plausible risks:** Unexecuted or conditional hazards with likelihood, impact, and cheapest check.
- **Cleared:** Specific failure classes you checked and why they do not apply (with `file:line`).
- **Unknowns & cheapest pre-merge verification:** What remains unproven and the smallest test that closes it.
