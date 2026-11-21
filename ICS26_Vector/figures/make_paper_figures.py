#!/usr/bin/env python3
"""Generate clean, editable draw.io XML diagrams for the ICS '27 Alloy paper (Figures 2 and 3; Fig. 1 workflow is owned separately).

Usage:
    python3 make_paper_figures.py
    drawio -x -f pdf --crop -o alloy_cross_isa_lookup.pdf alloy_cross_isa_lookup.drawio
    drawio -x -f pdf --crop -o alloy_per_scope_sweep.pdf alloy_per_scope_sweep.drawio
"""

from pathlib import Path
import xml.etree.ElementTree as ET

OUT_DIR = Path(__file__).resolve().parent


def new_diagram(name: str, width: int, height: int) -> tuple[ET.Element, ET.Element]:
    mxfile = ET.Element("mxfile", host="app.diagrams.net", type="device")
    diagram = ET.SubElement(mxfile, "diagram", name=name, id=f"diag-{name}")
    model = ET.SubElement(
        diagram,
        "mxGraphModel",
        dx="1200",
        dy="800",
        grid="1",
        gridSize="10",
        guides="1",
        tooltips="1",
        connect="1",
        arrows="1",
        fold="1",
        page="1",
        pageScale="1",
        pageWidth=str(width),
        pageHeight=str(height),
        math="0",
        shadow="0",
    )
    root = ET.SubElement(model, "root")
    ET.SubElement(root, "mxCell", id="0")
    ET.SubElement(root, "mxCell", id="1", parent="0")
    return mxfile, root


def add_box(
    root: ET.Element,
    cid: str,
    html_label: str,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    fill: str = "#F7FCFF",
    stroke: str = "#3B6E9C",
    stroke_width: int = 2,
    dashed: bool = False,
    align: str = "center",
    valign: str = "middle",
    font_size: int = 12,
    rounded: int = 1,
    arc_size: int = 8,
    spacing_top: int = 4,
    spacing_left: int = 6,
    spacing_right: int = 6,
) -> None:
    dash_str = "dashed=1;dashPattern=6 4;" if dashed else ""
    style = (
        f"rounded={rounded};whiteSpace=wrap;html=1;arcSize={arc_size};"
        f"fillColor={fill};strokeColor={stroke};strokeWidth={stroke_width};{dash_str}"
        f"align={align};verticalAlign={valign};fontFamily=Helvetica;fontSize={font_size};"
        f"fontColor=#1A202C;spacingTop={spacing_top};spacingLeft={spacing_left};spacingRight={spacing_right};"
    )
    cell = ET.SubElement(root, "mxCell", id=cid, value=html_label, style=style, vertex="1", parent="1")
    ET.SubElement(cell, "mxGeometry", x=str(x), y=str(y), width=str(w), height=str(h), **{"as": "geometry"})


def add_label(
    root: ET.Element,
    cid: str,
    html_label: str,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    font_size: int = 12,
    color: str = "#1A202C",
    align: str = "left",
) -> None:
    style = (
        f"text;html=1;strokeColor=none;fillColor=none;align={align};verticalAlign=middle;"
        f"whiteSpace=wrap;rounded=0;fontFamily=Helvetica;fontSize={font_size};fontColor={color};"
    )
    cell = ET.SubElement(root, "mxCell", id=cid, value=html_label, style=style, vertex="1", parent="1")
    ET.SubElement(cell, "mxGeometry", x=str(x), y=str(y), width=str(w), height=str(h), **{"as": "geometry"})


