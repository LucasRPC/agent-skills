"""Supervised read-only runner for Codex (gpt-6.3-astra) as a high-reasoning advisor.

Safety & hygiene guarantees:
- Enforces `--sandbox read-only` and `--ephemeral` so Astra cannot mutate files,
  download artifacts, run destructive commands, or clutter session history.
- Passes `--ignore-user-config` by default (keeps CODEX_HOME auth, skips slow MCP startup).
- Pipes the prompt over stdin (`-`) so Windows PowerShell quoting / arg limits never break.
- Injects a strict Anti-BS Advisor Contract requiring exact `file:line` evidence and zero fluff.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import time

DEFAULT_MODEL = "gpt-6.3-astra"
DEFAULT_EFFORT = "high"
SKILLS_ROOT = Path(__file__).resolve().parents[2]

MODE_PREAMBLES: dict[str, str] = {
    "advisor": (
        "Role: High-reasoning technical advisor. Answer concisely with concrete engineering reasoning. "
        "Cite exact file paths and line numbers for every code claim you make. "
        "If something is uncertain or unverified, say so explicitly — never bluff, fabricate benchmarks, or invent APIs."
    ),
    "review": (
        "Role: Adversarial code reviewer. Hunt strictly for real bugs, race conditions, security/privacy leaks, "
        "broken edge cases, or over-engineered churn. Skip style nits. "
        "For every finding, cite exact `file:line`, explain the concrete failure scenario, and suggest the minimal fix."
    ),
    "debug": (
        "Role: Root-cause forensic debugger. Rank the top 1-3 concrete root causes with exact `file:line` evidence "
        "and a falsifiable repro/check for each. Do not guess or suggest symptom-level workarounds."
    ),
    "arch": (
        "Role: Systems architect. Propose the cleanest minimal design with explicit tradeoffs, invariants, "
        "and failure modes. Prefer deleting complexity over adding layers. Cite existing files where relevant."
    ),
}


def _find_codex() -> str:
    for cand in ("codex.cmd", "codex.exe", "codex"):
        found = shutil.which(cand)
        if found:
            return found
    fallback = Path.home() / "AppData" / "Roaming" / "npm" / "codex.cmd"
    if fallback.is_file():
        return str(fallback)
    raise FileNotFoundError("Could not locate `codex` CLI on PATH or in AppData\\Roaming\\npm.")


def _collect_git_diff(cwd: Path, ref: str) -> str:
    cmd = ["git", "-C", str(cwd), "diff", "--stat"] if not ref else ["git", "-C", str(cwd), "diff", ref]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=15)
    out = proc.stdout.strip()
    if len(out) > 24_000:
        out = out[:24_000] + "\n... [diff truncated at 24,000 chars] ..."
    return out


def _format_inline_file(cwd: Path, rel_or_abs: str, max_chars: int = 24_000) -> str:
    p = Path(rel_or_abs)
    if not p.is_absolute():
        p = cwd / p
    if not p.is_file():
        return f"### File: {rel_or_abs} (NOT FOUND)"
    try:
        lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError as exc:
        return f"### File: {rel_or_abs} (UNREADABLE: {exc})"
    numbered = [f"{i:4d}: {ln}" for i, ln in enumerate(lines, 1)]
    body = "\n".join(numbered)
    if len(body) > max_chars:
        body = body[:max_chars] + f"\n... [truncated at {max_chars:,} chars of {len(body):,}] ..."
    return f"### File: {rel_or_abs}\n```\n{body}\n```"


def _load_skill_body(name: str) -> str:
    clean = name.strip().strip("/\\")
    if not clean or "/" in clean or "\\" in clean or ".." in clean:
        raise ValueError(f"Invalid skill name: {name!r}")
    skill_md = SKILLS_ROOT / clean / "SKILL.md"
    if not skill_md.is_file():
        available = sorted(p.parent.name for p in SKILLS_ROOT.glob("*/SKILL.md"))
        raise FileNotFoundError(
            f"Skill {clean!r} not found under {SKILLS_ROOT}. Available: {', '.join(available)}"
        )
    text = skill_md.read_text(encoding="utf-8", errors="replace").strip()
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) == 3:
            text = parts[2].strip()
    return text


def _build_prompt(
    *,
    mode: str,
    question: str,
    files: list[str],
    cwd: Path,
    git_diff_ref: str | None,
    inline_files: bool = True,
    skills: list[str] | None = None,
) -> str:
    sections: list[str] = [
        MODE_PREAMBLES[mode],
        (
            "Hard rules:\n"
            "- You are in READ-ONLY advisory mode. Do not claim you edited files or ran tests you did not run.\n"
            "- Verify every symbol, line number, and behavior directly from the attached files/diff or workspace reads.\n"
            "- Keep your final answer tight, structured, and directly actionable (no filler, no hype)."
        ),
    ]
    for skill_name in (skills or []):
        body = _load_skill_body(skill_name)
        sections.append(f"### Applied Skill: {skill_name}\n\n{body}")
    if files:
        if inline_files:
            sections.append("Attached source files (exact line numbers):\n\n" + "\n\n".join(
                _format_inline_file(cwd, f) for f in files
            ))
        else:
            file_list = "\n".join(f"- {f}" for f in files)
            sections.append(f"Priority files to inspect:\n{file_list}")
    if git_diff_ref is not None:
        diff_txt = _collect_git_diff(cwd, git_diff_ref)
        if diff_txt:
            sections.append(f"Git diff context ({git_diff_ref or 'working tree'}):\n```diff\n{diff_txt}\n```")
    sections.append(f"Task / Question:\n{question.strip()}")
    return "\n\n".join(sections) + "\n"


def _kill_process_tree(proc: subprocess.Popen[str]) -> None:
    """Terminate the full process tree so Windows .cmd wrappers never leave child processes holding pipes open."""
    if proc.poll() is not None:
        return
    if os.name == "nt":
        try:
            subprocess.run(
                ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                capture_output=True,
                timeout=5,
                check=False,
            )
        except Exception:
            pass
    else:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except Exception:
            pass
    try:
        proc.kill()
    except Exception:
        pass


def _run_codex_with_tree_timeout(cmd: list[str], *, prompt: str, timeout: int) -> tuple[int, str, str, bool]:
    """Run Codex and guarantee hard tree-kill at `timeout` seconds without hanging on inherited pipe handles."""
    popen_kw: dict[str, object] = {
        "stdin": subprocess.PIPE,
        "stdout": subprocess.PIPE,
        "stderr": subprocess.PIPE,
        "text": True,
        "encoding": "utf-8",
        "errors": "replace",
    }
    if os.name == "nt":
        popen_kw["creationflags"] = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    else:
        popen_kw["start_new_session"] = True

    proc = subprocess.Popen(cmd, **popen_kw)  # type: ignore[arg-type]
    timed_out = False
    stdout_s = ""
    stderr_s = ""
    try:
        stdout_s, stderr_s = proc.communicate(input=prompt, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        timed_out = True
        _kill_process_tree(proc)
        # Bounded drain after tree kill so a stubborn handle can never block past a couple seconds.
        try:
            tail_out, tail_err = proc.communicate(timeout=3)
            stdout_s = (exc.output or "") + (tail_out or "") if isinstance(exc.output, str) else (tail_out or "")
            stderr_s = (exc.stderr or "") + (tail_err or "") if isinstance(exc.stderr, str) else (tail_err or "")
        except Exception:
            stdout_s = exc.output if isinstance(exc.output, str) else ""
            stderr_s = exc.stderr if isinstance(exc.stderr, str) else ""
    rc = 124 if timed_out else (proc.returncode if proc.returncode is not None else 1)
    return rc, stdout_s, stderr_s, timed_out


def main() -> int:
    parser = argparse.ArgumentParser(description="Ask Codex (gpt-6.3-astra) in supervised read-only mode.")
    parser.add_argument("question", nargs="?", default="", help="Prompt/question for Astra (or pipe via stdin)")
    parser.add_argument("--mode", choices=sorted(MODE_PREAMBLES), default="advisor")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--effort", choices=("low", "medium", "high", "xhigh"), default=DEFAULT_EFFORT)
    parser.add_argument("--cwd", default=os.getcwd())
    parser.add_argument("--file", action="append", default=[], dest="files", help="Priority file path(s) to inspect")
    parser.add_argument(
        "--skill", action="append", default=[], dest="skills",
        help="Optional on-demand skill name(s) from ~/.agents/skills/ (e.g. challenge, measure, sharpen, no-prose, attack-the-premise, correct, reframe)",
    )
    parser.add_argument("--git-diff", nargs="?", const="HEAD~1..HEAD", default=None, help="Include git diff ref (use HEAD for uncommitted diff)")
    parser.add_argument("--timeout", type=int, default=240, help="Hard timeout in seconds (default: 240)")
    parser.add_argument("--use-user-config", action="store_true", help="Load ~/.codex/config.toml (slower if MCPs enabled)")
    parser.add_argument("--no-inline-files", action="store_true", help="List --file paths without inlining their contents")
    parser.add_argument("--json-out", default="", help="Optional path to save structured run receipt JSON")
    args = parser.parse_args()

    question = args.question.strip()
    if not question and not sys.stdin.isatty():
        question = sys.stdin.read().strip()
    if not question:
        print("Error: provide a question argument or pipe it via stdin.", file=sys.stderr)
        return 2

    cwd = Path(args.cwd).resolve()
    codex_bin = _find_codex()
    prompt = _build_prompt(
        mode=args.mode,
        question=question,
        files=args.files,
        cwd=cwd,
        git_diff_ref=args.git_diff,
        inline_files=not args.no_inline_files,
        skills=args.skills,
    )

    t0 = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="astra_adv_") as td:
        out_path = Path(td) / "last_message.md"
        cmd = [
            codex_bin,
            "exec",
            "-m", args.model,
            "-s", "read-only",
            "--ephemeral",
            "--skip-git-repo-check",
            "--ignore-rules",
            "--color", "never",
            "-C", str(cwd),
            "-c", "windows.sandbox=unelevated",
            "-c", "approval_policy=never",
            "-c", f"model_reasoning_effort={args.effort}",
            "-o", str(out_path),
        ]
        if not args.use_user_config:
            cmd.append("--ignore-user-config")
        cmd.append("-")

        rc, stdout_s, stderr_s, timed_out = _run_codex_with_tree_timeout(
            cmd,
            prompt=prompt,
            timeout=args.timeout,
        )

        elapsed = round(time.perf_counter() - t0, 2)
        reply = out_path.read_text(encoding="utf-8", errors="replace").strip() if out_path.is_file() else ""

        if args.json_out:
            receipt = {
                "model": args.model,
                "effort": args.effort,
                "mode": args.mode,
                "skills": args.skills,
                "cwd": str(cwd),
                "returncode": rc,
                "timed_out": timed_out,
                "elapsed_s": elapsed,
                "reply": reply,
                "stderr_tail": (stderr_s or "")[-1200:],
            }
            Path(args.json_out).write_text(json.dumps(receipt, indent=2), encoding="utf-8")

        if timed_out:
            print(f"Error: Astra timed out after {args.timeout}s (process tree terminated).", file=sys.stderr)
            if stderr_s.strip():
                print(stderr_s[-1200:], file=sys.stderr)
            return 124

        if rc != 0 and not reply:
            print(f"Error: codex exec failed (rc={rc}, {elapsed}s):", file=sys.stderr)
            print((stderr_s or stdout_s or "")[-2000:], file=sys.stderr)
            return rc or 1

        skill_tag = f" | skills={','.join(args.skills)}" if args.skills else ""
        print(f"--- ASTRA ({args.model} | effort={args.effort} | mode={args.mode}{skill_tag} | {elapsed}s | sandbox=read-only) ---")
        print(reply)
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
