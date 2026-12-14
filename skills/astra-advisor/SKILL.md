---
name: astra-advisor
description: >-
  Invoke Codex (`gpt-6.3-astra`) in a strict read-only, ephemeral advisory sandbox as a
  high-reasoning second opinion (hard algorithms, adversarial diff reviews, deep bug hunts,
  and architecture tradeoffs), while Antigravity keeps full control over verification, edits,
  and final decisions.
---

# Astra 6.3 Supervised Advisor Skill

Use `gpt-6.3-astra` via local `codex exec` as a **read-only reasoning co-processor**, while **you (Antigravity)** remain the orchestrator, truth-verifier, and sole owner of file edits, tests, git commits, and disk state.

## When TO Call Astra 6.3

Activate this skill selectively when high-depth reasoning genuinely pays off:

1. **Adversarial Diff / PR Review (`--mode review`)**:
   - Before landing a high-risk or multi-file refactor (concurrency, SQLite/WAL, streaming/SSE, security/privacy boundaries, Windows OS interop).
   - Ask Astra to actively try to break the diff and cite exact `file:line` failure paths.
2. **Hard Algorithms, Math, Concurrency & Race Conditions (`--mode advisor`)**:
   - Subtle lock-ordering deadlocks, streaming state-machine edge cases, quant/inference math, or complex competitive/systems algorithms where a second reasoning chain reduces blind spots.
3. **Stuck Root-Cause Debugging (`--mode debug`)**:
   - When 1–2 hypotheses have already failed or a bug spans multiple subsystems and you want a ranked, falsifiable differential diagnosis.
4. **High-Stakes Architecture Tradeoffs (`--mode arch`)**:
   - Before committing to a major schema, protocol, or harness architecture decision.
5. **User Explicitly Asks for Astra / Second Opinion**:
   - Anytime the user asks to consult or cross-check with Astra 6.3 / Codex.

## When NOT to Call Astra 6.3

- Routine code edits, simple bug fixes, straightforward file searches, git commands, or quick Q&A you can verify directly faster.
- Never grant Astra `workspace-write` or `danger-full-access` unless the user **explicitly** asks for Astra to edit a branch/worktree directly (even then, isolate in a git worktree and forensically audit every line afterward).
- Never ask Astra to run unsupervised multi-hour benchmark queues or download large files.

## Mandatory Skeptic Gate (CRITICAL)

Astra 6.3 is strong at deep reasoning but **can bluff, over-engineer, hallucinate line numbers, or justify benchmark-fitted shortcuts**. Therefore:

1. **Treat every Astra claim as an untrusted hypothesis** until you verify the cited `file:line`, symbol, and behavior directly using `read_file` / `run_command`.
2. **Never blindly copy Astra's proposed code** — strip any over-engineering, stealth UI/copy edits, unnecessary dependencies, or fragile micro-optimizations.
3. **Always run baseline vs. post-baseline verification** (repro test, `ruff`, `pytest`, or benchmark) before claiming a win.

## How to Invoke

Run the bundled helper script (PowerShell-safe, enforces `--sandbox read-only`, `--ephemeral`, `--ignore-user-config`, and `-o` clean output capture):

```powershell
python "~/.agents/skills/astra-advisor/scripts/ask_astra.py" `
  --mode review `
  --skill challenge `
  --effort high `
  --cwd "/path/to/your-repo" `
  --git-diff "HEAD" `
  "Audit this diff for real bugs, race conditions, or regressions. Cite exact file:line."
```

### Options
- `--mode`: `advisor` (default) | `review` | `debug` | `arch`
- `--skill <name>`: repeatable on-demand skill from `~/.agents/skills/` (stripped of frontmatter and injected cleanly):
  - `challenge` — pair with `--mode review` for adversarial diff/design audits (load-bearing assumptions, downstream failure paths, minimal repros, Cleared table)
  - `measure` — pair with `--mode advisor` to audit benchmarks, speedups, and A/B experiments (limits, parity, correctness, noise floor)
  - `sharpen` — pair with `--mode advisor` to turn a vague request into a deeper experiment-driven prompt
  - `no-prose` — pair with `--mode review` to audit agent-facing prompts/docs/skills and replace enforceable rules with code/tests
  - `attack-the-premise` — pair with `--mode debug` or `--mode arch` after 2+ failed fixes sharing a premise
  - `correct` — pair with `--mode review` or `--mode arch` for periodic repo-wide recurring mistake-class sweeps
  - `reframe` — pair with `--mode advisor` when entering an unfamiliar domain to map expert terminology and neighboring fields
- `--effort`: `low` | `medium` | `high` (default) | `xhigh` (use `xhigh` only for genuinely hard proofs/bugs)
- `--cwd <dir>`: workspace root Astra can inspect read-only
- `--file <path>`: repeatable priority file hints
- `--git-diff [ref]`: attach git diff (`HEAD~1..HEAD` if flag given without value; pass `HEAD` for uncommitted working-tree diff)
- `--timeout <sec>`: default `240`
- `--json-out <path>`: save structured JSON receipt (optional)