def add_edge(
    root: ET.Element,
    cid: str,
    src: str,
    dst: str,
    *,
    label: str = "",
    color: str = "#3B6E9C",
    stroke_width: int = 2,
    dashed: bool = False,
    exit_x: float | None = None,
    exit_y: float | None = None,
    entry_x: float | None = None,
    entry_y: float | None = None,
    waypoints: list[tuple[int, int]] | None = None,
    font_size: int = 10,
) -> None:
    parts = [
        "edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;",
        f"endArrow=classic;endFill=1;strokeColor={color};strokeWidth={stroke_width};",
        f"fontFamily=Helvetica;fontSize={font_size};fontColor={color};labelBackgroundColor=#FFFFFF;",
    ]
    if dashed:
        parts.append("dashed=1;dashPattern=6 4;")
    if exit_x is not None:
        parts.append(f"exitX={exit_x};exitY={exit_y};exitDx=0;exitDy=0;")
    if entry_x is not None:
        parts.append(f"entryX={entry_x};entryY={entry_y};entryDx=0;entryDy=0;")
    cell = ET.SubElement(root, "mxCell", id=cid, value=label, style="".join(parts), edge="1", parent="1", source=src, target=dst)
    geom = ET.SubElement(cell, "mxGeometry", relative="1", **{"as": "geometry"})
    if waypoints:
        arr = ET.SubElement(geom, "Array", **{"as": "points"})
        for px, py in waypoints:
            ET.SubElement(arr, "mxPoint", x=str(px), y=str(py))


