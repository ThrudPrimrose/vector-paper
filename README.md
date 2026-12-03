# vector-paper

LaTeX sources of the ICS'27 Alloy paper and its terminology lint; nothing else. `ICS26_Vector/` holds the paper (the
folder keeps its ICS'26 name). Its scripts (the running-example check, the draw.io generators and sources), their tests
and CI, and the notes (ICS'26 reviews, resubmission plan) live in alloy-workspace: `paper-tools/` and `notes/paper/`;
the terminology lint lives here in `ICS26_Vector/tools/`. The rejected ICS'26
submission ("The Data Must Flow", 1 reject, 3 weak accepts) is the tag `archive/ics26`.

| Path | What |
|---|---|
| [ICS26_Vector/](ICS26_Vector/) | ICS'27 LaTeX: `make` builds `main.pdf`, `make review` the anonymous `alloy-ics27-review.pdf`, `make check-terms` the terminology lint |

## Related repositories

| Repo | Visibility | Role |
|---|---|---|
| [ThrudPrimrose/vector-paper](https://github.com/ThrudPrimrose/vector-paper) | private | this repo |
| [ThrudPrimrose/alloy](https://github.com/ThrudPrimrose/alloy) | - | per-region speculative codegen: sweep, verify, time, link the best per region |
| [ThrudPrimrose/vector-paper-artifacts](https://github.com/ThrudPrimrose/vector-paper-artifacts) | private | TSVC-2 audit, compiler surveys, CloudSC Fortran nests, ICS'26 records |
| [ThrudPrimrose/VectraArtifacts](https://github.com/ThrudPrimrose/VectraArtifacts) | public, archived | the ICS'26 artifact |
| [spcl/NestForge](https://github.com/spcl/NestForge) | public | agentic harness; stage 6 (variants) is Vectra's search, stage 7 is compiler-remark feedback |
| [spcl/HPCAgent-Bench](https://github.com/spcl/HPCAgent-Bench) | public | LLR track (251 kernels: 151 TSVC-2 with upstream `restrict` + 100 extensions), LLR40 focus roster, CloudSC kernels, paired-arm statistics |
| [spcl/dace](https://github.com/spcl/dace) `extended` | public | canonicalize + vectorize passes, CPU codegen knobs (`compiler.cpu.codegen_params`) |
| [ThrudPrimrose/mpr-paper](https://github.com/ThrudPrimrose/mpr-paper) | private | MPR / CPF paper (separate thread) |
| [ThrudPrimrose/ICLR26Reproducibility](https://github.com/ThrudPrimrose/ICLR26Reproducibility) | - | LLR40 agent-run data and figure scripts |

## Review documents (Google Docs, private)

- [ICS'26 reviews, rebuttal, post-rebuttal](https://docs.google.com/document/d/1zCLjK5GxzEU9DHcbMKxm67mMYrCH7zgawjueOIf79VY/edit?usp=sharing)
- [Consolidated report V2: Vectra / canonicalization / MPR](https://docs.google.com/document/d/1LJbNByY1py-dgurNkjRCf8SmrBNTunyvQL0ba6rc3cQ/edit?usp=sharing)
