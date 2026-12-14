---
name: no-prose
description: "Audit unstructured agent-facing prose (prompts, rules, skills, docs), replace enforceable rules with code/types/lints/tests, and prune remaining text by blinded ablation."
disable-model-invocation: true
---

# No Prose

Audit unstructured agent-facing text in scope, replace enforceable rules with executable code, types, lints, or tests, and keep only prose that earns its tokens.

Scope defaults to the repository root or the directories/files named by the caller.

## 1. Inventory and Classify

List every unstructured agent-facing file in scope (`AGENTS.md`, `GEMINI.md`, `CLAUDE.md`, `skills/**`, prompt templates, and architecture/spec docs). For multi-file audits, record byte size before and after edits.

Classify each individual claim (not whole files) into one of three buckets:
1. **Restates code/types/tooling** — already enforced or obvious from source, schemas, or linters.
2. **Mechanically enforceable** — can be converted into a type, runtime invariant, lint rule, or unit test.
3. **Irreducible judgment call** — policy, risk boundary, or workflow guidance that code cannot mechanically enforce.

## 2. Enforce First and Delete Dead Prose

1. Delete claims that restate code, types, scripts, or existing lint/test checks.
2. Convert mechanically enforceable claims in scope into types, typed APIs, lints (whose error message names the replacement), or regression tests. Verify each new check fails on a real violation, then delete the replaced prose completely — never leave duplicate prose beside the check.
3. Never delete an operational, runtime, or security guardrail based on a speculative sketch of uninspected code. Keep it until real enforcing code exists and passes verification.
4. Keep always-on root instructions and system prompts minimal; push situational guidance into on-demand skills (`disable-model-invocation: true` where supported) instead of bloating always-on context.

If zero prose survives Step 2, or only concise unencodable guardrails remain in a short file, stop here and reply concisely without ablation ceremony.

## 3. Blinded Ablation for Surviving Prose (When Justifying Large Docs/Skills)

1. Pick 1-2 representative real tasks with an objective rubric and automated probe checks.
2. Pre-register the prune rule before running (e.g., drop the larger prompt/skill unless its median beats the smaller baseline with no probe regressions).
3. Run fresh isolated replicates across clean conditions: full instructions vs. domain-only vs. minimal baseline.
4. Audit raw transcripts for actual skill/file reads vs. unused prompt tokens and flag any cross-run leaks.
5. Grade blinded diffs/outputs using automated checks plus an independent evaluator, and delete every doc or skill that misses the pre-registered bar.
6. Convert recurring failure modes observed in replicates into tests, types, or lints rather than adding new prose.
