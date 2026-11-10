# Alloy resubmission plan

Date: 2026-10-12 (replaces the 10-06 Vectra plan). Inputs: ICS'26 draft, [review summary](ICS26_REVIEWS.md)
(1 reject, 3 weak accepts), [consolidated report V2](https://docs.google.com/document/d/1LJbNByY1py-dgurNkjRCf8SmrBNTunyvQL0ba6rc3cQ/edit?usp=sharing),
[Alloy](https://github.com/ThrudPrimrose/alloy), HPCAgent-Bench LLR track, DaCe `extended` CPU codegen knobs.

## Verdict

Resubmittable as a new paper, not as the ICS'26 paper with fixes. The old novelty ("try transformed variants,
keep the fastest") is thin, and three of its four named transformations fail D's check. The new paper is Alloy:
general-purpose speculative code generation, used three ways (a compiler backend, a static heuristic, an agent
tool), on clean baselines.

## Positioning

Working title: *Alloy: Speculative Code Generation as a Compiler Backend and as an Agent Tool*.

1. **Per-region speculative compilation.** Python (dace frontend) -> SDFG -> regions (one translation unit and
   one `.a` per top-level nest). Per region: sweep rendering candidates, verify on fuzzed inputs, time inside the
   whole program, link the best per region (alloy-full). Baseline = upstream source with its `restrict`, best
   compiler per kernel.
2. **Search space as axes, by how much checking each needs.**
   - *Neutral emission knobs* (`compiler.cpu.codegen_params`): `loop_access_form`, `heap_ptr_restrict`,
     `const_scalar_abi`, `decl_placement`, `index_ctype` + `loop_index_type`, `scalar_init_style`. Semantics-neutral
     by construction: a variant needs only a timing. Answers Gong et al. OOPSLA'18 with an enumerable axis.
   - *Toolchain*: rendering (C23 / C++20) x compiler (gcc, clang) x FP level (strict, contract, noerrno, reassoc,
     fast), each FP level with its own verification test (exact or band).
   - *GPU, where a kernel has more than one backend or flag to choose from*: nvcc vs clang-cuda, hipcc vs raw
     clang AMDGPU, block dimensions, `__launch_bounds__`, `-use_fast_math`.
3. **Three uses of one search.** (a) Deterministic backend: never slower than DaCe default, since the reference is a
   candidate. (b) Heuristic mode: pick from the generated code alone, no runs. (c) Agent tool: the agent writes
   Python and calls Alloy; Alloy owns the representation details agents waste turns on. Distinct from VecTrans and
   LLM-Vectorizer (the model writes the low-level rewrite) and from Deo et al. (better remarks).

What to drop: math-library study (one sentence), microbenchmark claim, loop unswitching, Fig. 4 as flagship,
SoftHier, the "scientists resist restrict" argument.

## Work plan

### Phase 0: Python -> SDFG -> variants, plus the skill

Built: per-region sweep, verification, timing, linking, report. Missing:

1. Smoke run on 3 LLR kernels: sequential `for` loops as regions, manifests without `fuzzed` fall back to presets.
2. Batch driver over the 251 LLR kernels (cluster, one job per kernel).
3. Aggregate table: per-kernel speedup, win/tie/loss, paired geomean + CI.
4. Baseline (b): best compiler on upstream C, `restrict` kept.
5. Alloy skill: input rules (dace-frontend Python, `dace.symbol` sizes), CLI call, how to read the report.

### Experiment 2 (first): Alloy as a speculative DaCe backend

| Arm | What |
|---|---|
| a | upstream C, each compiler |
| b | best of (a) |
| c | DaCe default codegen |
| d | alloy-full |

Corpora: LLR full track (151 TSVC-2 + 100 extensions, reported separately), CloudSC (5 Fortran nests + bench
`cloudsc*`), held-out NPBench/PolyBench slice never used while building Alloy. Metrics: speedup over (b) and (c),
winning axes per region, vectorized loops from remarks, search cost in compile + run seconds.

### Experiment 3: heuristic mode (no runs)

Pick per region from the builds alone, then compare against experiment 2's timed winner.

- CPU: vectorized loops (remarks), packed vector instruction share in the hot loop (`objdump`), spills, gathers vs
  contiguous loads, `llvm-mca` throughput of the innermost loop.
- GPU: occupancy from `ptxas -v` / clang resource usage (registers, shared memory), spills, instruction count.
- FP level: a region with a reduction or scan gets `reassoc`; without one, `fast` unless inputs can be NaN/Inf
  (then `noerrno` + `contract`). The pick is still verified; a failure falls back one level.
- Metrics: regret `t_pick / t_best`, hit rate. Expected weak spot: memory-bound kernels.

### Experiment 1: Alloy as an agent tool (HPCAgent-Bench, LLR40)

| Arm | What |
|---|---|
| f | agent from the numpy spec, no tool |
| g | agent starts with the Alloy report of the dace version, calls Alloy on its own Python at will |
| g' | as (g), heuristic mode per call (seconds, not minutes) |

Metrics: speedup, solved rate, tokens, dollars, tool calls, dace-frontend rejections of agent Python. Open: the
graded submission (alloy-full `.so` behind a C++ adapter); keep runs disjoint from the HPCAgent-Bench paper.

### Later: C-snippet input

Pluto-style subset translated to the Python input (pycparser): arrays, `for`, `if`, libm calls; no `struct`,
`while`, pointer arithmetic; `restrict` required; C integer division and modulo. Multi-dimensional arrays required:
linearized `a[i*N+j]` is rejected with an error naming the access.

## HPCAgent-Bench integration (2026-10-19)

Experiment 2's arms run as bench optimizer flavors, so every result uses the bench's judge, inputs and statistics.

- Flavors (branch `registry-flavor-composition`, pushed): `dace_<cpu|gpu>_<canon|parallel|autoopt>_alloy_<profile|heuristic>`,
  12 in total, each against its stage alone (`dace_<arch>_<stage>`). A stage that fails (often AutoOpt) is recorded
  as that stage's failure, not fixed. Alloy submits a `library`, so these run in `any` source mode.
- Target release: bench v0.2.1 for CPU, v0.3 for GPU (needs Alloy's GPU axes).
- Timing inside a phase uses no new judge route. Per region and candidate, Alloy submits a stub library with the
  kernel's exact signature whose body runs the prefix regions (best so far), then that candidate. The stub is timed
  with `/profile`: `linuxperf` elapsed time on CPU, the sum of the region's kernels from `nsys`/`rocprofv3` on GPU.
  The judge already syncs devices and OpenMP tasks before the timing stops (`native_call.settle_hook`). One `/score`
  of the full linked `best/` library runs after all phases, then `/submit`. The prefix is the same for every
  candidate of a region, so rankings hold; report the Kendall tau between stub and `/score` rankings.
- Open on the Alloy side: move `alloy/bench.py` into the bench (one-way dependency), device-aware
  `pipeline_sdfg`, heuristic mode (experiment 3).

## Template

`ICS26_Vector/` builds with `make` (arXiv: named authors, no venue metadata) and `make submission` (ICS '27:
anonymous review format, Atlanta metadata), same as `mpr-paper`. acmart v2.16 and `ACM-Reference-Format`. The
ICS'27 call is not out yet; the 10-page body limit is assumed from earlier ICS calls. Build note: TeX Live's
`latexminted` 0.6.0 fails under Python 3.14; `uv tool install latexminted==0.6.0 --python 3.13` (0.7.x needs
minted.sty >= 3.8) puts a working one first on PATH.

## Artifact

The artifact is Alloy plus HPCAgent-Bench, with the leftovers in
[vector-paper-artifacts](https://github.com/ThrudPrimrose/vector-paper-artifacts) (private until submission).
`VectraArtifacts` is archived on GitHub (read-only); its full local tree, including untracked results, is in
`~/Work/archive/VectraArtifacts_full_2026-10-19.tar.zst`.

| Vectra piece | Becomes |
|---|---|
| TSVC-2 grid, `tsvc_2_5` corpus | bench LLR track (covers TSVC-2, TSVC-2.5 and more) |
| CloudSC loop nests | bench `cloudsc_*` kernels; Fortran originals in `vector-paper-artifacts/cloudsc/` |
| TSVC-2 parallelization audit | `vector-paper-artifacts/audit/` + parser; becomes dedicated tests (below) |
| compiler surveys, flag tables | `vector-paper-artifacts/docs/`; the flags feed Alloy's `configuration_matrix.toml` |
| ICS'26 CloudSC runtimes and scripts | `vector-paper-artifacts/ics26_results/` (record only) |
| SQLite DB + plotting | bench results DB + `hpcagent_bench.stats` |
| intrinsics variants (`*_vec_v*`) | dropped; a DaCe vectorize axis in Alloy only if experiment 2 asks for it |

Dedicated audit tests: per TSVC-2 kernel, the audit's "parallel in principle" and "DaCe status" columns against
what canonicalize produces today (Map / Reduce / Scan / sequential loop), and, for the heuristic mode, against the
FP level and vectorization Alloy picks. A changed verdict fails the test with the kernel named, so the audit stays
current as passes land.

## Venue

| Venue | Deadline | Fit |
|---|---|---|
| **ICS 2027** (FCRC Atlanta) | abstract 2026-12-01, paper 12-07 | recommended: same community, author-revision window Feb 11-23 |
| CGO 2028 / Euro-Par / PACT / SC 2027 | 2027 | fallbacks |

ICS reviewer D may return. Every D point needs a visible answer in the text.

## Relation to NestForge

NestForge imports Alloy; Alloy never imports NestForge. NestForge stage 6 (variants) and stage 7 (remarks) call
Alloy. This paper owns the search, the heuristic mode and the agent-tool result; the later NestForge paper cites
Alloy and owns scopes, placement and the full agent loop. Keep the LLR40 agent runs disjoint or clearly shared to
avoid double counting with the HPCAgent-Bench paper.

## Timeline (to 2026-12-07)

| Weeks | Work |
|---|---|
| 1 | phase 0 |
| 2-3 | experiment 2, one platform first, then Xeon (AVX-512), EPYC (AVX2), Grace (NEON/SVE2) |
| 3-5 | experiment 3, CPU then GPU |
| 4-6 | experiment 1 |
| 6-8 | writing: every listing compiled from source, contribution-vs-DaCe table, related work, D-style cold read |

## Risks

- Knob gains inside the noise floor for most kernels. Then the claim is "neutral knobs flip decisions on N
  kernels, and selection is cheap", not a big geomean.
- Agent Python outside the dace frontend's subset; measured, not hidden.
- Agent arm cost. Reuse LLR40 runs where the arm setup matches.
- Novelty overlap with VecTrans (TSVC, LLM rewrites). Compare on its 51 kernels if feasible.

## Prior work to cite

- Gong et al., OOPSLA'18, source-level loop transformations and compiler stability (already cited as `mutations`).
- VecTrans, [arXiv:2503.19449](https://arxiv.org/abs/2503.19449).
- LLM-Vectorizer, CGO'25, [arXiv:2406.04693](https://arxiv.org/abs/2406.04693).
- Deo, Campanoni, McMichen, AI Coding Agents Need Better Compiler Remarks, [arXiv:2604.13927](https://arxiv.org/abs/2604.13927).
- AutoVecCoder, [arXiv:2605.17978](https://arxiv.org/abs/2605.17978).
- Pluto (Bondhugula et al.) for the C-snippet subset.
- Siso et al., Maleki et al., Callahan et al. (TSVC lineage, already cited).
