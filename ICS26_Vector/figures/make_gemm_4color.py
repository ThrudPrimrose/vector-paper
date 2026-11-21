#!/usr/bin/env python3
"""Generate the 4-color semantic C += A x B cross-ISA GEMM visual figure for the ICS '27 Alloy paper.

Builds an editable draw.io XML diagram (alloy_gemm_4color.drawio) with:
  - Top Band:
      * Left column (~42% width): Visual geometric diagram of a tiled 64x64x64 GEMM (C_64x64 += A_64x64 x B_64x64)
        showing Tile A & Tile B blue load/stage arrows into on-chip memory, the k-loop compute block (burnt-orange
        MMA/Multiply + purple Accumulate & Sync loop), and the emerald-green Store/Drain arrow to Output Tile C.
      * Right column (~58% width):
        - Row 1: Mathematical description C_ij <- load(C_ij) + sum_k A_ik * B_kj and store(C_ij) with exact 4-color
          semantic highlighting and tile workload (M=N=K=64, 2*64^3 = 524,288 FLOPs).
        - Row 2: Universal 4-Step Schedule & 4-Color Legend (1. Load/Stage -> 2. MMA/Multiply -> 3. Add/Accumulate &
          Sync -> 4. Store/Drain).
  - Bottom Band (4 Columns x 2 Rows = 8 Cards):
      * 7 target ISA assembly/intrinsic cards (x86 AVX-512, Arm SME ZA, NVIDIA Hopper sm_90a, NVIDIA Blackwell sm_100a,
        AMD MI300A gfx942, Tenstorrent Tensix Blackhole, SoftHier v1 Snitch) + 8th summary card contrasting the
        Cross-ISA Transfer Gap and how Alloy's checked lookup grounds all 4 semantic operations.

Usage:
    python3 make_gemm_4color.py
"""

from pathlib import Path
import re
import xml.etree.ElementTree as ET

OUT_DIR = Path(__file__).resolve().parent

# Exact 4 Semantic Operation Colors requested by user
BLUE_FG = "#1D4ED8"
BLUE_BG = "#EFF6FF"
BLUE_BD = "#93C5FD"

ORANGE_FG = "#C2410C"
ORANGE_BG = "#FFF7ED"
ORANGE_BD = "#FDBA74"

PURPLE_FG = "#7E22CE"
PURPLE_BG = "#FAF5FF"
PURPLE_BD = "#D8B4FE"

GREEN_FG = "#15803D"
GREEN_BG = "#F0FDF4"
GREEN_BD = "#86EFAC"

AMP = "&" + "amp;"


def s_load(text: str) -> str:
    return f"<span style='color:{BLUE_FG};font-weight:700;'>{text}</span>"


def s_mma(text: str) -> str:
    return f"<span style='color:{ORANGE_FG};font-weight:700;'>{text}</span>"


def s_sync(text: str) -> str:
    return f"<span style='color:{PURPLE_FG};font-weight:700;'>{text}</span>"


def s_store(text: str) -> str:
    return f"<span style='color:{GREEN_FG};font-weight:700;'>{text}</span>"


def strip_tags(html_line: str) -> str:
    text = re.sub(r"<[^>]+>", "", html_line)
    text = text.replace("&lt;", "<").replace("&gt;", ">").replace(AMP, "&")
    return text


def new_diagram(name: str, width: int, height: int) -> tuple[ET.Element, ET.Element]:
    mxfile = ET.Element("mxfile", host="app.diagrams.net", type="device")
    diagram = ET.SubElement(mxfile, "diagram", name=name, id=f"diag-{name}")
    model = ET.SubElement(
        diagram,
        "mxGraphModel",
        dx="1420",
        dy="820",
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
    fill: str = "#FFFFFF",
    stroke: str = "#64748B",
    stroke_width: int = 2,
    dashed: bool = False,
    align: str = "center",
    valign: str = "middle",
    font_size: int = 11,
    rounded: int = 1,
    arc_size: int = 6,
    spacing_top: int = 4,
    spacing_left: int = 6,
    spacing_right: int = 6,
    spacing_bottom: int = 4,
) -> None:
    dash_str = "dashed=1;dashPattern=6 4;" if dashed else ""
    style = (
        f"rounded={rounded};whiteSpace=wrap;html=1;arcSize={arc_size};"
        f"fillColor={fill};strokeColor={stroke};strokeWidth={stroke_width};{dash_str}"
        f"align={align};verticalAlign={valign};fontFamily=Helvetica;fontSize={font_size};"
        f"fontColor=#0F172A;spacingTop={spacing_top};spacingLeft={spacing_left};"
        f"spacingRight={spacing_right};spacingBottom={spacing_bottom};"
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
    color: str = "#475569",
    stroke_width: int = 2,
    dashed: bool = False,
    exit_x: float | None = None,
    exit_y: float | None = None,
    entry_x: float | None = None,
    entry_y: float | None = None,
    waypoints: list[tuple[int, int]] | None = None,
    font_size: int = 10,
) -> None:
    edge_style = "edgeStyle=orthogonalEdgeStyle;" if waypoints else "edgeStyle=none;"
    parts = [
        f"{edge_style}rounded=1;orthogonalLoop=1;jettySize=auto;html=1;",
        f"endArrow=classic;endFill=1;strokeColor={color};strokeWidth={stroke_width};",
        f"fontFamily=Helvetica;fontSize={font_size};fontColor={color};labelBackgroundColor=#FFFFFF;",
    ]
    if dashed:
        parts.append("dashed=1;dashPattern=5 3;")
    if exit_x is not None:
        parts.append(f"exitX={exit_x};exitY={exit_y};exitDx=0;exitDy=0;")
    if entry_x is not None:
        parts.append(f"entryX={entry_x};entryY={entry_y};entryDx=0;entryDy=0;")
    cell = ET.SubElement(
        root, "mxCell", id=cid, value=label, style="".join(parts), edge="1", parent="1", source=src, target=dst
    )
    geom = ET.SubElement(cell, "mxGeometry", relative="1", **{"as": "geometry"})
    if waypoints:
        arr = ET.SubElement(geom, "Array", **{"as": "points"})
        for px, py in waypoints:
            ET.SubElement(arr, "mxPoint", x=str(px), y=str(py))


