# ICS'27 plan: Alloy

Date: 2026-11-10. Extends [RESUBMISSION_PLAN.md](RESUBMISSION_PLAN.md) (10-12); where the two differ, this file wins.
Target: ICS 2027, abstract 2026-12-01, paper 2026-12-07. The official call was not found online on 11-10 (ICS'26
cycle 1 had its abstract deadline on 2025-12-09), so the dates are still an assumption. 27 days remain.

## Where the code stands

| Repo | Branch, commit | State on 11-10 |
|---|---|---|
| alloy | `main` `0a147b8` | CI green at `6e9f151` |
| HPCAgent-Bench | `release-v0.5.0` `5ac6de681` | pins dace `d181c006b`, alloy `0a147b8`, NestForge `6a8c675`; PR #172 CI |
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

Revised 11-10 evening. The framing is sound; the evidence is missing. The 11-02 review ran 12 LLR40 kernels through
Alloy as a DaCe backend: outputs matched, but Alloy was mostly not faster than `dace_cpu_canon`, and builds took 10 to
300 s against 1 to 3 s. "Profiled never loses" is a guarantee, not a result. So a pilot decides the scope first.

All arms run as HPCAgent-Bench flavors or packets: inputs, grading and statistics are the bench's. Statistics: paired
geomean with bootstrap CI through `hpcagent_bench.stats`. Pins: bench `release-v0.5.0` tip, dace extended as the bench pins it,
Alloy at the bench's plugin pin (11-11: `de16d5a` or later, which has `alloy_none`).

### P0: pilot (11-11 to 11-13, this machine; go/no-go 11-14)

Question: does profiled Alloy beat plain `dace_cpu_canon` by a margin worth a paper, on enough kernels, at a search
cost a reader accepts?

- Machine: this laptop (AMD Ryzen 7 8845HS, Zen 4, AVX-512, 8 cores / 16 threads, 12 GB). Not a paper machine; the
  pilot only decides scope.
- Kernels: LLR40 (`hpcagent_bench/tags/llr40.txt`, 40 kernels), C, preset of the canon sweep.
- Arms, all graded by one judge on the same draws: `dace_cpu_canon_alloy_none` (DaCe's default rendering, the
  baseline; Alloy `de16d5a`), `dace_cpu_canon_alloy_speculative`, `dace_cpu_canon_alloy_profile`.
- Run: `alloy-paper/experiments/pilot-p0/run.sh [OUT]` (README beside it). It syncs the bench, installs the Alloy
  plugin at the bench's pin, runs `hpcagent-bench tune` over the three arms and LLR40 (`--jobs 2`, episodes on
  disjoint core slices, grading queued and run one submit at a time), and writes `OUT/summary.md`: the per-kernel
  table and the five checks below. `KERNELS=tsvc_2_vpv,atax` is a smoke subset. Run it alone on the box.
- Record per kernel: speedup over `dace_cpu_canon` (both modes), correct or not, search seconds (build + time), the
  winning axis (compiler, FP level, emission knob, tail, fission), and whether speculative picked the profiled winner.
- Go if all hold (thresholds proposed 11-10, not yet agreed with the user): profiled geomean over `dace_cpu_canon` >= 1.15x; >= 10 of 40 kernels at >= 1.3x; no wrong answer;
  median search <= 120 s per kernel; speculative regret (`t_spec / t_prof`) geomean <= 1.10.
- No-go: target the next ICS'27 cycle if one is announced (ICS'26 had a February cycle), and spend December on what
  the pilot shows is missing (likely: per-scope timing inside the program, pruning, the winning axes).
- Fallback if `tune` or the flavors break: `~/.cache/alloy-review-scratch/llr40/one.py KERNEL OUT` (DaCe default vs
  Alloy speculative vs Alloy with the manifest, same draw, outputs compared; timing is Python-side and coarser).

### E1: Alloy as a DaCe backend (no model), after a go

| Arm | Flavor |
|---|---|
| ref | upstream C, each compiler; best per kernel |
| dace | `dace_cpu_canon` |
| spec | `dace_cpu_canon` + Alloy speculative |
| prof | `dace_cpu_canon` + Alloy profile |

Corpus: LLR track (151 TSVC-2 and 100 extensions, reported apart) and `cloudsc_*`; a held-out NPBench slice only if
time allows, fixed before the first run. Machines, cut from three to two: CSCS GH200 (Grace, NEON and SVE2; in
`experiments.toml` as `hardware.gh200`) and one x86 server with AVX-512. The EPYC (AVX2) run is the first thing
dropped. Launch: `experiments/studies/alloy-llr40.md` (`submit.sh`, two nodes per setup); every ssh asks first.
Metrics: speedup over ref and over dace, win/tie/loss with a noise band (bench #171), regret, top-1 and top-5 hit
rate, search seconds, winning axis per scope (bench #170), vectorized loops from remarks.

Missing before E1 can run: the `ref` arm as a bench flavor (upstream C, best compiler per kernel). Request it on the
bench or build it from the canon sweep's compiled baseline column.

### E2: what the matrix changes

Leave-one-axis-out on the E1 winners (compiler, FP level, emission knobs, tail policy, fission). For four to six
kernels where the pick flips between the two machines: the hot loop before and after, disassembled from the
artifact's objects. Runs from E1's records; no new launches beyond the ablation builds.

### E3: Alloy as an agent tool (LLR40), reduced

| Arm | Packet |
|---|---|
| none | numpy spec, no tool |
| isa | `alloy-isa` (skill only) |
| prof | `alloy-profile` |

One model, three seeds (was two models and four arms; `spec` dropped, it adds a column and no question). Metrics:
score, solved rate, tokens, dollars, tool calls. Figure: score on X, cost on Y, one row of panels. Runs disjoint from
the HPCAgent-Bench paper. If E1 is late, E3 becomes one paragraph or leaves.

### E4: math kernels

Per function: accuracy against cost over the ladder (`strict`, `relaxed`, `mid1` to `mid3`, `fast`), with libm and
libmvec as points on the same axes; `python -m alloy.isa time <isa> all <dtype> --json` gives the records, measured on
a quiet machine (the 11-10 timings were taken on a loaded box). SVML and SLEEF only if installed on the E1 x86 node.
Then the effect inside the LLR and CloudSC kernels that call a transcendental. Errors: exhaustive for one-argument
f32 (63 kernels), sampled otherwise.

### Paper order

Lead with selection quality (regret, winning axis per scope, what flips between machines), then the speedup, then
the infrastructure (discovery, ISA table, math ladder). The agent study is secondary.

### Cut line

11-24: GPU axes and the C-snippet input leave. E3 leaves unless E1 is complete on both machines.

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
| 11-10 | done: CI green on alloy and NestForge; pins bench `5ac6de681`, dace `d181c006b`; umbrella repository; math ladder |
| 11-11 to 11-13 | P0 pilot on this machine; the `ref` flavor; ICS'27 call checked |
| 11-14 | go/no-go |
| 11-14 to 11-21 | E1 on GH200 and the x86 server; E2 from its records |
| 11-18 to 11-24 | E4; E3 if E1 is done |
| 11-20 to 12-01 | writing: Sections 3-6 first, evaluation as numbers arrive; abstract on 12-01 |
| 12-01 to 12-07 | figures final, D-style cold read, artifact README |
