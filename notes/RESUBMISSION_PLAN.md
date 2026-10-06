# Vectra resubmission plan

Date: 2026-10-06. Inputs: ICS'26 draft, [review summary](ICS26_REVIEWS.md),
[consolidated report V2](https://docs.google.com/document/d/1LJbNByY1py-dgurNkjRCf8SmrBNTunyvQL0ba6rc3cQ/edit?usp=sharing),
NestForge stages 6-7, HPCAgent-Bench LLR track, DaCe `extended` CPU codegen knobs.

## Verdict

Resubmittable, but not as the ICS'26 paper with fixes. The old novelty ("try transformed variants, keep the
fastest") is thin, and three of its four named transformations fail D's check. A new paper can stand on three
claims the old one lacked: a clean baseline, a larger and partly provably neutral search space, and a measured
role as a tool for agents.

## Positioning

Working title: *Vectra: Representation Search for Auto-Vectorization, as a Deterministic Pass and as an Agent Tool*.

1. **Representation sensitivity, measured on clean baselines.** Same semantics, different emitted C++, different
   vectorizer decision. Baseline = upstream source with its `restrict`, best compiler per kernel. Evidence =
   compiler remarks (vectorized-loop counts) plus time.
2. **Search space as three axes, by how much checking each needs.**
   - *Neutral emission knobs* (DaCe `compiler.cpu.codegen_params`): `const_scalar_abi` (by_ref vs by_value),
     `index_ctype` (int32/int64), `heap_ptr_restrict`, `loop_index_type`, `loop_bound_cmp` (lt/ne),
     `loop_access_form` (indexed/pointer walk), `inline_full_array_nsdfg`, `split_nsdfg_translation_units`,
     `index_fn_qualifier`, `decl_placement`, `scalar_init_style`, `const_init`. Semantics-neutral by construction,
     so a variant needs no proof, only a timing. Measured signs already flip by compiler (schema notes:
     gcc/gather -26% vs clang/stencil +12% for `index_ctype`). This directly answers Gong et al. OOPSLA'18
     with a controlled, enumerable axis.
   - *Semantics-preserving rewrites*: canonicalize + vectorize passes (branch normalization, untiling, scan and
     reduction lifting, gather restructuring). Checked against the Python oracle.
   - *Toolchain*: compiler x FP mode (strict-ieee, contract-fma, fast-math) x cost model, as NestForge stage 6
     already sweeps, with object dedup.
3. **Vectra as an agent aide.** Same search, two entry points: a deterministic pass (no model, never slower
   than the input since the input is a candidate) and a tool an agent calls (`vectra_sweep(kernel)` returning the
   winner, the per-axis deltas and the remarks that changed). The agent edits algorithm and loop structure; Vectra
   handles the representation details agents waste turns on. Distinct from VecTrans and LLM-Vectorizer (the model
   writes the rewrite) and from Deo et al. (better remarks): here the model never writes the low-level form.

### Pipeline: numpy first, agent second

1. Numpy -> SDFG -> canonicalize. Rewrites act here, on the whole program, because they move kernel boundaries.
2. Per kernel: sweep knobs x toolchain on DaCe's emitted C++. Cache by kernel content hash.
3. The agent starts from the Vectra-best C++ of each kernel and sees the candidates: per kernel the top variants,
   which knobs mattered and with which sign, and the remarks of loops still not vectorized. Not the full grid.
4. After each agent edit only the toolchain axis applies (knobs shape DaCe output, not agent C); stage 6 reruns it.

Multi-kernel caveats: agent fusion/fission invalidates cached sweeps (re-sweep changed hashes only); per-kernel
winners are timed in isolation, so the composed program is always re-timed and re-checked; FP mode chosen per
kernel can accumulate error, so tolerance is checked at program level; per-kernel compiler choice may mix
libgomp and libomp in one process, so pin one OpenMP runtime.

`ptr_increment` (`loop_access_form`) already covers the inner sequential loop of an OpenMP map with per-thread
cursors (test added on `ptr-increment-in-parallel`, DaCe `extended`). Its schema says no speedup is expected
since LLVM canonicalizes both forms; sweep it anyway, since GCC and oneAPI may not.

What to drop: math-library study (one sentence), microbenchmark claim, loop unswitching, Fig. 4 as flagship,
SoftHier (one retargetability paragraph at most), the "scientists resist restrict" argument.

## Evaluation

| Corpus | Use | Note |
|---|---|---|
| HPCAgent-Bench LLR, 151 TSVC-2 | main sweep | upstream `restrict` kept |
| LLR, 100 non-TSVC extensions | main sweep | report separately |
| CloudSC: 5 Fortran loop nests (VectraArtifacts) + bench `cloudsc*` kernels | application | Fortran baseline with flang/gfortran/ifx |
| Held-out slice (NPBench/PolyBench kernels never used while developing the passes) | overfitting check | answers the "tuned on TSVC" risk in report V2 |
| LLR40 roster | agent study | reuse paired-arm stats of HPCAgent-Bench |

Arms per kernel: (a) upstream source, each compiler; (b) best of (a); (c) DaCe default output; (d) Vectra
knobs only on DaCe output; (e) Vectra knobs + rewrites; (f) agent alone from numpy; (g) agent starting from
Vectra-best C++ with the candidate report. (c) vs (d)/(e) shows Vectra improving DaCe's own output. Metrics: speedup over (b) with paired geomean and bootstrap
CI, win/tie/loss counts, vectorized loops from remarks, search cost in compile+run seconds, and for (f)/(g)
tokens, dollars and failed submissions. Platforms: Xeon (AVX-512), EPYC (AVX2), Grace (NEON/SVE2). GCC, LLVM,
oneAPI, NVHPC where present.

The headline question for (f) vs (g): does the Vectra start raise solved rate or lower cost at equal speedup?
A null result is still reportable if (e) alone is competitive with (f).

## Venue

| Venue | Deadline | Fit |
|---|---|---|
| IPDPS 2027 | abstract 2026-10-01 (passed), paper 10-08 | out unless the abstract was registered |
| **ICS 2027** (FCRC Atlanta) | abstract 2026-12-01, paper 12-07 | recommended: same community, author-revision window Feb 11-23 |
| CGO 2027 | both rounds passed | next is CGO 2028 |
| Euro-Par / PACT / SC 2027 | early-mid 2027 | fallbacks |

Report V2 lists IPDPS 2027 as Rabat, April, paper due Oct 9. The live CFP says Seattle, June 1-5, abstract
Oct 1. Trust the CFP.

ICS reviewer D may return. Every D point needs a visible answer in the text.

## Relation to NestForge

Vectra = NestForge stage 6 (variants) + stage 7 (remarks), extended with the knob and rewrite axes. Vectra paper
owns the search and the agent-tool result; the later NestForge paper cites Vectra for stage 6 and owns scopes,
placement and the full agent loop. Keep the LLR40 agent runs disjoint or clearly shared to avoid double counting
with the HPCAgent-Bench paper.

## Timeline (to 2026-12-07)

| Weeks | Work |
|---|---|
| 1-2 | knob axis wired into stage 6; clean baselines (a)/(b) on LLR + CloudSC; one platform first |
| 2-4 | full sweep three platforms; remarks table; held-out slice |
| 3-5 | agent arms (f)/(g) on LLR40 |
| 5-7 | rewrite in ICS format; every listing compiled from source; contribution-vs-DaCe table; related work |
| 7-8 | cold read by a coauthor hunting D-style errors; anonymize artifact |

## Risks

- Knob gains may sit inside the noise floor for most kernels. Then the claim is "neutral knobs flip decisions
  on N kernels, and selection is cheap", not a big geomean.
- Canonicalization passes were tuned on TSVC kernels by name. Held-out slice is mandatory.
- Agent arm cost. Reuse LLR40 runs where the arm setup matches.
- Novelty overlap with VecTrans (TSVC, LLM rewrites, 1.77x on 51 unvectorized kernels). Compare on the same
  51 kernels if feasible.

## Prior work to cite

- Gong et al., OOPSLA'18, source-level loop transformations and compiler stability (already cited as `mutations`).
- VecTrans, [arXiv:2503.19449](https://arxiv.org/abs/2503.19449).
- LLM-Vectorizer, CGO'25, [arXiv:2406.04693](https://arxiv.org/abs/2406.04693).
- Deo, Campanoni, McMichen, AI Coding Agents Need Better Compiler Remarks, [arXiv:2604.13927](https://arxiv.org/abs/2604.13927).
- AutoVecCoder, [arXiv:2605.17978](https://arxiv.org/abs/2605.17978).
- Siso et al., Maleki et al., Callahan et al. (TSVC lineage, already cited).
