---
name: measure
description: "Vet a performance benchmark, speedup claim, or A/B comparison before reporting or acting on it (decision threshold, noise floor, physical limits, parity, correctness, and actual limiter)."
disable-model-invocation: true
---

# Measure

Audit or run a performance measurement, speedup claim, regression report, or A/B comparison. Answer every question from inspected code and actual run evidence — never guess.

## Before Measuring or Accepting a Number

1. **Define the decision, threshold, and noise floor** in the exact claim you would ship ("X beats Y by >= Z% at p50 on workload W").
2. **Inspect the measurement implementation.** Note exactly what it times, warms up, caches, counts, and ignores.
3. **Check environment parity & machine load.** Confirm identical hardware, builds, flags, and background load; interleave runs (`A, B, A, B, ...`) when drift or noise cannot be eliminated.

## Seven Verification Questions

1. **What is the actual limiting resource? (Why not 2x?)** Identify the bottleneck (CPU single-core, memory bandwidth, GPU kernel launch overhead, PCIe, disk/network I/O, or the load generator) and map it to source.
2. **Configuration parity (was each side tuned)?** Verify release builds, production flags, batching, cache state (warm vs. cold), and data equivalence. If one side ran untuned, you compared configs, not implementations.
3. **Physical limits sanity check.** Do the arithmetic (bytes/s vs. bandwidth, ops/s vs. cores/clocks, Amdahl's law on the changed fraction). Results past physical limits mean caching, a no-op, or a measurement bug.
4. **Output correctness & error counts.** Verify outputs match and count every error, timeout, fallback, or partial result. Fast failures look like speedups.
5. **Repeatability & uncertainty.** Run repeated interleaved trials (at least 5 per side for non-ballpark decisions) and report median + spread/range. A gap inside run-to-run variance is no measurable difference.
6. **End-to-end relevance.** Report how much of the real end-to-end path the measured micro-component actually represents.
7. **Fresh execution (did the work even happen)?** Confirm work executed inside the timed region — not cached, lazy/uniterated, precomputed, or discarded.

## Required Output

- **Verdict:** `faster` | `slower` | `no measurable difference` | `inconclusive` (mark `inconclusive` if limiter, parity, correctness, or fresh execution is unproven).
- **Primary numbers:** metric + unit, run count, median + range, and named limiter.
- **Reversal condition:** State explicitly what new evidence or test result would reverse your recommendation.