def format_isa_card(
    num: int,
    title: str,
    subtitle: str,
    code_lines: list[str],
    contract: str,
) -> str:
    formatted_lines: list[str] = []
    for line in code_lines:
        plain = strip_tags(line)
        assert len(plain) <= 48, f"Card {num} line too long ({len(plain)} > 48 chars): {plain!r}"
        # Preserve leading spaces in HTML rendering
        n_lead = len(line) - len(line.lstrip(" "))
        if n_lead > 0:
            line = ("&nbsp;" * n_lead) + line[n_lead:]
        formatted_lines.append(line)
    code_html = "<br>".join(formatted_lines)
    return (
        f"<div style='font-size:11.5px;margin-bottom:4px;'><b>{num}. {title}</b> "
        f"<span style='font-size:10px;color:#475569;'>({subtitle})</span></div>"
        f"<div style='background-color:#F8FAFC;border:1px solid #CBD5E1;padding:6px 6px;"
        f"font-family:Courier New,monospace;font-size:9.5px;line-height:1.32;color:#0F172A;'>"
        f"{code_html}</div>"
        f"<div style='font-size:9.8px;color:#334155;margin-top:5px;line-height:1.25;'>"
        f"{contract}</div>"
    )


def build_gemm_4color() -> Path:
    mxfile, root = new_diagram("alloy_gemm_4color", 1420, 795)

    # =========================================================================
    # TOP BAND (y=10..242, height=232)
    # Left Column (~42% width = 590px): Visual Geometric Tiled 64x64x64 GEMM
    # =========================================================================
    add_box(
        root,
        "top-left-panel",
        "<b>Tiled 64×64×64 Matrix Multiply-Accumulate ("
        "<i>C</i><sub>64×64</sub> += <i>A</i><sub>64×64</sub> × <i>B</i><sub>64×64</sub>)</b>",
        10,
        10,
        590,
        232,
        fill="#F8FAFC",
        stroke="#94A3B8",
        stroke_width=1,
        dashed=True,
        valign="top",
        font_size=12,
        spacing_top=6,
    )

    # Matrix Tile A (64x64): y=44, h=81 -> center y=84.5
    add_box(
        root,
        "tile-a",
        f"<b style='color:{BLUE_FG};'>Matrix Tile <i>A</i></b><br>"
        f"<span style='font-size:9.8px;color:#1E3A8A;'><b>64 × 64</b> (<i>i, k</i>)<br>"
        f"Row-major / <i>A<sup>T</sup></i><br>HBM / DRAM</span>",
        22,
        44,
        96,
        81,
        fill=BLUE_BG,
        stroke=BLUE_FG,
        stroke_width=2,
        font_size=10.5,
    )

    # Matrix Tile B (64x64): y=143, h=81 -> center y=183.5
    add_box(
        root,
        "tile-b",
        f"<b style='color:{BLUE_FG};'>Matrix Tile <i>B</i></b><br>"
        f"<span style='font-size:9.8px;color:#1E3A8A;'><b>64 × 64</b> (<i>k, j</i>)<br>"
        f"Row / K-major<br>HBM / DRAM</span>",
        22,
        143,
        96,
        81,
        fill=BLUE_BG,
        stroke=BLUE_FG,
        stroke_width=2,
        font_size=10.5,
    )

    # On-Chip Staging Buffer: y=44, h=180
    # y=84.5 is entry_y=0.225; y=183.5 is entry_y=0.775; y=98 is exit_y=0.30
    add_box(
        root,
        "stage-buf",
        f"<b style='color:{BLUE_FG};'>1. Load / Stage</b><br>"
        f"<span style='font-size:9.6px;color:#1E3A8A;line-height:1.25;'>"
        f"Fast On-Chip Storage:<br>"
        f"• ZMM / SVE Vec Regs<br>"
        f"• 128B TMA SMEM<br>"
        f"• XOR-Swizzled LDS<br>"
        f"• L1 Circular Bufs<br>"
        f"• 1 MiB Cluster TCDM</span>",
        166,
        44,
        122,
        180,
        fill=BLUE_BG,
        stroke=BLUE_BD,
        stroke_width=2,
        font_size=10,
    )

    # k-Loop Compute Block container
    add_box(
        root,
        "k-loop-panel",
        "<b><i>k</i>-Loop (<i>k</i> = 0..63)</b>",
        310,
        38,
        138,
        192,
        fill="#FFFFFF",
        stroke="#94A3B8",
        stroke_width=1,
        dashed=True,
        valign="top",
        font_size=10,
        spacing_top=4,
    )

    # Orange MMA / Multiply block: y=62, h=72 -> center y=98
    add_box(
        root,
        "mma-box",
        f"<b style='color:{ORANGE_FG};'>2. MMA / Multiply</b><br>"
        f"<span style='font-size:9.3px;color:#9A3412;'>"
        f"<b><i>A<sub>i,k</sub> · B<sub>k,j</sub></i></b><br>"
        f"FMA / FMOPA / WGMMA<br>"
        f"TCGEN05 / MFMA / FPU<br>"
        f"RedMulE Systolic</span>",
        317,
        62,
        124,
        72,
        fill=ORANGE_BG,
        stroke=ORANGE_FG,
        stroke_width=2,
        font_size=10,
    )

    # Purple Add / Accumulate & Sync block: y=150, h=72 -> center y=186
    add_box(
        root,
        "acc-box",
        f"<b style='color:{PURPLE_FG};'>3. Accum {AMP} Sync</b><br>"
        f"<span style='font-size:9.3px;color:#581C87;'>"
        f"<b><i>C<sub>i,j</sub></i> += prod</b><br>"
        f"ZMM / ZA / TMEM / DST<br>"
        f"Fence, Barrier {AMP} Wait</span>",
        317,
        150,
        124,
        72,
        fill=PURPLE_BG,
        stroke=PURPLE_FG,
        stroke_width=2,
        font_size=10,
    )

    # Green Output Tile C (64x64): y=66, h=150 -> entry_y=0.80 is y=66+120=186!
    add_box(
        root,
        "tile-c",
        f"<b style='color:{GREEN_FG};'>4. Store / Drain</b><br>"
        f"<b style='color:#14532D;'>Output Tile <i>C</i></b><br>"
        f"<span style='font-size:9.6px;color:#14532D;'>"
        f"<b>64 × 64</b> (<i>i, j</i>)<br>"
        f"f32 / f16 Result<br>"
        f"Drained to Memory</span>",
        494,
        66,
        96,
        150,
        fill=GREEN_BG,
        stroke=GREEN_FG,
        stroke_width=2,
        font_size=10,
    )

    # Edges inside Top-Left visual GEMM diagram (exact straight horizontal alignments)
    add_edge(
        root,
        "e-load-a",
        "tile-a",
        "stage-buf",
        label="<b>load A</b>",
        color=BLUE_FG,
        stroke_width=2,
        exit_x=1.0,
        exit_y=0.5,
        entry_x=0.0,
        entry_y=0.225,
        font_size=9,
    )
    add_edge(
        root,
        "e-load-b",
        "tile-b",
        "stage-buf",
        label="<b>load B</b>",
        color=BLUE_FG,
        stroke_width=2,
        exit_x=1.0,
        exit_y=0.5,
        entry_x=0.0,
        entry_y=0.775,
        font_size=9,
    )
    add_edge(
        root,
        "e-stage-mma",
        "stage-buf",
        "mma-box",
        color=ORANGE_FG,
        stroke_width=2,
        exit_x=1.0,
        exit_y=0.30,
        entry_x=0.0,
        entry_y=0.5,
    )
    add_edge(
        root,
        "e-mma-acc",
        "mma-box",
        "acc-box",
        label="<b>+=</b>",
        color=PURPLE_FG,
        stroke_width=2,
        exit_x=0.32,
        exit_y=1.0,
        entry_x=0.32,
        entry_y=0.0,
        font_size=9,
    )
    add_edge(
        root,
        "e-acc-loop",
        "acc-box",
        "mma-box",
        label="<b>next <i>k</i></b>",
        color=PURPLE_FG,
        stroke_width=2,
        dashed=True,
        exit_x=0.75,
        exit_y=0.0,
        entry_x=0.75,
        entry_y=1.0,
        font_size=9,
    )
    add_edge(
        root,
        "e-acc-store",
        "acc-box",
        "tile-c",
        label="<b>store C</b>",
        color=GREEN_FG,
        stroke_width=2,
        exit_x=1.0,
        exit_y=0.5,
        entry_x=0.0,
        entry_y=0.80,
        font_size=9,
    )
    add_edge(
        root,
        "e-init-c",
        "tile-c",
        "acc-box",
        label="<b>load C<sub>0</sub></b>",
        color=BLUE_FG,
        stroke_width=1,
        dashed=True,
        exit_x=0.5,
        exit_y=1.0,
        entry_x=0.5,
        entry_y=1.0,
        waypoints=[(542, 232), (379, 232)],
        font_size=9,
    )

    # =========================================================================
    # TOP BAND - Right Column (~58% width = 800px, x=610..1410)
    # Row 1 (y=10..114, h=104): Mathematical Description
    # =========================================================================
    math_html = (
        "<div style='font-size:12px;margin-bottom:6px;'>"
        f"<b>Mathematical Description {AMP} Tile Workload</b> "
        "<span style='font-size:10.5px;color:#475569;'>"
        "(<i>M = N = K = 64</i> &nbsp;·&nbsp; 2·64<sup>3</sup> = <b>524,288 FLOPs</b> per tile)</span></div>"
        "<div style='font-size:13.5px;margin-bottom:7px;line-height:1.6;'>"
        f"<span style='background-color:{GREEN_BG};border:1px solid {GREEN_BD};padding:2px 7px;'>"
        f"<b style='color:{GREEN_FG};'>store(<i>C<sub>i,j</sub></i>)</b></span>"
        " &nbsp;&larr;&nbsp; "
        f"<span style='background-color:{BLUE_BG};border:1px solid {BLUE_BD};padding:2px 7px;'>"
        f"<b style='color:{BLUE_FG};'>load(<i>C<sub>i,j</sub></i>)</b></span>"
        " &nbsp;"
        f"<span style='background-color:{PURPLE_BG};border:1px solid {PURPLE_BD};padding:2px 7px;'>"
        f"<b style='color:{PURPLE_FG};'>+ &sum;<sub><i>k</i>=0..63</sub> [accumulate {AMP} sync]</b></span>"
        "&nbsp; "
        f"<span style='background-color:{ORANGE_BG};border:1px solid {ORANGE_BD};padding:2px 7px;'>"
        f"<b style='color:{ORANGE_FG};'>MMA_mul(</b> "
        f"<b style='color:{BLUE_FG};'>load(<i>A<sub>i,k</sub></i>)</b> , "
        f"<b style='color:{BLUE_FG};'>load(<i>B<sub>k,j</sub></i>)</b> "
        f"<b style='color:{ORANGE_FG};'>)</b></span>"
        "</div>"
        "<div style='font-size:10.2px;color:#334155;'>"
        "<b>Uniform Semantic Color Mapping:</b> &nbsp;"
        f"<span style='color:{BLUE_FG};font-weight:700;'>■ Load / Stage ({BLUE_FG})</span> &nbsp;·&nbsp; "
        f"<span style='color:{ORANGE_FG};font-weight:700;'>■ MMA / Multiply ({ORANGE_FG})</span> &nbsp;·&nbsp; "
        f"<span style='color:{PURPLE_FG};font-weight:700;'>■ Add / Accumulate {AMP} Sync ({PURPLE_FG})</span> &nbsp;·&nbsp; "
        f"<span style='color:{GREEN_FG};font-weight:700;'>■ Store / Drain ({GREEN_FG})</span>"
        "</div>"
    )
    add_box(
        root,
        "top-right-math",
        math_html,
        610,
        10,
        800,
        104,
        fill="#FFFFFF",
        stroke="#64748B",
        stroke_width=2,
        align="center",
        valign="middle",
        font_size=11,
    )

    # =========================================================================
    # TOP BAND - Right Column Row 2 (y=122..242, h=120):
    # Universal 4-Step Schedule + 4-Color Pill Badges
    # =========================================================================
    add_box(
        root,
        "top-right-sched",
        f"<b>Universal 4-Step Schedule {AMP} Semantic Operation Legend</b>",
        610,
        122,
        800,
        120,
        fill="#F8FAFC",
        stroke="#94A3B8",
        stroke_width=1,
        dashed=True,
        valign="top",
        font_size=11.5,
        spacing_top=5,
    )

    # 4 Horizontal Pill Badges inside Row 2
    add_box(
        root,
        "pill-1",
        f"<b style='color:{BLUE_FG};font-size:11px;'>1. Load / Stage</b><br>"
        f"<span style='font-size:9.3px;color:#1E3A8A;'>"
        f"Off-chip DRAM/HBM &rarr; Regs,<br>128B SMEM, XOR LDS, CB, TCDM</span>",
        622,
        148,
        178,
        52,
        fill=BLUE_BG,
        stroke=BLUE_BD,
        stroke_width=2,
        arc_size=24,
    )
    add_box(
        root,
        "pill-2",
        f"<b style='color:{ORANGE_FG};font-size:11px;'>2. MMA / Multiply</b><br>"
        f"<span style='font-size:9.3px;color:#9A3412;'>"
        f"Vector FMA, outer-product ZA,<br>warpgroup/wave MMA, systolic</span>",
        818,
        148,
        182,
        52,
        fill=ORANGE_BG,
        stroke=ORANGE_BD,
        stroke_width=2,
        arc_size=24,
    )
    add_box(
        root,
        "pill-3",
        f"<b style='color:{PURPLE_FG};font-size:11px;'>3. Add / Accum {AMP} Sync</b><br>"
        f"<span style='font-size:9.3px;color:#581C87;'>"
        f"In-place accumulation + token<br>fences, barriers, {AMP} wait groups</span>",
        1018,
        148,
        186,
        52,
        fill=PURPLE_BG,
        stroke=PURPLE_BD,
        stroke_width=2,
        arc_size=24,
    )
    add_box(
        root,
        "pill-4",
        f"<b style='color:{GREEN_FG};font-size:11px;'>4. Store / Drain</b><br>"
        f"<span style='font-size:9.3px;color:#14532D;'>"
        f"Unpack / drain accumulator tile<br>back to global memory <i>C</i></span>",
        1222,
        148,
        176,
        52,
        fill=GREEN_BG,
        stroke=GREEN_BD,
        stroke_width=2,
        arc_size=24,
    )

    add_edge(root, "ep-12", "pill-1", "pill-2", color=BLUE_FG, stroke_width=2, exit_x=1.0, exit_y=0.5, entry_x=0.0, entry_y=0.5)
    add_edge(root, "ep-23", "pill-2", "pill-3", color=ORANGE_FG, stroke_width=2, exit_x=1.0, exit_y=0.5, entry_x=0.0, entry_y=0.5)
    add_edge(root, "ep-34", "pill-3", "pill-4", color=PURPLE_FG, stroke_width=2, exit_x=1.0, exit_y=0.5, entry_x=0.0, entry_y=0.5)

    add_box(
        root,
        "sched-note",
        "<span style='font-size:10px;color:#334155;'>"
        "<i>Identical math, divergent hardware interfaces: every processor below splits these 4 colored operations "
        "across incompatible memory spaces, synchronization primitives, and tile shapes.</i></span>",
        620,
        204,
        780,
        32,
        fill="none",
        stroke="none",
        stroke_width=0,
        font_size=10,
    )

    # =========================================================================
    # BOTTOM BAND (4 Columns x 2 Rows = 8 Cards, EVERY code line <= 50 chars!)
    # Col widths: 341px, gap_x = 12px -> x = 10, 363, 716, 1069
    # Row 1: y = 254, h = 258
    # Row 2: y = 524, h = 258
    # =========================================================================
    col_x = [10, 363, 716, 1069]
    row_y = [254, 524]
    card_w = 341
    card_h = 258

    # Card 1: x86 AVX-512 (every line <= 48 chars)
    c1_html = format_isa_card(
        1,
        "x86 AVX-512",
        "16-lane f32 ZMM · 0 sync",
        [
            "<span style='color:#64748B;'>// alloy_tile_cpu.h: 16-lane f32 ZMM registers</span>",
            f"acc = {s_load('_mm512_loadu_ps')}(C + i*64+j); <span style='color:#64748B;'>//</span> {s_load('vmovups')}",
            "for (int k = 0; k &lt; 64; ++k) {",
            f"  a = {s_load('_mm512_set1_ps')}(A[i*64+k]); <span style='color:#64748B;'>//</span> {s_load('vbroadcast')}",
            f"  b = {s_load('_mm512_loadu_ps')}(B + k*64+j); <span style='color:#64748B;'>//</span> {s_load('vmovups')}",
            f"  {s_sync('acc')} = {s_mma('_mm512_fmadd_ps')}(a, b, {s_sync('acc')});",
            f"  <span style='color:#64748B;'>// asm:</span> {s_mma('vfmadd231ps')} zmm0, zmm1, {s_sync('zmm2')} <span style='color:#64748B;'>(+=)</span>",
            "}",
            f"{s_store('_mm512_storeu_ps')}(C + i*64+j, acc); <span style='color:#64748B;'>//</span> {s_store('vmovups')}",
        ],
        f"<b>Space {AMP} Sync:</b> Sync L1/L2 &rarr; ZMM vector regs (0 barriers).<br>"
        "<b>Transfer Hazard:</b> Zen 4 double-pumps 512b; mask vs. scalar tail.",
    )
    add_box(
        root,
        "card-1",
        c1_html,
        col_x[0],
        row_y[0],
        card_w,
        card_h,
        fill="#FFFFFF",
        stroke="#CBD5E1",
        stroke_width=2,
        align="left",
        valign="top",
    )

    # Card 2: Arm SME (ZA) (every line <= 48 chars)
    c2_html = format_isa_card(
        2,
        "Arm SME (ZA)",
        "2D ZA tile · smstart/smstop",
        [
            "<span style='color:#64748B;'>// alloy_tile_sme.h: streaming SVE + 2D ZA tile</span>",
            f"<span style='color:#64748B;'>//</span> {s_sync('smstart')}; pg = {s_sync('svwhilelt_b32')}(i0, 64);",
            "for (int64_t r = 0; r &lt; cnt; ++r)",
            f"  {s_load('svld1_hor_za32')}(0, r, pg, C + (i0+r)*64 + j0);",
            "for (int64_t p = 0; p &lt; 64; ++p) {",
            f"  va = {s_load('svld1_f32')}(rows, At + p*64 + i0);",
            f"  vb = {s_load('svld1_f32')}(cols, B  + p*64 + j0);",
            f"  {s_mma('svmopa_za32_f32_m')}({s_sync('0, rows, cols')}, va, vb);",
            f"}} <span style='color:#64748B;'>//</span> {s_sync('svread_hor_za32 / svadd')}; {s_sync('smstop')}",
            f"for (r=0;r&lt;cnt;++r) {s_store('svst1_hor_za32')}(0,r,pg,C);",
        ],
        f"<b>Space {AMP} Sync:</b> Streaming SVE Z-regs &rarr; 2D <font face='Courier New'>za0.s</font> accumulator.<br>"
        "<b>Transfer Hazard:</b> No streaming gather; requires transposed <i>A<sup>T</sup></i>.",
    )
    add_box(
        root,
        "card-2",
        c2_html,
        col_x[1],
        row_y[0],
        card_w,
        card_h,
        fill="#FFFFFF",
        stroke="#CBD5E1",
        stroke_width=2,
        align="left",
        valign="top",
    )

    # Card 3: NVIDIA Hopper (sm_90a) (every line <= 48 chars)
    c3_html = format_isa_card(
        3,
        "NVIDIA Hopper (<font face='Courier New'>sm_90a</font>)",
        "128-thr warpgroup · TMA",
        [
            "<span style='color:#64748B;'>// alloy_tile_sm90.cuh: 128B TMA swizzle SMEM</span>",
            f"if (tid==0) {{ {s_sync('mbarrier.arrive.expect_tx')}(bar); }}",
            f"if (tid==0) {{ {s_load('cp.async.bulk.tensor')}(sA, tmA);",
            f"              {s_load('cp.async.bulk.tensor')}(sB, tmB); }}",
            f"{s_sync('mbarrier.try_wait.parity')}(bar, phase);",
            f"{s_sync('wgmma.fence.sync.aligned')};",
            "for (int kk = 0; kk &lt; 4; ++kk) <span style='color:#64748B;'>// 4x m64n64k16</span>",
            f"  {s_mma('wgmma.mma_async.sync.aligned')} {s_sync('d')}, da, db;",
            f"{s_sync('wgmma.commit_group')}; {s_sync('wgmma.wait_group 0')};",
            f"{s_store('st.global.v2.f32')}(C + r*N + c, float2(d0, d1));",
        ],
        f"<b>Space {AMP} Sync:</b> Async TMA &rarr; 128B SMEM &rarr; warpgroup regs.<br>"
        "<b>Transfer Hazard:</b> Needs <font face='Courier New'>sm_90a</font>, <font face='Courier New'>expect_tx</font>, <font face='Courier New'>wgmma.fence</font>, 128B map.",
    )
    add_box(
        root,
        "card-3",
        c3_html,
        col_x[2],
        row_y[0],
        card_w,
        card_h,
        fill="#FFFFFF",
        stroke="#CBD5E1",
        stroke_width=2,
        align="left",
        valign="top",
    )

    # Card 4: NVIDIA Blackwell (sm_100a) (every line <= 48 chars)
    c4_html = format_isa_card(
        4,
        "NVIDIA Blackwell (<font face='Courier New'>sm_100a</font>)",
        "1-thr issue · TMEM",
        [
            "<span style='color:#64748B;'>// PTX sm_100a: Tensor Memory (TMEM) vs. regs</span>",
            f"{s_sync('tcgen05.alloc.cta_group::1.sync')}(tmem_slot,64);",
            f"if (tid==0) {{ {s_load('cp.async.bulk.tensor')}(sA, tmA);",
            f"              {s_load('tcgen05.cp.cta_group::1')}(sB,tmB);}}",
            f"{s_sync('mbarrier.try_wait.parity')}(bar, phase);",
            f"if (tid==0) {{ {s_mma('tcgen05.mma.cta_group::1')}(",
            f"                [{s_sync('tmem')}], da, db, idesc, 1);",
            f"              {s_sync('tcgen05.commit')}(mbar); }}",
            f"{s_sync('mbarrier.try_wait')}(mbar); {s_sync('tcgen05.ld')}(r,[tmem]);",
            f"{s_store('st.global.f32')}(C+r*N+c, r); {s_sync('tcgen05.dealloc')}();",
        ],
        f"<b>Space {AMP} Sync:</b> Single-thread <font face='Courier New'>tcgen05.mma</font> into dedicated TMEM.<br>"
        "<b>Transfer Hazard:</b> Intra-vendor break: Hopper <font face='Courier New'>wgmma</font> fails on <font face='Courier New'>sm_100a</font>.",
    )
    add_box(
        root,
        "card-4",
        c4_html,
        col_x[3],
        row_y[0],
        card_w,
        card_h,
        fill="#FFFFFF",
        stroke="#CBD5E1",
        stroke_width=2,
        align="left",
        valign="top",
    )

    # Card 5: AMD MI300A (gfx942) (every line <= 48 chars)
    c5_html = format_isa_card(
        5,
        "AMD MI300A (<font face='Courier New'>gfx942</font>)",
        "4×wave64 · 64-lane wavefront",
        [
            f"<span style='color:#64748B;'>// alloy_tile_cdna.hip.h: XOR LDS c ^ (r {AMP} 7)</span>",
            f"sA[r*8 + (c^(r{AMP}7))] = {s_load('global_load')}(A+r*rb+at);",
            f"sB[r*8 + (c^(r{AMP}7))] = {s_load('global_load')}(B+r*rb+at);",
            f"{s_sync('s_waitcnt vmcnt(0)')}; {s_sync('__syncthreads()')};",
            "for (int p = 0; p &lt; 4; ++p) { <span style='color:#64748B;'>// 8x 32x32x8</span>",
            f"  ca = {s_load('ds_read_b128')}(sA + ra*8 + (ch^(ra{AMP}7)));",
            f"  cb = {s_load('ds_read_b128')}(sB + rb*8 + (ch^(rb{AMP}7)));",
            f"  {s_sync('s_waitcnt lgkmcnt(0)')};",
            f"  {s_sync('acc')} = {s_mma('v_mfma_f32_32x32x8_bf16')}(ca, cb, {s_sync('acc')});",
            f"}} {s_store('global_store')}(C + row*N + col, acc[g]);",
        ],
        f"<b>Space {AMP} Sync:</b> Global &rarr; XOR-swizzled LDS &rarr; 64-lane wave AGPRs.<br>"
        "<b>Transfer Hazard:</b> Unswizzled LDS bank-conflicts; FNUZ vs. OCP FP8.",
    )
    add_box(
        root,
        "card-5",
        c5_html,
        col_x[0],
        row_y[1],
        card_w,
        card_h,
        fill="#FFFFFF",
        stroke="#CBD5E1",
        stroke_width=2,
        align="left",
        valign="top",
    )

    # Card 6: Tenstorrent Tensix (Blackhole) (every line <= 48 chars)
    c6_html = format_isa_card(
        6,
        "Tenstorrent Tensix (Blackhole)",
        "32×32 tiles · 5 RISC-V",
        [
            "<span style='color:#64748B;'>// tensix.toml: noc_async_read -&gt; L1 CBs c0,c1</span>",
            f"{s_mma('mm_init')}(c0, c1, c16); <span style='color:#64748B;'>// 0.6x vs matmul_init</span>",
            f"{s_load('cb_wait_front')}(c0, 4); {s_load('cb_wait_front')}(c1, 4);",
            "for (uint32_t i = 0; i &lt; 2; ++i) <span style='color:#64748B;'>// 2x2 tiles</span>",
            "  for (uint32_t j = 0; j &lt; 2; ++j) {",
            f"    {s_sync('tile_regs_acquire')}(); {s_load('copy_tile')}(c2,i*2+j,0);",
            "    for (uint32_t k = 0; k &lt; 2; ++k)",
            f"      {s_mma('matmul_tiles')}(c0, c1, i*2+k, k*2+j, {s_sync('0')}, 0);",
            f"    {s_sync('tile_regs_commit')}(); {s_sync('tile_regs_wait')}();",
            f"    {s_store('pack_tile')}(0, c16); {s_store('cb_push_back')}(c16, 1);",
            f"    {s_sync('tile_regs_release')}(); }} {s_sync('cb_pop_front')}(c0,4);",
        ],
        f"<b>Space {AMP} Sync:</b> Split reader/compute/writer cores via L1 CBs {AMP} DST.<br>"
        "<b>Transfer Hazard:</b> FPU truncates f32&rarr;TF32; <font face='Courier New'>tt-metal</font> 0.6x vs 0.8x drift.",
    )
    add_box(
        root,
        "card-6",
        c6_html,
        col_x[1],
        row_y[1],
        card_w,
        card_h,
        fill="#FFFFFF",
        stroke="#CBD5E1",
        stroke_width=2,
        align="left",
        valign="top",
    )

    # Card 7: SoftHier v1 (Snitch) (every line <= 48 chars)
    c7_html = format_isa_card(
        7,
        "SoftHier v1 (Snitch)",
        "Scratchpad iDMA + RedMulE",
        [
            "<span style='color:#64748B;'>// softhier.toml: DMA core + RedMulE / FPU SSR</span>",
            "if (flex_is_dm_core()) { <span style='color:#64748B;'>// L2/HBM -&gt; TCDM</span>",
            f"  {s_load('flex_dma_async_2d')}(a_tcdm, A, 128,128,lda,64);",
            f"  {s_load('flex_dma_async_2d')}(b_tcdm, B, 128,128,ldb,64);",
            f"  {s_sync('flex_dma_async_wait_all')}();",
            f"}} {s_sync('flex_intra_cluster_sync')}(); <span style='color:#64748B;'>//</span> {s_sync('flex_barrier')}",
            "if (flex_is_first_core()) { <span style='color:#64748B;'>//</span> " + s_mma("redmule_gemm"),
            f"  {s_mma('flex_redmule_config')}(64, 64, 64); <span style='color:#64748B;'>// (m,k,n)!</span>",
            f"  {s_mma('flex_redmule_trigger')}(a_tcdm, b_tcdm, {s_sync('c_tcdm')});",
            f"  {s_sync('flex_redmule_wait')}(); }}",
            f"if (dm) {s_store('flex_dma_async_2d')}(C,c_tcdm,128,ldc,64);",
        ],
        f"<b>Space {AMP} Sync:</b> Explicit 2D iDMA L2/HBM &harr; TCDM + cluster sync.<br>"
        "<b>Transfer Hazard:</b> Core HBM loads trap; RedMulE takes <font face='Courier New'>(m,k,n)</font> order.",
    )
    add_box(
        root,
        "card-7",
        c7_html,
        col_x[2],
        row_y[1],
        card_w,
        card_h,
        fill="#FFFFFF",
        stroke="#CBD5E1",
        stroke_width=2,
        align="left",
        valign="top",
    )

    # Card 8: Cross-ISA Transfer Gap (Why Alloy?)
    c8_html = (
        "<div style='font-size:11.5px;margin-bottom:4px;color:#1E1B4B;'>"
        "<b>8. Cross-ISA Transfer Gap (Why Alloy?)</b></div>"
        "<div style='font-size:9.8px;color:#1E293B;line-height:1.34;'>"
        "<b>7 Incompatible Contracts for 1 Equation:</b><br>"
        f"• {s_load('1. Load / Stage:')} 7 disjoint staging paths (ZMM vs. transposed <i>A<sup>T</sup></i> ZA vs. "
        f"128B TMA vs. XOR LDS <font face='Courier New'>c^(r{AMP}7)</font> vs. L1 CBs vs. iDMA TCDM where direct HBM loads trap).<br>"
        f"• {s_mma('2. MMA / Multiply:')} 7 distinct opcodes {AMP} silent precision rules (Tensix FPU truncates f32&rarr;TF32; "
        "CDNA3 FNUZ vs. Hopper OCP FP8; SoftHier <font face='Courier New'>(m,k,n)</font> order).<br>"
        f"• {s_sync('3. Accum &amp; Sync:')} Zero-shot agents mix Hopper <font face='Courier New'>wgmma</font> regs into "
        "Blackwell TMEM, or drop <font face='Courier New'>mbarrier</font>, <font face='Courier New'>s_waitcnt</font>, "
        "<font face='Courier New'>cb_wait_front</font>, or <font face='Courier New'>tile_regs_wait</font>.<br>"
        f"• {s_store('4. Store / Drain:')} Vector stores vs. tile slice unpacks vs. DMA drains."
        "</div>"
        "<div style='background-color:#EEF2FF;border:1px solid #6366F1;padding:6px 6px;margin-top:6px;"
        "font-size:9.8px;color:#1E1B4B;line-height:1.28;'>"
        "<b>How Alloy Grounds Transfer:</b> One semantic query (<font face='Courier New'>alloy_isa ask</font> / "
        "<font face='Courier New'>ask_all</font> / <font face='Courier New'>tile</font>) returns execution-checked "
        "code covering all 4 operations, sync tokens, and variant verdicts per target."
        "</div>"
    )
    add_box(
        root,
        "card-8",
        c8_html,
        col_x[3],
        row_y[1],
        card_w,
        card_h,
        fill="#F8FAFC",
        stroke="#4F46E5",
        stroke_width=2,
        align="left",
        valign="top",
    )

    out_path = OUT_DIR / "alloy_gemm_4color.drawio"
    ET.indent(mxfile)
    ET.ElementTree(mxfile).write(out_path, encoding="utf-8", xml_declaration=True)
    return out_path


if __name__ == "__main__":
    out = build_gemm_4color()
    print(f"Wrote {out}")
