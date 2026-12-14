---
name: correct
description: "Find recurring mistake classes in a repo and make each one impossible — architecture first, then types, then a lint whose error names the fix, then tests, and docs last. Use on demand."
disable-model-invocation: true
---

# Correct

Agents keep repeating the same mistakes in this repo. Change the repo so the next agent cannot make them.

Assume every contributor is an agent that sees only the files it opened, copies the nearest example, and takes the shortest path that compiles. Design the repo so a change that looks right from one file is right for the whole repo.

## Find the Mistake Classes

First, read recent commits, reverts, review comments, agent instruction files, and comments explaining workarounds. Group the mistakes into classes. A class counts once it has happened twice.

## Fix Each Class at the Highest Level That Works

1. **Eliminate it with architecture.** Give each piece of state one owner and each task one supported way. Hide internals so the wrong import fails. Replace hand-synced lists with one source of truth. Delete old ways and dead code an agent would copy.
2. **Enforce it with types or lints.** Make bad state unrepresentable; if bad code still compiles, add a lint or CI check whose error names the exact file, type, or function to use instead. If the pattern is already common, fail only when a change adds more.
3. **Test the behavior.** Fix or delete any test that still passes when the behavior it checks breaks, or that fails when only internals change.
4. **Write docs or agent rules last — only for judgment calls.** Nothing fails when an agent skips prose.

## Fix and Prove

Fix the most frequent classes now, one atomic commit each. Prove each new check fails on a real past mistake. Run the same command locally and in CI. Any exception goes on the offending line with a reason, an expiry condition, and explicit approval.

## Keep the Rule Table

Maintain a table in the agent instruction file pairing each rule with what enforces it. When corrected on a mistake, fix it and add the rule; if the rule already existed with nothing enforcing it, that is a repeat — move it up a level in the same change. Drop a rule once its mistake can no longer happen.

**Reply:** each mistake class with its `file:line` / commit evidence, the enforcement level chosen, and why a higher level did not work.
