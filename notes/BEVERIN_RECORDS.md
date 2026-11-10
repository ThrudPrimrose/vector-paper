# Records from Beverin (CSCS), 2026-11-11

Taken by `alloy` at `bef52a6` (branch of `main` `de16d5a`), bench venv of `release-v0.5.0`, one exclusive node per job.
Raw files: `/capstor/scratch/cscs/ybudanaz/x86_64/alloy-pilot/runs/isa-20261111/` (copy them into the artifact before
they are cited). Two node types: `mi300` (AMD Instinct MI300A, Zen 4, AVX-512) and `mi200` (AMD EPYC 7A53, Zen 3, AVX2).

## Instruction-set table gate (`python -m alloy.isa validate`)

| Node | Entries, tiers and kernels | Executed and passed | Failed | Not executable on the host |
|---|---|---|---|---|
| mi300 (AVX2 + AVX-512) | 1115 | 554 | 0 | 561 |
| mi200 (AVX2) | 1115 | 294 | 0 | 821 |

The 561 entries that no Beverin node executes are the NEON and SVE rows; no emulator was run here. The count of rows
whose first version was wrong is history that these runs do not show.

## Math kernels (`python -m alloy.isa time <isa> all <dtype> --json`)

19 functions, each with its ladder (`strict`, `relaxed`, `mid3` to `mid1`, `fast`, where a rung exists) and the two
library calls (scalar libm, libmvec through the compiler). Nanoseconds per element of `y[i] += f(x[i])` over 4096
elements, best of 9 reps of 1024 passes after a warm-up rep, the process pinned to one core. Two full repeats differ
by 0.1% in the median (largest single difference 13% for f64, 30% for f32).

The first records of the night, taken with 64 passes per rep and no pinning, were not monotone along the ladder (a
relaxed kernel slower than its strict one); `bef52a6` lengthens the rep. Only the `time2-*` files are usable.

Speedup of each rung over the library call the compiler makes of the same loop (libmvec, or scalar libm where
libmvec has no entry), geomean over the functions:

| Node, ISA, type | strict | relaxed | mid1 | fast |
|---|---|---|---|---|
| mi300, AVX-512, f64 | 1.28 | 1.49 | 1.70 | 2.12 |
| mi300, AVX-512, f32 | 1.41 | 1.81 | 1.71 (10 functions have the rung) | 2.12 |
| mi300, AVX2, f64 | 1.16 | 1.40 | 1.66 | 2.10 |

The relaxed rung measures at most 3.6 ulp (f64, `tan`) and is at least as fast as libmvec on every AVX-512 f64 function (minimum 1.00x); the
strict rung loses to libmvec on some functions (minimum 0.80x). Per function, mi300, AVX-512:

```

runs/isa-20261111/time2-mi300-avx512-f64-r1.json: 19 functions
  function     strict  relaxed     mid3     mid2     mid1     fast  libmvec     libm   relaxed ulp
  sin            0.82     0.53        -     0.49     0.45     0.37     0.68     8.20   1.611
  cos            0.95     0.59        -     0.55     0.51     0.44     0.76     8.31   1.617
  tan            1.25     0.98     0.89     0.84     0.75     0.63     1.00     9.25   3.604
  exp            0.68     0.59     0.55     0.47     0.43     0.39     0.74     5.15   0.8784
  exp2           0.56     0.48     0.44     0.36     0.33     0.29     0.61     3.80   0.9717
  exp10          0.62     0.53     0.49     0.41     0.39     0.33     0.72     9.49   1.025
  expm1          0.77     0.62     0.58     0.53     0.49     0.45     0.95     5.57   1.655
  log            0.63     0.55     0.51     0.47     0.45     0.42     1.02     4.14   0.8379
  log2           0.68     0.59     0.56     0.53     0.50     0.48     0.67     4.69   1.225
  log10          0.74     0.65     0.61     0.57     0.53     0.49     0.69     6.58   1.144
  log1p          0.84     0.74     0.71     0.69     0.67     0.65     0.80     6.31   0.8774
  pow            2.26     1.99     1.47     1.27     1.15     1.05     3.84     9.97   1.35
  fmod           0.34     0.33        -        -        -     0.30        -     5.76   0
  atan           1.16     1.10     1.00     0.84     0.71     0.62     1.12     8.14   1.326
  asin           0.84     0.80     0.71     0.63     0.56     0.54     1.08     5.80   2.013
  acos           0.95     0.90     0.81     0.72     0.64     0.57     1.12     6.52   1.09
  sinh           1.25     1.13     1.09     0.95     0.87     0.83     1.39    12.17   1.58
  cosh           0.86     0.79     0.74     0.66     0.61     0.57     0.79     7.44   1.249
  tanh           0.94     0.89     0.85     0.80     0.76     0.72     1.87    11.17   2.01
  strict   over the library call: geomean 1.28x over 19 functions, min 0.80x
  relaxed  over the library call: geomean 1.49x over 19 functions, min 1.00x
  mid3     over the library call: geomean 1.42x over 16 functions, min 1.06x
  mid2     over the library call: geomean 1.57x over 18 functions, min 1.16x
  mid1     over the library call: geomean 1.70x over 18 functions, min 1.19x
  fast     over the library call: geomean 2.12x over 19 functions, min 1.22x

runs/isa-20261111/time2-mi300-avx512-f32-r1.json: 19 functions
  function     strict  relaxed     mid3     mid2     mid1     fast  libmvec     libm   relaxed ulp
  sin            0.35     0.19        -        -     0.17     0.16     0.29     3.54   1.8
  cos            0.42     0.22        -        -     0.20     0.18     0.33     3.54   1.79
  tan            0.47     0.32        -     0.30     0.28     0.24     0.38     9.53   2.753
  exp            0.25     0.20        -        -     0.18     0.16     0.35     3.52   0.8903
  exp2           0.18     0.13        -        -        -     0.11     0.27     3.25   2.107
  exp10          0.23     0.16        -        -        -     0.13     0.41     3.52   2.188
  expm1          0.29     0.21        -        -        -     0.19     0.38     5.57   1.565
  log            0.28     0.20        -        -        -     0.19     0.35     3.52   0.9108
  log2           0.28     0.23        -        -        -     0.22     0.24     2.98   1.374
  log10          0.30     0.23        -        -        -     0.22     0.23     5.70   1.404
  log1p          0.36     0.27        -        -        -     0.26     0.41     6.46   0.9711
  pow            0.90     0.78        -     0.51     0.46     0.45     1.91     4.35   1.303
  fmod           0.14     0.13        -        -        -     0.12        -     5.76   0
  atan           0.30     0.28     0.26     0.24     0.22     0.20     0.39     5.25   1.391
  asin           0.25     0.23        -        -     0.22     0.20     0.39     4.61   2.364
  acos           0.29     0.27        -        -     0.25     0.24     0.42     4.94   1.127
  sinh           0.45     0.39        -        -     0.35     0.33     0.35    11.82   1.619
  cosh           0.31     0.28        -        -     0.26     0.24     0.35     6.38   1.357
  tanh           0.34     0.32        -        -        -     0.30     0.41    10.92   2.61
  strict   over the library call: geomean 1.41x over 19 functions, min 0.78x
  relaxed  over the library call: geomean 1.81x over 19 functions, min 0.90x
  mid3     over the library call: geomean 1.50x over 1 functions, min 1.50x
  mid2     over the library call: geomean 1.96x over 3 functions, min 1.24x
  mid1     over the library call: geomean 1.71x over 10 functions, min 0.99x
  fast     over the library call: geomean 2.12x over 19 functions, min 1.05x
```

## Pilot P0

Runs on Beverin `mi300`, 24 cores per arm, bench `c9ceb9f63` (dace `c6dc4b695`), Alloy `dec6875`:
`runs/full-20261111/{canon,parallel,autoopt,ref}`. Nine Alloy arms (reference, profile, speculative on each of
`dace_cpu_canon`, `dace_cpu_parallel`, `dace_cpu_autoopt`) and the compiled C columns (`cc`, `cc_llvm`, and their
auto-parallel variants) for the best-compiler reference. The run of 11-10 is void for speed: every grade ran at
preset S and the profile mode timed no candidate. Numbers are added here when the runs end.
