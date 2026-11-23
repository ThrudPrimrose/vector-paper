"""Check that the paper's running example, the 64x64x64 GEMM tile, matches Alloy's own output.

    python figures/check_running_example.py        # from ICS26_Vector/, with alloy importable

A listing in main.tex or draft_ics27.tex preceded by a ``% check: <source>`` line is compared with that source's
text; a ``% check: <source> :: <fragment>`` line checks one table cell's fragment instead. ``<source>`` is ``alloy.isa <args>`` (run as ``python -m alloy.isa <args>``), ``tensix-matmul`` (the Tensix
harness's compute kernel for the ``mma`` row, 0.6x spelling as on the card), or ``transcript`` (each ``$ `` line of the
listing is a command, run as shown, and the lines after it are checked against its output). Whitespace is ignored,
step markers (``//$\\stepone$``) are dropped, and ``...`` skips text inside one line. The listing's lines must appear in
the source in order. Rules and the float-by-float sources: alloy-workspace notes/running-example-gemm64.md.
"""

import pathlib
import re
import shlex
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent
TEX = ("main.tex", "draft_ics27.tex")
CHECK = re.compile(r"^\s*% check: (.+)$")
MARKER = re.compile(r"//\s*\$\\step\w+\$|\$\\step\w+\$")


def squeezed(line: str) -> str:
    """The line without step markers, a macro's trailing backslash, trailing closing brace, and whitespace."""
    return re.sub(r"\s+", "", MARKER.sub("", line)).removesuffix("\\").removesuffix("//").rstrip("}")


def alloy_isa(args: list[str]) -> str:
    done = subprocess.run([sys.executable, "-m", "alloy.isa", *args], capture_output=True, text=True, timeout=600)
    return done.stdout + done.stderr


def tensix_matmul() -> str:
    from alloy.isa import tensix, tensix_harness

    return tensix_harness.matmul_compute(tensix.table()["ops"]["mma"][0], new=False)


def found(listing: list[str], source: str) -> list[str]:
    """The listing lines missing from ``source`` (in order, each line's fragments in order within one source line)."""
    lines = [squeezed(s) for s in source.splitlines()]
    at, missing = 0, []
    for line in listing:
        parts = [p for p in squeezed(line).split("...") if p]
        if not parts:
            continue
        for i in range(at, len(lines)):
            pos = 0
            for p in parts:
                pos = lines[i].find(p, pos)
                if pos < 0:
                    break
                pos += len(p)
            if pos >= 0:
                at = i + 1
                break
        else:
            missing.append(line)
    return missing


def transcript(listing: list[str]) -> list[str]:
    missing: list[str] = []
    blocks: list[tuple[str, list[str]]] = []
    continuing = False
    for line in listing:
        if line.startswith("$ "):
            cmd = line[2:]
            continuing = cmd.rstrip().endswith("\\")
            blocks.append((cmd.rstrip().removesuffix("\\").rstrip(), []))
        elif continuing and blocks:
            part = line.strip()
            continuing = part.endswith("\\")
            prev_cmd, prev_out = blocks[-1]
            blocks[-1] = (f"{prev_cmd} {part.removesuffix(chr(92)).rstrip()}", prev_out)
        elif blocks:
            blocks[-1][1].append(line)
    for command, output in blocks:
        argv = shlex.split(command)
        if argv[:3] != ["python", "-m", "alloy.isa"]:
            missing.append(f"$ {command}  (not a python -m alloy.isa command)")
            continue
        missing += found(output, alloy_isa(argv[3:]))
    return missing


def listings(path: pathlib.Path) -> list[tuple[int, str, list[str]]]:
    """(line, source, listing lines) per checked listing of ``path``."""
    out, lines = [], path.read_text().splitlines()
    for n, line in enumerate(lines):
        if not (m := CHECK.match(line)):
            continue
        if " :: " in m.group(1):  # a table cell: the fragment after :: must be in the source
            source, fragment = m.group(1).split(" :: ", 1)
            out.append((n + 1, source.strip(), [fragment]))
            continue
        begin = next(i for i in range(n + 1, len(lines)) if r"\begin{lstlisting}" in lines[i])
        end = next(i for i in range(begin, len(lines)) if r"\end{lstlisting}" in lines[i])
        out.append((n + 1, m.group(1).strip(), lines[begin + 1 : end]))
    return out


def main() -> int:
    failures = checked = 0
    for name in TEX:
        for line, source, listing in listings(HERE / name):
            checked += 1
            if source == "transcript":
                missing = transcript(listing)
            elif source == "tensix-matmul":  # the 0.6x compute kernel the card runs
                missing = found(listing, tensix_matmul())
            elif source.startswith("alloy.isa "):
                missing = found(listing, alloy_isa(shlex.split(source)[1:]))
            else:
                missing = [f"unknown source {source!r}"]
            for m in missing:
                print(f"{name}:{line}: not in {source}: {m.strip()}")
            failures += bool(missing)
    print(f"{checked} listings checked, {failures} differ")
    assert checked >= 11, "the teaser's four panels, Listing 1, and Table 1's six cells carry check lines"
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
