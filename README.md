# agent-skills

Empirically tested, harness-agnostic skills for coding agents (**Antigravity**, **Codex / Astra 6.3**, **Darkwing**, **Claude Code**, and any agent supporting `~/.agents/skills/<name>/SKILL.md`).

Every skill in this repository was selected through live dual-model A/B evaluation (34 runs across two models against plain baselines) and designed for **zero always-on prompt bloat** via `disable-model-invocation: true` on on-demand skills.

## Installed Skills

| Skill | Invocation | What it does | Origin |
|---|---|---|---|
| **`astra-advisor`** | Orchestrator helper + CLI (`scripts/ask_astra.py`) | Invokes Codex (`gpt-6.3-astra`) in a strict `--sandbox read-only --ephemeral` advisory sandbox as a second opinion while keeping edits/tests under your control. Supports repeatable `--skill <name>`. | Custom |
| **`challenge`** | On-demand (`disable-model-invocation: true`) | Adversarial code/diff/design audit: states load-bearing assumptions, traces downstream failure paths beyond grep, falsifies with minimal repros (`stated → cited → traced → executed`), and separates confirmed failures from cleared risks. | Custom hybrid (`astra:Challenge` + `pstack:blast-radius` proof/Cleared format) |
| **`measure`** | On-demand (`disable-model-invocation: true`) | Audits benchmarks, speedups, and A/B comparisons: decision threshold & noise floor, 7 verification checks (limiter, config parity, physical limits, error counts, repeatability, E2E share, fresh execution), and explicit reversal condition. | Custom hybrid (`astra:Measure` + `pstack:benchmark-checklist`) |
| **`sharpen`** | On-demand (`disable-model-invocation: true`) | Makes an under-specified task deeper (not bigger): identifies raw source material, domain methods, and objective proof, then rewrites the prompt to settle experimental choices by prototype. | Adapted from `cursor/plugins/pstack` |
| **`no-prose`** | On-demand (`disable-model-invocation: true`) | Audits agent-facing prose (`AGENTS.md`, `GEMINI.md`, `CLAUDE.md`, prompts, skills), replaces mechanically enforceable claims with types/lints/tests, and prunes surviving text via blinded ablation. | Adapted from `cursor/plugins/pstack` |
| **`attack-the-premise`** | On-demand (`disable-model-invocation: true`) | Stuck-debugging reset: after 2+ failed fixes sharing one assumption, forces writing down and testing the shared premise before editing again. | Adapted from `cursor/plugins/pstack` |
| **`correct`** | On-demand (`disable-model-invocation: true`) | Periodic repo-wide hygiene sweep: groups recurring agent mistakes into classes and eliminates them at the highest level (architecture → types/lints → tests → docs last). | Adapted from `cursor/plugins/pstack` |
| **`reframe`** | On-demand (`disable-model-invocation: true`) | Domain-vocabulary reframing: teaches expert terms for what you are building, maps analogies from neighboring fields, and rewrites the task description with precise terminology. | Adapted from `cursor/plugins/pstack` |

## Installation

Copy the `skills/` folders into your global skills directory (`~/.agents/skills/`):

**PowerShell (Windows):**
```powershell
git clone https://github.com/LucasRPC/agent-skills.git
Copy-Item -Recurse -Force .\agent-skills\skills\* "$HOME\.agents\skills\"
```

**macOS / Linux:**
```bash
git clone https://github.com/LucasRPC/agent-skills.git
mkdir -p ~/.agents/skills
cp -r agent-skills/skills/* ~/.agents/skills/
```

## Usage Examples

### 1. With Codex (`gpt-6.3-astra`) in Read-Only Advisory Mode
`ask_astra.py` resolves `--skill <name>` relative to its parent `skills/` directory, strips YAML frontmatter, and injects the skill cleanly into the read-only sandbox:

```bash
# Adversarial diff review with the `challenge` skill
python ~/.agents/skills/astra-advisor/scripts/ask_astra.py \
  --mode review \
  --skill challenge \
  --effort medium \
  --cwd /path/to/repo \
  --git-diff HEAD \
  "Audit this diff for real bugs, race conditions, or broken invariants."

# Benchmark audit with the `measure` skill
python ~/.agents/skills/astra-advisor/scripts/ask_astra.py \
  --mode advisor \
  --skill measure \
  --cwd /path/to/repo \
  --file benchmark.py \
  "Audit this speedup claim and verify physical limits and config parity."
```

### 2. With [Darkwing](https://github.com/LucasRPC/darkwing)
All skills tagged `disable-model-invocation: true` stay out of the auto-injected system prompt (0 extra tokens on normal turns) and can be invoked explicitly per turn:

```text
/skills
/skill challenge Audit the uncommitted diff in darkwing/core/verifier.py
/skill sharpen Make my benchmark harness catch real regressions
```

## Attribution

- `sharpen`, `no-prose`, `attack-the-premise`, `correct`, `reframe`, and the verification-ladder / 7-question checklist structure inside `challenge` and `measure` were inspired by and adapted from [`cursor/plugins/pstack/skills`](https://github.com/cursor/plugins/tree/main/pstack/skills), with Cursor-specific lock-in removed and wording refined from live dual-model A/B testing.
