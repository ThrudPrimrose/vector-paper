# ICS'27 plan: Alloy

Date: 2026-11-10. Extends [RESUBMISSION_PLAN.md](RESUBMISSION_PLAN.md) (10-12); where the two differ, this file wins.
Target: ICS 2027, abstract 2026-12-01, paper 2026-12-07. The official call was not found online on 11-10 (ICS'26
cycle 1 had its abstract deadline on 2025-12-09), so the dates are still an assumption. 27 days remain.

## Where the code stands

| Repo | Branch, commit | State on 11-10 |
|---|---|---|
| alloy | `main` `6e9f151`+ | CI green |
| HPCAgent-Bench | `release-v0.5.0` `b0ab610d0` | pins dace `7aaff1cdc`, alloy `6e9f151`; CI pending |
| vector-paper | `main` `c142903` | 7 files changed and not committed since 10-19 (ICS'27 template, plan) |
| vector-paper-artifacts | `main` `06c22b7` | clean |

NestForge is not part of this paper: every experiment runs Alloy as a benchmark flavor or packet over
`dace_cpu_canon`, without NestForge. Its CI is tracked apart.

Local checkouts lag: `~/Work/alloy` is on `test-env` (10-30), `~/Work/hpcagent-bench` on an old branch with 128
changed files.

## The paper

Working title: *Alloy: Discover, Speculate, Link. Per-Scope Code Generation for Compilers and Agents.*

One claim: the best build of a loop nest depends on the machine, the compiler and the scope, and none of the three
is known when the code is written. Alloy finds out (discovery), builds the matrix of code variant x build
configuration per scope, picks by prediction or by timing, and links the winners.

| # | Section | Pages | Replaces |
|---|---|---|---|
| 1 | Introduction: one kernel, three machines, three different winning builds | 1 | old intro |
| 2 | Background: half a page. Why auto-vectorization decisions flip. No ISA tutorial | 0.5 | Sec. 2 "Vector Processing" (125 lines) |
| 3 | Discovery: what Alloy measures about the machine and the toolchain before any search | 1.5 | Sec. 3.2, 3.3 (microbenchmarks, arithmetic characterization) |
| 4 | The matrix: code variant (tiers T0, T1, T2) x build configuration; per-scope translation units; verification per FP level | 1.5 | Sec. 3.1 (hand-written transformations) |
| 5 | Selection: speculative (no runs) and profiled; pruning; the link plan | 1 | Sec. 3.4 |
| 6 | Alloy for agents: the report, the ISA lookup, the math kernels | 1 | new |
| 7 | Evaluation | 3 | Sec. 4 |
| 8 | Related work | 0.5 | Sec. 5 (14 lines) |

### Discovery (new Section 3)

The old paper spent a section teaching vector ISAs. The reader does not need the ISAs; the reader needs to know
what Alloy learns about them and how it checks that knowledge. The section reports four probes, each with a number:

1. **Toolchain**: compilers, their vector math libraries, and which flags each one honors (a requested tail policy
   that the object file does not show is recorded as "not honored").
2. **Machine**: ISA sets and vector widths, memory bandwidth (dmidecode or a stream run), the cost of an OpenMP
   region (470 ns here), core counts.
3. **ISA table**: generated from the compiler headers, every row compiled and run against a scalar model, ARM rows
   under qemu. The table in the paper is the gate's summary (rows, rows run, rows that failed before the gate
   existed), not a feature list.
4. **Math kernels**: per function and accuracy level, the error against a wider libm and the cost against the
   vendor library.

The ISA feature comparison shrinks to one table produced by probe 3.

### Answers to the ICS'26 reviews

The table in [ICS26_REVIEWS.md](ICS26_REVIEWS.md) stays the checklist. What changes with this plan:

- D1, D2 (weakened baseline): the baseline is the upstream C with its `restrict`, best compiler per kernel. It is a
  bench flavor, so the judge builds it, not us.
- D3-D5 (wrong listings, unswitching): Section 3.1 is gone. Every listing is compiled from a file in the artifact.
- B, D (math-library study unused): it returns only as an axis of the matrix (library call or inline kernel at a
  level), with its error stated. If experiment E4 is not ready by 11-24, it is cut to one sentence.
