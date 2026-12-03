#!/usr/bin/env python3
"""Terminology lint for the ICS '27 Alloy paper.

Policy (checked by this script):
  1. Use established terms; do not coin new jargon.
  2. Do not compress established terms into compound shorthand, and do not
     reuse an established term for a different concept.
  3. Define every coined term at first use; never use it earlier.

Usage: python3 tools/check_terminology.py    (from ICS26_Vector/ or repo root,
or via: make check-terms)
Exits 0 when the paper passes, 1 with a list of violations otherwise.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

# --------------------------------------------------------------------------
# Input handling
# --------------------------------------------------------------------------

def find_root() -> Path:
    here = Path(__file__).resolve()
    for base in (here.parent.parent, here.parent.parent.parent):
        if (base / "main.tex").exists() and (base / "draft_ics27.tex").exists():
            return base
    sys.exit("check_terminology.py: run from ICS26_Vector/ or the repository root")


def _blank(match: re.Match) -> str:
    """Replace a match with spaces so line and column numbers survive."""
    return " " * len(match.group(0))


def strip_comments(text: str) -> str:
    return re.sub(r"(?<!\\)%.*", _blank, text)


def strip_texttt(text: str) -> str:
    """Blank out \\texttt{...} (code identifiers) so acronym scans see prose only."""
    return re.sub(r"\\texttt\{(?:[^{}]|\{[^{}]*\})*\}", _blank, text)


def strip_descriptions(text: str) -> str:
    """Blank out \\Description{...} (accessibility metadata, not the reading flow)."""
    return re.sub(r"\\Description\{(?:[^{}]|\{[^{}]*\})*\}", _blank, text)


# --------------------------------------------------------------------------
# Rules
# --------------------------------------------------------------------------

# A term owned by someone else, a coined compression, or an internal id.
# Each entry: (regex, why it is banned, what to write instead).
BANNED = [
    (r"[Tt]ransfer tun(?:ing|ed)?",
     'borrowed-redefined: "transfer tuning" is owned by Trumper et al. (ICS 23) for'
     " transferring autotuning knowledge between programs",
     'describe the mechanism (e.g. "supplies tested kernel primitives across ISAs")'),
    (r"\bSFPI\b",
     "misnames Tenstorrent's unit; SFPI is the SFPU programming interface on GitHub",
     'write "SFPU" (special function processing unit)'),
    (r"role-flagged",
     "coined compression",
     'the next sentence already defines the operands ("each operand is a flag ...")'),
    (r"[Oo]nboarding",
     "industry slang, unused in the body",
     'write "adding a target"'),
    (r"architectural assistance",
     "coined compression",
     'write "tested primitives" or "help with architectural knowledge"'),
    (r"architectural interface",
     "coined compression",
     'write "the architectural knowledge given to the agent"'),
    (r"negate-and-max",
     "coined compression",
     'write "min via $-\\max(-x)$" as the body already does'),
    (r"tile blocking",
     "coined compression colliding with cache-blocking vocabulary",
     'write "tiling"'),
    (r"\bcensus\b",
     "not established for a GitHub code survey",
     'write "per-target code counts"'),
    (r"reproduction map",
     "coined compression",
     'write "how to reproduce every reported claim"'),
    (r"Target Capability",
     "section title names a term the body never uses",
     'the body says "Target discovery"'),
    (r"Execution-Checked",
     "coined compression in a section title",
     'write "Properties of the Lookup\'s Answers"'),
    (r"[Tt]arget famil",
     'the paper and figures say "hardware family" everywhere else',
     'write "hardware family"'),
    (r"e3\\\\?_",
     "internal episode/benchmark ids leaked into prose",
     "describe the task or kernel in plain words"),
    (r"blind (?:ablation|agents)",
     '"blind" collides with double-blind review; the abstract already uses'
     ' "agents that never run their kernels"',
     'keep "blind" only for episodes, defined at first use in Sec. 5'),
    (r"paired over",
     "compressed verb form",
     'write "paired speedup over"'),
]

# Coined terms that stay (figure-locked or defined): they must be glossed at
# their FIRST use. Each entry: (term regex, text that must share the line).
DEFINED_AT_FIRST_USE = [
    (r"floored geomean",
     "geometric-mean",
     '"floored geomean" (printed inside the figures) needs its definition'
     " (geometric-mean speedup, failures floored to 1.0x) at first use"),
    (r"\bblind\b",
     "never runs",
     '"blind" must be defined where it first appears ("the agent ... never runs it")'),
    (r"token cost",
     "weighted",
     '"token cost" is a weighted metric; define the weights at first use'),
]

# The abstract must be self-contained: expand any acronym it uses.
ABSTRACT_ACRONYMS = [
    ("GEMM", "general matrix multiplication"),
    ("SDK", "software development kit"),
    ("ISAs", "instruction set architectures"),
]

# Body first-use rule: the expansion must not appear after the first use.
ACRONYM_EXPANSIONS = [
    ("AVX-512", "Advanced Vector Extensions"),
    ("PTX", "Parallel Thread Execution"),
    ("TMA", "Tensor Memory Accelerator"),
    ("SVE", "Scalable Vector Extension"),
    ("RVV", "RISC-V Vector"),
    ("FMA", "fused multiply-add"),
    ("MFMA", "matrix fused multiply-add"),
    ("GEMM", "general matrix multiplication"),
    ("HBM", "high-bandwidth memory"),
    ("LDS", "local data share"),
    ("FP8", "8-bit floating point"),
    ("TF32", "TensorFloat-32"),
    ("FNUZ", "finite values"),
    ("OCP", "Open Compute Project"),
    ("SFPU", "special function processing unit"),
    ("ulp", "units in the last place"),
    ("QEMU", "Quick Emulator"),
]

# Figure 1 (page 1) shows these acronyms before the body expands them; the
# caption must carry the expansions.
FIG1_CAPTION_MUST_CONTAIN = [
    "Advanced Vector Extensions",
    "Parallel Thread Execution",
    "Tensor Memory Accelerator",
    "warpgroup matrix multiply-accumulate",
    "local data share",
    "circular buffer",
    "destination register file",
]

# --------------------------------------------------------------------------
# Checks
# --------------------------------------------------------------------------

def check_banned(raw: dict[str, list[str]]) -> list[str]:
    out = []
    for fname, lines in raw.items():
        for i, line in enumerate(lines, 1):
            scanned = strip_texttt(strip_descriptions(line))
            for pattern, why, instead in BANNED:
                m = re.search(pattern, scanned)
                if m:
                    out.append(
                        f"{fname}:{i}: banned term {m.group(0)!r}: {why}; "
                        f"instead: {instead}")
    return out


def check_first_use(raw: dict[str, list[str]]) -> list[str]:
    out = []
    order = ["main.tex", "draft_ics27.tex"]
    for pattern, must, why in DEFINED_AT_FIRST_USE:
        for fname in order:
            hit = None
            for i, line in enumerate(raw[fname], 1):
                scanned = strip_texttt(strip_descriptions(line))
                if re.search(pattern, scanned):
                    hit = (i, scanned)
                    break
            if hit:
                i, scanned = hit
                if must not in scanned:
                    out.append(f"{fname}:{i}: {why}")
                break
    return out


def check_abstract(raw: dict[str, list[str]]) -> list[str]:
    text = "".join(raw["main.tex"])
    m = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", text, re.S)
    if not m:
        return ["main.tex: abstract environment not found"]
    abstract = m.group(1)
    out = []
    for acr, expansion in ABSTRACT_ACRONYMS:
        if re.search(rf"\b{re.escape(acr)}\b", abstract) and expansion.lower() not in abstract.lower():
            out.append(f"main.tex: abstract uses {acr} without expanding it "
                       f'("{expansion}")')
    return out


def check_acronyms(raw: dict[str, list[str]]) -> list[str]:
    out = []
    lines = raw["draft_ics27.tex"]
    for acr, expansion in ACRONYM_EXPANSIONS:
        first_use = first_exp = None
        for i, line in enumerate(lines, 1):
            scanned = strip_texttt(strip_descriptions(line))
            if first_use is None and re.search(rf"\b{re.escape(acr)}\b", scanned):
                first_use = i
            if first_exp is None and expansion.lower() in scanned.lower():
                first_exp = i
        if first_use is not None and (first_exp is None or first_exp > first_use):
            out.append(
                f"draft_ics27.tex:{first_use}: {acr} used before its expansion"
                f' ("{expansion}"'
                + (f", draft_ics27.tex:{first_exp})" if first_exp else ", never given)"))
    return out


def check_fig1_caption(raw: dict[str, list[str]]) -> list[str]:
    out = []
    for i, line in enumerate(raw["main.tex"], 1):
        if "caption" in line and "portable semantics" in line:
            for needle in FIG1_CAPTION_MUST_CONTAIN:
                if needle not in line:
                    out.append(f"main.tex:{i}: Figure 1 caption does not expand "
                               f"{needle.split()[0].rstrip(',')} ({needle})")
            return out
    return ["main.tex: Figure 1 caption not found"]


def main() -> int:
    root = find_root()
    raw: dict[str, list[str]] = {}
    for fname in ("main.tex", "draft_ics27.tex"):
        raw[fname] = strip_comments((root / fname).read_text()).splitlines()

    violations = []
    violations += check_banned(raw)
    violations += check_first_use(raw)
    violations += check_abstract(raw)
    violations += check_acronyms(raw)
    violations += check_fig1_caption(raw)

    for v in violations:
        print(v)
    if violations:
        print(f"FAIL: {len(violations)} terminology violation(s)")
        return 1
    print("PASS: terminology clean (established terms, defined at first use)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