def build_cross_isa_lookup() -> Path:
    """Figure 2: Tool 1 (alloy_isa) - Single semantic request to 6 checked target backends and 3 structured response classes."""
    mxfile, root = new_diagram("alloy_cross_isa_lookup", 1160, 460)

    # Outer grouping panels
    add_box(
        root, "grp-req", "<b>1. Semantic Request (Target-Agnostic)</b>",
        10, 10, 265, 435, fill="#F8FAFC", stroke="#94A3B8", stroke_width=1, dashed=True,
        valign="top", font_size=12, spacing_top=8
    )
    add_box(
        root, "grp-store", "<b>2. Checked Cross-ISA Store &amp; Platform Verdicts</b>",
        305, 10, 470, 435, fill="#F8FAFC", stroke="#94A3B8", stroke_width=1, dashed=True,
        valign="top", font_size=12, spacing_top=8
    )
    add_box(
        root, "grp-resp", "<b>3. Structured Tool Responses</b>",
        805, 10, 345, 435, fill="#F8FAFC", stroke="#94A3B8", stroke_width=1, dashed=True,
        valign="top", font_size=12, spacing_top=8
    )

    # Left: Agent request + request schema + ask_all
    add_box(
        root, "req-caller",
        "<b>Coding Agent / Compiler</b><br><span style='font-size:10px;color:#475569;'>Transfers portable design<br>(tiling, double buffering, fusion)</span>",
        28, 48, 228, 64, fill="#EEF2FF", stroke="#4F46E5", stroke_width=2, font_size=11
    )
    add_box(
        root, "req-form",
        "<b>Uniform Query (<font face='Courier New'>ask</font>)</b><br>"
        "<font face='Courier New' style='font-size:10px;'>target op operands...</font><br><br>"
        "<div align='left' style='font-size:10px;'>"
        "<b>Primitives:</b> load/store, copy, elem/math,<br>"
        "reduce_{add,min,max}, scan_add, mma<br>"
        "<b>Operand:</b> <font face='Courier New'>space:dtype:shape[:layout[:swizzle]]</font><br>"
        "<b>Bound:</b> <font face='Courier New'>--max-ulp / --max-abs</font>"
        "</div>",
        28, 134, 228, 170, fill="#FFFFFF", stroke="#3B6E9C", stroke_width=2, font_size=11
    )
    add_box(
        root, "req-all",
        "<b>Coupled Check (<font face='Courier New'>ask_all</font>)</b><br>"
        "<span style='font-size:10px;color:#475569;'>Validates producer copy + consumer<br>mma/compute and wait ordering together</span>",
        28, 326, 228, 96, fill="#FEFCE8", stroke="#CA8A04", stroke_width=2, font_size=11
    )

    # Center: 6 target families in a clean 2x3 grid + bottom verification bar
    targets = [
        ("t-cpu", "<b>CPU SIMD</b> (414 rows + 22 assists)", "AVX2 (102) · AVX-512 (105)<br>Arm NEON (102) · Arm SVE (105)<br><i>390 llvm-mca costs · Native / QEMU</i>", "#EFF6FF", "#2563EB"),
        ("t-sme", "<b>Arm SME</b> (tile kernel)", "Streaming SVE + 2D ZA tiles<br><font face='Courier New'>svmopa_za32_f32_m</font> (A<sup>T</sup>)<br><i>Checked under QEMU (sme=on)</i>", "#EFF6FF", "#2563EB"),
        ("t-sm90", "<b>NVIDIA Hopper</b> (sm_90a)", "26 CUDA rows + tile programs<br>TMA (128B) + <font face='Courier New'>wgmma</font> + <font face='Courier New'>mbarrier</font><br><i>Verified on GH200 (f16/bf16/OCP FP8)</i>", "#ECFDF5", "#059669"),
        ("t-cdna", "<b>AMD CDNA2/3</b> (gfx90a/942)", "26 HIP rows + tile programs<br>XOR LDS + MFMA + <font face='Courier New'>s_waitcnt</font><br><i>Verified on MI250X &amp; MI300A (FNUZ FP8)</i>", "#ECFDF5", "#059669"),
        ("t-tensix", "<b>Tenstorrent Tensix</b> (Blackhole)", "23 tile rows + 2 SFPI f32 rungs<br>FPU (TF32) / SFPU · 0.6x vs 0.8x<br><i>46/46 ttsim · 30/34 card-0.63 + traps</i>", "#FFF7ED", "#EA580C"),
        ("t-softhier", "<b>SoftHier</b> (Research NPU)", "14 ops · 19 verified programs<br>Spatz RVV + RedMulE + iDMA<br><i>19/19 GVSoC · 8/8 mutants caught</i>", "#FAF5FF", "#7C3AED"),
    ]
    for idx, (cid, title, body, fill, stroke) in enumerate(targets):
        col = idx % 2
        row = idx // 2
        tx = 322 + col * 224
        ty = 48 + row * 102
        add_box(
            root, cid, f"{title}<br><span style='font-size:10px;'>{body}</span>",
            tx, ty, 212, 88, fill=fill, stroke=stroke, stroke_width=2, font_size=11
        )

    add_box(
        root, "t-probe",
        "<b>Host Discovery &amp; Variant-Tagged Verdicts</b><br>"
        "<span style='font-size:10px;'>Tracks <font face='Courier New'>run(hw)</font> / <font face='Courier New'>run(sim/qemu)</font> / <font face='Courier New'>compiled</font> / <font face='Courier New'>unverified</font> · catches SDK drift (e.g., tt-metal 0.63 <font face='Courier New'>log_tile</font> err 0.0165)</span>",
        322, 358, 436, 70, fill="#FFFFFF", stroke="#475569", stroke_width=2, font_size=11
    )

    # Right: 3 structured response cards
    add_box(
        root, "resp-ok",
        "<b>Feasible Answer</b><br>"
        "<div align='left' style='font-size:10px;'>"
        "• Checked C/CUDA/HIP/tile code + headers &amp; flags<br>"
        "• Platform-variant verdict &amp; measured error<br>"
        "• Async completion token, wait &amp; fence order<br>"
        "• Per-instruction cost (<font face='Courier New'>llvm-mca</font> where modeled)"
        "</div>",
        822, 48, 310, 114, fill="#ECFDF5", stroke="#059669", stroke_width=2, font_size=11
    )
    add_box(
        root, "resp-infeas",
        "<b>Infeasible Diagnostic (No Silent Substitution)</b><br>"
        "<div align='left' style='font-size:10px;'>"
        "• Exact blocking reason (shape, dtype, layout, wait)<br>"
        "• Native hardware block granularity &amp; nearest legal shapes<br>"
        "• Target-specific repair (masking, scalar tail, padding,<br>"
        "  transpose load, or negate for Tensix <font face='Courier New'>reduce_min</font>)"
        "</div>",
        822, 180, 310, 118, fill="#FEF2F2", stroke="#DC2626", stroke_width=2, font_size=11
    )
    add_box(
        root, "resp-math",
        "<b>Precision-Bounded Math Rung (19 Functions)</b><br>"
        "<div align='left' style='font-size:10px;'>"
        "• Weighted Remez minimax ladder (<font face='Courier New'>strict</font> → <font face='Courier New'>fast</font>)<br>"
        "• Exhaustive f32 ulp bounds + input domain contracts<br>"
        "• Same polynomials power CPU inline SIMD &amp;<br>"
        "  Blackhole SFPI rungs (<font face='Courier New'>log</font> 2.3e-7, <font face='Courier New'>exp</font> 9.9e-8)"
        "</div>",
        822, 316, 310, 112, fill="#EFF6FF", stroke="#2563EB", stroke_width=2, font_size=11
    )

    # Arrows
    add_edge(root, "e1", "req-caller", "req-form", color="#4F46E5", exit_x=0.5, exit_y=1.0, entry_x=0.5, entry_y=0.0)
    add_edge(root, "e2", "req-form", "req-all", color="#CA8A04", dashed=True, exit_x=0.5, exit_y=1.0, entry_x=0.5, entry_y=0.0)
    add_edge(root, "e3", "req-form", "grp-store", color="#3B6E9C", exit_x=1.0, exit_y=0.5, entry_x=0.0, entry_y=0.48)
    add_edge(root, "e4", "req-all", "grp-store", color="#CA8A04", exit_x=1.0, exit_y=0.5, entry_x=0.0, entry_y=0.835)
    add_edge(root, "e5", "grp-store", "resp-ok", color="#059669", exit_x=1.0, exit_y=0.218, entry_x=0.0, entry_y=0.5)
    add_edge(root, "e6", "grp-store", "resp-infeas", color="#DC2626", exit_x=1.0, exit_y=0.526, entry_x=0.0, entry_y=0.5)
    add_edge(root, "e7", "grp-store", "resp-math", color="#2563EB", exit_x=1.0, exit_y=0.832, entry_x=0.0, entry_y=0.5)

    out_path = OUT_DIR / "alloy_cross_isa_lookup.drawio"
    ET.indent(mxfile)
    ET.ElementTree(mxfile).write(out_path, encoding="utf-8", xml_declaration=True)
    return out_path