- A (contribution over DaCe): one table, DaCe pass or knob vs. what Alloy adds (search, verification, prediction,
  link).
- A (search cost): compile and run seconds per kernel are a reported metric of E1.
- C (speedup only): vectorized-loop counts, regret of the speculative pick, and search cost.

## Experiments

All arms run as HPCAgent-Bench flavors or packets, so inputs, grading and statistics are the bench's. Statistics:
paired geomean with bootstrap CI through `hpcagent_bench.stats`.

### E1: Alloy as a DaCe backend (no model)

| Arm | Flavor |
|---|---|
| ref | upstream C, each compiler; best per kernel |
| dace | `dace_cpu_canon` |
| spec | `dace_cpu_canon` + Alloy speculative |
| prof | `dace_cpu_canon` + Alloy profile |

Corpus: LLR track (151 TSVC-2 and 100 extensions, reported apart), `cloudsc_*`, and a held-out NPBench slice fixed
before the first run. Machines: Xeon (AVX-512), EPYC (AVX2), Grace (NEON, SVE2). Metrics: speedup over ref and over
dace, win/tie/loss with a noise band, regret `t_spec / t_prof`, top-1 and top-5 hit rate, search seconds, the
winning axis per scope, vectorized loops from remarks.

### E2: what the matrix changes

Leave-one-axis-out on the E1 winners (compiler, FP level, emission knobs, tail policy, fission). For six kernels
where the pick flips between machines: the hot loop before and after, disassembled from the artifact's objects.

### E3: Alloy as an agent tool (LLR40)

| Arm | Packet |
|---|---|
| none | numpy spec, no tool |
| isa | ISA lookup skill only |
| spec | `alloy-speculative` |
| prof | `alloy-profile` |

Two models, three seeds. Metrics: score, solved rate, tokens, dollars, tool calls. Figure: score on X, cost on Y,
one row of panels. Runs disjoint from the HPCAgent-Bench paper.

### E4: math kernels

Per function: the accuracy and cost curve of the inline kernel over polynomial degree, with libmvec, SVML and SLEEF
as points on the same axes. Then the effect inside the LLR and CloudSC kernels that call a transcendental. Depends
on the fixes below.

### Cut line

GPU axes and the C-snippet input leave the paper unless E1-E3 are complete on 11-24.

## HPCAgent-Bench requests

Checked against v0.5.0 on 11-10. Already there: phase times per canon-sweep row (`transform_time`, `codegen_time`,
`compile_time`), node and CPU model per row, paired tests in `stats.significance`, a study page for the Alloy tuners
(`experiments/studies/alloy-llr40.md`), and flavor lists per launch (`MODELS=...`). Filed:

1. [#170](https://github.com/spcl/HPCAgent-Bench/issues/170): keep a plugin's per-episode record (Alloy's report)
   in the results, for the winning-axis histogram and the search cost.
2. [#171](https://github.com/spcl/HPCAgent-Bench/issues/171): a paired comparison table between two columns
   (win/tie/loss with a noise band, regret, hit rate).

Alloy side, done in `8d148e0`: the skill-only packet `alloy-isa` for arm "isa". Still open on the Alloy side:
report Alloy's build and timing seconds through `hpcagent_bench.phase_clock`.

## Math kernel review (alloy `d9919a8`)

Read: `alloy/isa/mathkernels.py`, `mathcheck.py`, `mathkernels.toml`, `helpers/mathfit.py`,
`skills/alloy/isa/transcendentals.md`. Not rerun.

1. **Three fixed levels, with nothing between them.** For f64, `relaxed` is about 1-3 ulp and `fast` is 1e5 to 1e9
   ulp (sin: 1.85 vs 9.6e5, about 1e-10 absolute). An agent that can afford 1e-13 has no kernel. Degrees are a
   hard-coded triple per function (`DEGREES` in `mathfit.py`).
2. **Two products that do not meet.** `tiers` lists Taylor and Chebyshev polynomials on the reduced interval
   without the range reduction; `kernel` gives whole functions at three levels. The agent has to stitch a tier into
   a reduction by hand, and the tier errors use a different unit (2^-52 at function scale, f32 rows carry the f64
   figure).
3. **Taylor rows are dominated.** At equal degree and equal cost the fitted polynomial is better by 4 to 7 digits
   (sin degree 9: 1.6e10 vs 1.5e4). Taylor is useful as a labelled reference, not as a choice.
4. **The fit is Chebyshev interpolation with coefficients rounded afterwards**, not a minimax fit in lane
   precision. This is why `strict` sin (2.58 ulp, one more term, compensated reduction) is worse than `relaxed`
   sin (1.85 ulp), and why `cos(0f)` can fall below 1.
5. **"strict matches libm" is not true.** It matches on special values (the check allows 4 ulp there) and is
   1-2.6 ulp elsewhere; glibc is below 1 ulp.
6. **`relaxed` is silently wrong outside its range.** `level_for` returns `relaxed` for every reassociating build,
   and `guidance.py` recommends it from the FP level alone. Finite inputs do not imply `|x| <= 2^20`; sin, cos and
   tan have no guard there. `pow` relaxed is 508 ulp, `tan` relaxed f64 6.7 ulp, `fmod` fast 9e15 ulp.
7. **Errors are sampled maxima.** 2^17 random draws per grid at fit time, 2^14 in the gate, with a 1.5x slack. f32
   has 2^32 inputs and can be checked exhaustively; today it is not.
8. **No cost in the record.** A kernel carries an intrinsic count, no measured time per element and no comparison
   with the library it replaces.
9. **To check:** the `strict` cold path declares arrays sized `svcntd()` on SVE, a variable-length array, which C++
   rejects; DaCe emits C++.

Done in alloy `40bdce5` (11-10): rungs `mid1` to `mid3` between `fast` and `relaxed` (sin f64: 1.85, 7.7, 2.8e3,
9.6e5 ulp at 33, 31, 29, 25 intrinsics); `kernel <isa> <fn> <dtype> --max-ulp N` or `--max-abs E` returns the
cheapest rung that holds; the advice names the contract of the kernel it recommends (finding 6); the strict
wording (5); constant-size arrays on SVE (9). The named levels are unchanged, entry for entry.

Done in alloy `6e9f151` (11-10): weighted Remez fits (117 of 179 kernels better by over 5%, 4 slightly worse);
every one-argument f32 kernel measured on all 2^32 inputs of its range (63 kernels, marked `exhaustive`); relaxed
`pow` at 1.35 ulp through a double-word logarithm, which makes it refuse reassociation like `strict`; and
`python -m alloy.isa time <isa> <fn|all> <dtype>`, which times every rung and the library calls on the host
(`--json` gives the records E4 plots).

Left as is, with the reason: the tier table keeps its unit (true ulp is unbounded where the reduced-domain reference
crosses zero; `tiers` prints absolute error); a rung below `relaxed` may give `cos(0)` slightly off 1 (documented).

## Repositories

Done: [alloy-paper](https://github.com/ThrudPrimrose/alloy-paper) (private), pinned submodules and a `sync.py`.
DaCe and NestForge are not submodules: the benchmark pins both.

| Path | Repository | Pin |
|---|---|---|
| `paper/` | vector-paper | `main` |
| `artifacts/` | vector-paper-artifacts | `main` |
| `alloy/` | alloy | `main` |
| `bench/` | HPCAgent-Bench | `release-v0.5.0` |

A monorepo was not chosen: the benchmark pins Alloy by commit (`.github/user-plugins.toml`), NestForge imports
Alloy, and each repository has its own CI.

## Schedule

| Dates | Work |
|---|---|
| 11-10 to 11-13 | CI green on alloy; umbrella repository; bench requests filed; math kernel ladder |
| 11-13 to 11-20 | E1 on one machine, then the other two; E2 from its results |
| 11-17 to 11-24 | E3; E4 |
| 11-20 to 12-01 | writing: Sections 3-6 first, evaluation as numbers arrive; abstract on 12-01 |
| 12-01 to 12-07 | figures final, D-style cold read, artifact README |
