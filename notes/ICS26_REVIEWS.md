# ICS'26 reviews: summary

Paper #450, "The Data Must Flow (To Vector Processors)". Outcome: reject (1 reject, 3 weak accepts), panel consensus after rebuttal.
Source: [reviews + rebuttal doc](https://docs.google.com/document/d/1zCLjK5GxzEU9DHcbMKxm67mMYrCH7zgawjueOIf79VY/edit?usp=sharing).

| Reviewer | Expertise | Score | Core objection |
|---|---|---|---|
| A | knowledgeable | weak accept | contribution vs. DaCe and vs. compilers unclear; full transformation list missing |
| B | some familiarity | weak accept | no comparison to source-to-source transformation-search work; microbenchmarks claimed, never shown |
| C | some familiarity | weak accept | speedup is the only metric; "real-world" claim not backed by data; Fig. 11 uncited |
| D | expert | 1 reject | wrong examples, weakened baseline (`restrict` removed), disputed speedups |

## Concerns and status

Status: OPEN = still needs work, FIXABLE = assets exist, CUT = drop from paper.

| # | Concern (who) | Status | Path |
|---|---|---|---|
| 1 | `restrict` dropped from TSVC-2 port; s222 7.5x falls to 1.4x with it (D) | FIXABLE | HPCAgent-Bench TSVC refs keep upstream `restrict` (150/151 C refs). Baseline = upstream source. `restrict` becomes an explicit axis (`heap_ptr_restrict`), never a hidden baseline change |
| 2 | No single baseline; best of GCC/LLVM may match Vectra (D) | OPEN | add `max(compilers)` arm with best flags; report win rate over it |
| 3 | Fig. 4 flattening: no effect on GCC/Clang (D, verified on GCC 13.3) | CUT | drop as flagship; keep only where remarks show a flipped decision |
| 4 | Fig. 5 FP clamp: `1.17549435e-308` wrong (FLT_MIN is e-38), `cond[i]` vs `A[i] > 0`, +2 instructions (D) | CUT or fix | compile every listing from source; no hand-typed code |
| 5 | Sec. 3.1.3 is loop unswitching, `-funswitch-loops` on at -O3 (D) | CUT | not a contribution |
| 6 | Fig. 6 gather rewrite slows GCC/EPYC 0.82x (D) | OPEN | selection keeps original; report as data, not as win |
| 7 | s443 Xeon >4x; reviewer re-run shows vector 2.4x faster (D) | OPEN | rerun balanced and skewed inputs, ship disassembly |
| 8 | Speedups never on GCC and LLVM at once; EPYC vs Xeon flips (D) | OPEN | per-kernel remarks table explains each flip |
| 9 | Contribution vs. DaCe unclear (A) | FIXABLE | table: existing DaCe pass vs. new in this work |
| 10 | Full transformation list (A) | FIXABLE | enumerate search space as axes (see plan) |
| 11 | Microbenchmarks claimed, not shown (B, C) | CUT | drop the claim |
| 12 | Math-library section unused (B, D) | CUT | one sentence |
| 13 | No source-to-source search related work (B) | OPEN | Gong et al. OOPSLA'18, VecTrans, LLM-Vectorizer, Locus/Orio-style autotuners, Deo et al. |
| 14 | Speedup-only evaluation (C) | FIXABLE | NestForge stage 7 already collects `-fopt-info-vec-missed` / `-Rpass-missed`; tabulate vectorized-loop counts |
| 15 | "real-world" claim without data (C) | FIXABLE | CloudSC loop nests + HPCAgent-Bench CloudSC kernels |
| 16 | SoftHier in a simulator (C, D) | CUT | drop or one paragraph, retargetability only |
| 17 | Brute-force cost (A) | OPEN | report compile+run seconds per kernel, dedup savings |
| 18 | CI method, repetitions (A) | FIXABLE | HPCAgent-Bench stats: paired geomean + bootstrap CI |
| 19 | Minor: "Figure 1" caption, Arm, SVE vs SVE2 cite, "two" vs three systems, OS versions, Fig. 7 placement, Fig. 9 = Fig. 5a, "real-world proxy" (A, B, D) | FIXABLE | proofreading pass by a coauthor |

## Rebuttal claims that did not hold

- "Selection guarantees no regression" is true but makes Fig. 4 a non-result.
- "HPC scientists resist `restrict`": D countered with GROMACS (`gmx_restrict`). Do not repeat this argument.
- s443 branch-skew explanation: D's re-run contradicts it.