def build_per_scope_sweep() -> Path:
    """Figure 3: Tool 2 (alloy_sweep) - Per-scope outlining, 6-axis matrix & pruning, whole-program verification, selection, and agent loop."""
    mxfile, root = new_diagram("alloy_per_scope_sweep", 1180, 490)

    # Column 1: Entry & Per-Scope Outlining (side-by-side inputs -> clean arrows into outlining)
    add_box(
        root, "grp-in", "<b>1. Input &amp; Per-Scope Outlining</b>",
        10, 10, 245, 360, fill="#F8FAFC", stroke="#94A3B8", stroke_width=1, dashed=True, valign="top", font_size=12, spacing_top=8
    )
    add_box(
        root, "in-numpy",
        "<b>NumPy / CPF</b><br><span style='font-size:10px;'>Explicit maps,<br>no aliasing</span>",
        24, 52, 104, 86, fill="#EFF6FF", stroke="#2563EB", stroke_width=2, font_size=11
    )
    add_box(
        root, "in-c",
        "<b>Plain C</b><br><span style='font-size:10px;'>Tree-sitter lifter<br>(0 mis-lifts)</span>",
        138, 52, 104, 86, fill="#EFF6FF", stroke="#2563EB", stroke_width=2, font_size=11
    )
    add_box(
        root, "in-split",
        "<b>Outline Top-Level Scopes</b><br><br>"
        "<span style='font-size:10px;'>1 translation unit / nest behind<br><font face='Courier New'>extern \"C\"</font> boundary</span><br><br>"
        "<span style='font-size:10px;color:#1D4ED8;'><b>Scope 1</b> (.a) · <b>Scope 2</b> (.a) · ...</span>",
        24, 178, 218, 174, fill="#FFFFFF", stroke="#3B6E9C", stroke_width=2, font_size=11
    )

    # Column 2: Candidate Matrix & Staged Pruning
    add_box(
        root, "grp-mat", "<b>2. Candidate Matrix &amp; 3-Stage Pruning</b>",
        280, 10, 315, 360, fill="#F8FAFC", stroke="#94A3B8", stroke_width=1, dashed=True, valign="top", font_size=12, spacing_top=8
    )
    axes = [
        ("ax-1", "<b>Neutral Emission:</b> C23/C++20, <font face='Courier New'>restrict</font>, <font face='Courier New'>const T&amp;</font>/<font face='Courier New'>const T</font>, <font face='Courier New'>scalar_decl</font>", "#ECFDF5", "#059669"),
        ("ax-2", "<b>Checked Intrinsic Tasklets:</b> Tool 1 AVX2/AVX-512/NEON/SVE rows", "#EEF2FF", "#4F46E5"),
        ("ax-3", "<b>Toolchain &amp; Tails:</b> GCC/Clang/icx/nvc, width, mask/epilogue, private veclibs", "#EFF6FF", "#2563EB"),
        ("ax-4", "<b>Gated FP &amp; Math Rungs:</b> strict → fast + interval-proven Remez inline C", "#FFF7ED", "#EA580C"),
        ("ax-5", "<b>Threading / Fission / GPU:</b> serial OpenMP, spill-cut fission, GPU blocks", "#FAF5FF", "#7C3AED"),
    ]
    for i, (cid, txt, fill, stroke) in enumerate(axes):
        add_box(root, cid, txt, 296, 44 + i * 50, 283, 42, fill=fill, stroke=stroke, stroke_width=1, align="left", font_size=10)

    add_box(
        root, "ax-prune",
        "<b>3-Stage Pruning &amp; Object Deduplication</b><br>"
        "<span style='font-size:10px;'>Skip ISA/tail if stage 1–2 scalar · gate FP by ops · hash stripped <font face='Courier New'>.o</font></span>",
        296, 298, 283, 56, fill="#FFFFFF", stroke="#475569", stroke_width=2, font_size=10
    )

    # Column 3: Whole-Program Verification & Selection (wider left gutter inside panel for clean Speculative arrow)
    add_box(
        root, "grp-ver", "<b>3. Whole-Program Verification &amp; Selection</b>",
        620, 10, 278, 360, fill="#F8FAFC", stroke="#94A3B8", stroke_width=1, dashed=True, valign="top", font_size=12, spacing_top=8
    )
    add_box(
        root, "ver-box",
        "<b>Whole-Program Fuzzed Verification</b><br>"
        "<div align='left' style='font-size:10px;'>"
        "• Link candidate with reference peers<br>"
        "• <font face='Courier New'>strict</font>: bit-exact across compilers<br>"
        "• Relaxed: <font face='Courier New'>u·√ℓ·‖r‖∞</font> band (Eq. 1)<br>"
        "• Reductions: up to 16× repeats, 1–5 threads"
        "</div>",
        646, 46, 238, 112, fill="#FEF2F2", stroke="#DC2626", stroke_width=2, font_size=11
    )
    add_box(
        root, "sel-prof",
        "<b>Profiled Selection</b><br>"
        "<span style='font-size:10px;'><font face='Courier New'>-Wl,--wrap</font> · shared buffers · 64B align<br>4-core screen → all-core 95% median CI</span>",
        646, 178, 238, 76, fill="#ECFDF5", stroke="#059669", stroke_width=2, font_size=11
    )
    add_box(
        root, "sel-spec",
        "<b>Speculative Selection (Untimed)</b><br>"
        "<span style='font-size:10px;'><font face='Courier New'>llvm-mca</font> + bandwidth roofline (Eq. 2)<br>Calibrated margin <i>m</i> · evaluated by regret</span>",
        646, 272, 238, 82, fill="#FEFCE8", stroke="#CA8A04", stroke_width=2, font_size=11
    )

    # Column 4: Mixed-Compiler Output
    add_box(
        root, "grp-out", "<b>4. Linked Output &amp; Workspace</b>",
        923, 10, 247, 360, fill="#F8FAFC", stroke="#94A3B8", stroke_width=1, dashed=True, valign="top", font_size=12, spacing_top=8
    )
    add_box(
        root, "out-lib",
        "<b>Mixed-Compiler Library</b><br>"
        "<div align='left' style='font-size:10px;'>"
        "• Scope 1: GCC · AVX-512 · <font face='Courier New'>const T</font><br>"
        "• Scope 2: Clang · intrinsic tasklet<br>"
        "• Single <font face='Courier New'>libomp</font> thread pool<br>"
        "• Zero-token DaCe backend floor"
        "</div>",
        939, 48, 215, 120, fill="#ECFDF5", stroke="#059669", stroke_width=2, font_size=11
    )
    add_box(
        root, "out-ws",
        "<b>Editable Agent Workspace</b><br>"
        "<div align='left' style='font-size:10px;'>"
        "• <font face='Courier New'>best/scopes/*.{c,cpp}</font><br>"
        "• Per-scope <font face='Courier New'>Makefile</font> (compilers/flags)<br>"
        "• Ranked <font face='Courier New'>report.md</font><br>"
        "• Missed-vec remarks + Tool 1 hints"
        "</div>",
        939, 192, 215, 158, fill="#EEF2FF", stroke="#4F46E5", stroke_width=2, font_size=11
    )

    # Bottom Agent Feedback Loop bar (extra breathing room for dashed labels)
    add_box(
        root, "agent-loop",
        "<b>Coding Agent Transfer-Tuning Loop:</b> Reads remarks &amp; queries Tool 1 (<font face='Courier New'>alloy_isa</font>) → edits scope C/C++/HIP → resubmits folder to <font face='Courier New'>alloy_sweep</font>",
        280, 414, 890, 56, fill="#EEF2FF", stroke="#4F46E5", stroke_width=2, dashed=True, font_size=11
    )

    # Arrows (zero box crossings, zero arrow crossings)
    add_edge(root, "s1", "in-numpy", "in-split", color="#2563EB", exit_x=0.5, exit_y=1.0, entry_x=0.24, entry_y=0.0)
    add_edge(root, "s2", "in-c", "in-split", color="#2563EB", exit_x=0.5, exit_y=1.0, entry_x=0.76, entry_y=0.0)
    add_edge(root, "s3", "in-split", "grp-mat", color="#3B6E9C", exit_x=1.0, exit_y=0.5, entry_x=0.0, entry_y=0.71)
    add_edge(root, "s4", "ax-prune", "ver-box", color="#475569", exit_x=1.0, exit_y=0.5, entry_x=0.0, entry_y=0.5, waypoints=[(608, 326), (608, 102)])
    add_edge(root, "s5", "ver-box", "sel-prof", color="#059669", exit_x=0.5, exit_y=1.0, entry_x=0.5, entry_y=0.0)
    add_edge(root, "s6", "ver-box", "sel-spec", color="#CA8A04", exit_x=0.1, exit_y=1.0, entry_x=0.0, entry_y=0.5, waypoints=[(670, 168), (632, 168), (632, 313)])
    add_edge(root, "s7", "sel-prof", "out-lib", color="#059669", exit_x=1.0, exit_y=0.32, entry_x=0.0, entry_y=0.6)
    add_edge(root, "s9", "sel-prof", "out-ws", color="#059669", exit_x=1.0, exit_y=0.72, entry_x=0.0, entry_y=0.32)
    add_edge(root, "s8", "sel-spec", "out-ws", color="#CA8A04", exit_x=1.0, exit_y=0.5, entry_x=0.0, entry_y=0.77)
    add_edge(root, "s10", "out-ws", "agent-loop", label="inspect & edit", color="#4F46E5", dashed=True, exit_x=0.5, exit_y=1.0, entry_x=0.86, entry_y=0.0)
    add_edge(root, "s11", "agent-loop", "grp-mat", label="re-sweep edited scopes", color="#4F46E5", dashed=True, exit_x=0.18, exit_y=0.0, entry_x=0.5, entry_y=1.0)

    out_path = OUT_DIR / "alloy_per_scope_sweep.drawio"
    ET.indent(mxfile)
    ET.ElementTree(mxfile).write(out_path, encoding="utf-8", xml_declaration=True)
    return out_path


def build_math_ladder() -> Path:
    """Supplemental Figure: Alloy Precision-Bounded Vector Transcendental Approximation Pipeline (19 functions, 180 rungs + Blackhole SFPI)."""
    mxfile, root = new_diagram("alloy_math_ladder", 1160, 420)

    # Panel 1: Offline Minimax Fitting & Exhaustive Verification
    add_box(
        root, "m-grp1", "<b>1. Offline Minimax Fitting &amp; Error Gate</b>",
        10, 10, 290, 395, fill="#F8FAFC", stroke="#94A3B8", stroke_width=1, dashed=True, valign="top", font_size=12, spacing_top=8
    )
    add_box(
        root, "m-funcs",
        "<b>19 Elementary Functions</b><br>"
        "<span style='font-size:10px;'><font face='Courier New'>sin, cos, tan, exp, exp2, exp10,<br>expm1, log, log2, log10, log1p, pow,<br>fmod, atan, asin, acos, sinh, cosh, tanh</font><br>180 (fn, dtype, rung) entries (f64 &amp; f32)</span>",
        26, 48, 258, 102, fill="#EFF6FF", stroke="#2563EB", stroke_width=2, font_size=11
    )
    add_box(
        root, "m-fit",
        "<b>3-Stage Kernel Structure</b><br>"
        "<div align='left' style='font-size:10px;'>"
        "1. <b>Range reduction</b> (hi/lo constants)<br>"
        "2. <b>Weighted Remez minimax</b> FMA poly<br>"
        "   (deg-9 exp: 1.4e-14 vs Taylor 7.1e-12)<br>"
        "3. <b>Reconstruction</b> (exp/sign/specials)"
        "</div>",
        26, 168, 258, 106, fill="#FFFFFF", stroke="#3B6E9C", stroke_width=2, font_size=11
    )
    add_box(
        root, "m-gate",
        "<b>Measured Error Contracts</b><br>"
        "<span style='font-size:10px;'>• Exhaustive over all 2<sup>32</sup> f32 inputs<br>• Dense grid + IEEE specials for f64<br>• Re-verified per host/target variant</span>",
        26, 292, 258, 96, fill="#FEF2F2", stroke="#DC2626", stroke_width=2, font_size=11
    )

    # Panel 2: Six-Rung Accuracy-Cost Ladder
    add_box(
        root, "m-grp2", "<b>2. Precision-Bounded Accuracy-Cost Ladder</b>",
        330, 10, 405, 395, fill="#F8FAFC", stroke="#94A3B8", stroke_width=1, dashed=True, valign="top", font_size=12, spacing_top=8
    )
    rungs = [
        ("r-strict", "<b>strict</b> (≤ 0.8–3.0 ulp) · 1 cold branch for NaN/Inf/edge · rejects <font face='Courier New'>-ffast-math</font>", "#ECFDF5", "#059669"),
        ("r-relax", "<b>relaxed</b> (≤ 0.9–2.6 ulp) · branch-free under proved domain contract", "#ECFDF5", "#10B981"),
        ("r-mid3", "<b>mid3 / mid2</b> (~2–10<sup>4</sup> ulp) · intermediate Remez degree drops", "#FEFCE8", "#CA8A04"),
        ("r-mid1", "<b>mid1</b> (~20–10<sup>5</sup> ulp) · fewer FMA stages, tighter register pressure", "#FFF7ED", "#EA580C"),
        ("r-fast", "<b>fast</b> (half-precision to ~10<sup>7</sup> ulp) · lowest-latency inline FMA chain", "#FEF2F2", "#DC2626"),
    ]
    for i, (cid, txt, fill, stroke) in enumerate(rungs):
        add_box(root, cid, txt, 348, 48 + i * 56, 370, 46, fill=fill, stroke=stroke, stroke_width=1, align="left", font_size=10)

    add_box(
        root, "r-query",
        "<b>Query by Budget:</b> <font face='Courier New'>alloy_isa kernel --max-ulp N</font> or <font face='Courier New'>--max-abs E</font><br>"
        "<span style='font-size:10px;'>Returns cheapest qualifying rung · <font face='Courier New'>alloy_isa time</font> benchmarks vs libmvec / SLEEF / SVML</span>",
        348, 334, 370, 56, fill="#EEF2FF", stroke="#4F46E5", stroke_width=2, font_size=10
    )

    # Panel 3: Dual Target Lowering (CPU Sweep + Accelerator SFPI)
    add_box(
        root, "m-grp3", "<b>3. Multi-Target Lowering &amp; Substitution</b>",
        765, 10, 385, 395, fill="#F8FAFC", stroke="#94A3B8", stroke_width=1, dashed=True, valign="top", font_size=12, spacing_top=8
    )
    add_box(
        root, "m-cpu-vec",
        "<b>Explicit CPU Vector Intrinsics (Tool 1)</b><br>"
        "<div align='left' style='font-size:10px;'>"
        "• Rendered from <font face='Courier New'>mathprims.toml</font> to AVX2, AVX-512, NEON, SVE<br>"
        "• Eliminates call-boundary register spills in fused loops"
        "</div>",
        782, 48, 350, 88, fill="#EFF6FF", stroke="#2563EB", stroke_width=2, font_size=11
    )
    add_box(
        root, "m-cpu-sweep",
        "<b>Automated CPU Codegen Sweep (Tool 2)</b><br>"
        "<div align='left' style='font-size:10px;'>"
        "• Emits scalar-C <font face='Courier New'>#pragma omp declare simd</font> prelude<br>"
        "• Always evaluates <font face='Courier New'>strict</font>; opens <font face='Courier New'>relaxed</font> when interval<br>"
        "  arithmetic proves domain contract (<font face='Courier New'>heuristics/ranges.py</font>)<br>"
        "• Competes directly against private SLEEF / ArmPL / libmvec"
        "</div>",
        782, 154, 350, 114, fill="#ECFDF5", stroke="#059669", stroke_width=2, font_size=11
    )
    add_box(
        root, "m-tensix",
        "<b>Tenstorrent Blackhole SFPI Rungs (Card-Checked)</b><br>"
        "<div align='left' style='font-size:10px;'>"
        "• Stock <font face='Courier New'>tt-metal 0.63</font>: <font face='Courier New'>log_tile</font> err 0.0165 abs; <font face='Courier New'>exp_tile</font> 1.7e-3 rel<br>"
        "• Alloy SFPI <font face='Courier New'>log</font>: <b>3.79 ulp</b> (2.26e-7 rel) · <font face='Courier New'>exp</font>: <b>1.66 ulp</b> (9.87e-8 rel)<br>"
        "• Auto-substituted by <font face='Courier New'>alloy.tensixgen</font> &amp; served via <font face='Courier New'>alloy_isa</font>"
        "</div>",
        782, 286, 350, 104, fill="#FFF7ED", stroke="#EA580C", stroke_width=2, font_size=11
    )

    # Arrows
    add_edge(root, "me1", "m-funcs", "m-fit", color="#2563EB", exit_x=0.5, exit_y=1.0, entry_x=0.5, entry_y=0.0)
    add_edge(root, "me2", "m-fit", "m-gate", color="#DC2626", exit_x=0.5, exit_y=1.0, entry_x=0.5, entry_y=0.0)
    add_edge(root, "me3", "m-grp1", "m-grp2", color="#3B6E9C", exit_x=1.0, exit_y=0.5, entry_x=0.0, entry_y=0.5)
    add_edge(root, "me4", "m-grp2", "m-cpu-vec", color="#2563EB", exit_x=1.0, exit_y=0.208, entry_x=0.0, entry_y=0.5)
    add_edge(root, "me5", "m-grp2", "m-cpu-sweep", color="#059669", exit_x=1.0, exit_y=0.509, entry_x=0.0, entry_y=0.5)
    add_edge(root, "me6", "m-grp2", "m-tensix", color="#EA580C", exit_x=1.0, exit_y=0.83, entry_x=0.0, entry_y=0.5)

    out_path = OUT_DIR / "alloy_math_ladder.drawio"
    ET.indent(mxfile)
    ET.ElementTree(mxfile).write(out_path, encoding="utf-8", xml_declaration=True)
    return out_path


if __name__ == "__main__":
    p1 = build_cross_isa_lookup()
    p2 = build_per_scope_sweep()
    p3 = build_math_ladder()
    print(f"Wrote {p1}")
    print(f"Wrote {p2}")
    print(f"Wrote {p3}")
