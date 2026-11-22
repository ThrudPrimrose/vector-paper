#!/usr/bin/env python3
"""Generate publication-grade, iconography-rich draw.io XML diagrams for the ICS '27 Alloy paper.

Visual language inspired by the NestForge pipeline slides (chevron stage banners, soft-tinted
iconographic cards, compiler x FP-level heatmap matrix with winning star, deterministic gear vs.
coding-agent robot badges, and top dashed feedback loop) combined with official logos extracted
from existing vectorization diagrams (DaCe, NumPy, C++, Python, GNU GCC, LLVM).

Outputs:
  1. alloy_overview_pipeline.drawio  (End-to-end Alloy transfer-tuning architecture)
  2. alloy_per_scope_sweep.drawio    (Upgraded Tool 2: per-scope codegen sweep & selection)
  3. alloy_cross_isa_lookup.drawio   (Upgraded Tool 1: checked cross-ISA lookup & math ladder)
"""

from __future__ import annotations

import base64
from pathlib import Path
import re
import xml.etree.ElementTree as ET

OUT_DIR = Path(__file__).resolve().parent
WORKFLOW_SRC = OUT_DIR / "alloy_workflow.drawio"
VEC_PIPE_SRC = Path("/tmp/gdrive_visuals/vectorization_pipeline.drawio")


def load_embedded_pngs() -> dict[str, str]:
    """Extract base64 PNG payloads (draw.io data:image/png,<b64> format) from existing project diagrams."""
    icons: dict[str, str] = {}

    # Mapping of known cell IDs -> semantic icon names
    wf_map = {
        "taiwbFhAwXaF9Ebom2k--74": "cpp",
        "taiwbFhAwXaF9Ebom2k--75": "numpy",
        "taiwbFhAwXaF9Ebom2k--76": "python",
        "R7YQS9j6T7NX4j1Bsfz7-14": "dace",
    }
    if WORKFLOW_SRC.exists():
        tree = ET.parse(WORKFLOW_SRC)
        for cell in tree.iter("mxCell"):
            cid = cell.get("id", "")
            if cid in wf_map:
                m = re.search(r"image=data:image/png,([^;]+)", cell.get("style", ""))
                if m:
                    icons[wf_map[cid]] = m.group(1)

    vp_map = {
        "EKqXYT-fuOtWVz4x9hbZ-23": "gcc",
        "EKqXYT-fuOtWVz4x9hbZ-24": "llvm",
    }
    if VEC_PIPE_SRC.exists():
        tree = ET.parse(VEC_PIPE_SRC)
        for cell in tree.iter("mxCell"):
            cid = cell.get("id", "")
            if cid in vp_map:
                m = re.search(r"image=data:image/png,([^;]+)", cell.get("style", ""))
                if m:
                    icons[vp_map[cid]] = m.group(1)

    return icons


def svg_b64(svg_str: str) -> str:
    return base64.b64encode(svg_str.strip().encode("utf-8")).decode("ascii")


def make_robot_svg(stroke: str, fill_light: str, eye: str = "#FFFFFF") -> str:
    return svg_b64(f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <circle cx="32" cy="32" r="30" fill="#FFFFFF" stroke="{stroke}" stroke-width="4"/>
  <line x1="32" y1="10" x2="32" y2="17" stroke="{stroke}" stroke-width="3.5" stroke-linecap="round"/>
  <circle cx="32" cy="9" r="3.5" fill="{stroke}"/>
  <rect x="16" y="18" width="32" height="24" rx="6" fill="{fill_light}" stroke="{stroke}" stroke-width="3.5"/>
  <circle cx="25" cy="29" r="3.5" fill="{stroke}"/>
  <circle cx="39" cy="29" r="3.5" fill="{stroke}"/>
  <rect x="23" y="36" width="18" height="3" rx="1.5" fill="{stroke}"/>
  <rect x="11" y="25" width="4" height="10" rx="2" fill="{stroke}"/>
  <rect x="49" y="25" width="4" height="10" rx="2" fill="{stroke}"/>
  <path d="M22 46 Q32 52 42 46" fill="none" stroke="{stroke}" stroke-width="3" stroke-linecap="round"/>
</svg>
""")


def make_gear_svg(color: str = "#334155") -> str:
    return svg_b64(f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">
  <g fill="none" stroke="{color}" stroke-width="3.2" stroke-linejoin="round">
    <path d="M20 5h8l1.6 5.2a14 14 0 0 1 4.2 1.8l4.8-2.6 5.6 5.6-2.6 4.8a14 14 0 0 1 1.8 4.2L43 20v8l-5.2 1.6a14 14 0 0 1-1.8 4.2l2.6 4.8-5.6 5.6-4.8-2.6a14 14 0 0 1-4.2 1.8L28 43h-8l-1.6-5.2a14 14 0 0 1-4.2-1.8l-4.8 2.6-5.6-5.6 2.6-4.8a14 14 0 0 1-1.8-4.2L5 28v-8l5.2-1.6a14 14 0 0 1 1.8-4.2l-2.6-4.8 5.6-5.6 4.8 2.6a14 14 0 0 1 4.2-1.8z" transform="scale(0.92) translate(2,2)"/>
    <circle cx="24" cy="24" r="7.5" fill="#FFFFFF"/>
  </g>
</svg>
""")


def make_star_svg(fill: str = "#FFFFFF") -> str:
    return svg_b64(f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40">
  <polygon points="20,4 24.9,14.2 36,15.8 28,23.6 29.9,34.7 20,29.4 10.1,34.7 12,23.6 4,15.8 15.1,14.2" fill="{fill}"/>
</svg>
""")


def make_shield_svg(stroke: str = "#DC2626", fill: str = "#FEE2E2") -> str:
    return svg_b64(f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">
  <path d="M24 4 L40 10 V23 C40 33.5 32.8 40.8 24 44 C15.2 40.8 8 33.5 8 23 V10 Z" fill="{fill}" stroke="{stroke}" stroke-width="3.2" stroke-linejoin="round"/>
  <path d="M16 24 L21.5 29.5 L33 17.5" fill="none" stroke="{stroke}" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
""")


def make_lib_svg(accent: str = "#0F172A") -> str:
    return svg_b64(f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 76">
  <path d="M10 4 H42 L56 18 V70 C56 72 54 74 52 74 H10 C8 74 6 72 6 70 V8 C6 6 8 4 10 4 Z" fill="#FFFFFF" stroke="{accent}" stroke-width="3.5" stroke-linejoin="round"/>
  <path d="M42 4 V18 H56" fill="#E2E8F0" stroke="{accent}" stroke-width="3.2" stroke-linejoin="round"/>
  <circle cx="24" cy="28" r="6" fill="none" stroke="{accent}" stroke-width="3"/>
  <circle cx="38" cy="34" r="4.5" fill="none" stroke="{accent}" stroke-width="2.6"/>
  <rect x="4" y="46" width="56" height="20" rx="4" fill="{accent}"/>
  <text x="32" y="60.5" font-family="Helvetica,Arial,sans-serif" font-size="13.5" font-weight="700" fill="#FFFFFF" text-anchor="middle">lib.so</text>
</svg>
""")


def make_folder_svg(stroke: str = "#4F46E5", fill: str = "#EEF2FF") -> str:
    return svg_b64(f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 56">
  <path d="M6 12 C6 9 8 7 11 7 H24 L30 14 H53 C56 14 58 16 58 19 V45 C58 48 56 50 53 50 H11 C8 50 6 48 6 45 Z" fill="{fill}" stroke="{stroke}" stroke-width="3.2" stroke-linejoin="round"/>
  <line x1="16" y1="26" x2="46" y2="26" stroke="{stroke}" stroke-width="2.8" stroke-linecap="round"/>
  <line x1="16" y1="34" x2="40" y2="34" stroke="{stroke}" stroke-width="2.8" stroke-linecap="round"/>
  <line x1="16" y1="42" x2="32" y2="42" stroke="{stroke}" stroke-width="2.8" stroke-linecap="round"/>
</svg>
""")


def make_roofline_svg() -> str:
    return svg_b64("""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 88 46">
  <rect x="1" y="1" width="86" height="44" rx="4" fill="#FFFBEB" stroke="#FCD34D" stroke-width="1.5"/>
  <line x1="12" y1="38" x2="80" y2="38" stroke="#78350F" stroke-width="1.8"/>
  <line x1="12" y1="38" x2="12" y2="8" stroke="#78350F" stroke-width="1.8"/>
  <polyline points="14,36 42,13 78,13" fill="none" stroke="#B45309" stroke-width="2.8" stroke-linejoin="round"/>
  <line x1="42" y1="13" x2="42" y2="38" stroke="#D97706" stroke-width="1.3" stroke-dasharray="3,2"/>
  <circle cx="56" cy="18" r="3.4" fill="#059669"/>
  <circle cx="30" cy="29" r="2.8" fill="#94A3B8"/>
  <text x="58" y="32" font-family="Helvetica,Arial,sans-serif" font-size="8.5" font-weight="700" fill="#92400E">m=0.05</text>
</svg>
""")


def make_ci_svg() -> str:
    return svg_b64("""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 92 46">
  <rect x="1" y="1" width="90" height="44" rx="4" fill="#ECFDF5" stroke="#6EE7B7" stroke-width="1.5"/>
  <line x1="12" y1="15" x2="38" y2="15" stroke="#059669" stroke-width="2.4"/>
  <line x1="12" y1="11" x2="12" y2="19" stroke="#059669" stroke-width="2"/>
  <line x1="38" y1="11" x2="38" y2="19" stroke="#059669" stroke-width="2"/>
  <circle cx="25" cy="15" r="3.4" fill="#059669"/>
  <line x1="48" y1="31" x2="78" y2="31" stroke="#64748B" stroke-width="2.2"/>
  <line x1="48" y1="27" x2="48" y2="35" stroke="#64748B" stroke-width="1.8"/>
  <line x1="78" y1="27" x2="78" y2="35" stroke="#64748B" stroke-width="1.8"/>
  <circle cx="63" cy="31" r="3.1" fill="#64748B"/>
  <line x1="43" y1="7" x2="43" y2="39" stroke="#10B981" stroke-width="1.4" stroke-dasharray="3,2"/>
  <text x="46" y="17.5" font-family="Helvetica,Arial,sans-serif" font-size="7.4" font-weight="700" fill="#047857">95% CI win</text>
  <text x="11" y="34" font-family="Helvetica,Arial,sans-serif" font-size="7.5" fill="#475569">default</text>
</svg>
""")


def make_sdfg_mini_svg() -> str:
    return svg_b64("""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 64">
  <ellipse cx="48" cy="10" rx="14" ry="7" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="2"/>
  <text x="48" y="12.8" font-family="Helvetica,Arial,sans-serif" font-size="8" font-weight="700" fill="#1E3A8A" text-anchor="middle">IN</text>
  <polygon points="18,24 78,24 88,33 78,42 18,42 8,33" fill="#DBEAFE" stroke="#1D4ED8" stroke-width="2"/>
  <text x="48" y="35.8" font-family="Helvetica,Arial,sans-serif" font-size="8.5" font-weight="700" fill="#1E3A8A" text-anchor="middle">Map [0:N]</text>
  <ellipse cx="48" cy="54" rx="14" ry="7" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="2"/>
  <text x="48" y="56.8" font-family="Helvetica,Arial,sans-serif" font-size="8" font-weight="700" fill="#1E3A8A" text-anchor="middle">OUT</text>
  <line x1="48" y1="17" x2="48" y2="24" stroke="#1D4ED8" stroke-width="1.8"/>
  <line x1="48" y1="42" x2="48" y2="47" stroke="#1D4ED8" stroke-width="1.8"/>
</svg>
""")


def new_diagram(name: str, width: int, height: int) -> tuple[ET.Element, ET.Element]:
    mxfile = ET.Element("mxfile", host="app.diagrams.net", type="device")
    diagram = ET.SubElement(mxfile, "diagram", name=name, id=f"diag-{name}")
    model = ET.SubElement(
        diagram,
        "mxGraphModel",
        dx=str(width),
        dy=str(height),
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
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    fill: str = "#FFFFFF",
    stroke: str = "#CBD5E1",
    stroke_width: float = 1.8,
    dashed: bool = False,
    align: str = "center",
    valign: str = "middle",
    font_size: float = 11,
    font_color: str = "#0F172A",
    rounded: int = 1,
    arc_size: int = 10,
    spacing_top: int = 3,
    spacing_left: int = 5,
    spacing_right: int = 5,
    spacing_bottom: int = 3,
    extra_style: str = "",
) -> None:
    dash_str = "dashed=1;dashPattern=6 4;" if dashed else ""
    style = (
        f"rounded={rounded};whiteSpace=wrap;html=1;arcSize={arc_size};"
        f"fillColor={fill};strokeColor={stroke};strokeWidth={stroke_width};{dash_str}"
        f"align={align};verticalAlign={valign};fontFamily=Helvetica;fontSize={font_size};"
        f"fontColor={font_color};spacingTop={spacing_top};spacingLeft={spacing_left};"
        f"spacingRight={spacing_right};spacingBottom={spacing_bottom};{extra_style}"
    )
    cell = ET.SubElement(root, "mxCell", id=cid, value=html_label, style=style, vertex="1", parent="1")
    ET.SubElement(cell, "mxGeometry", x=str(x), y=str(y), width=str(w), height=str(h), **{"as": "geometry"})


def add_chevron(
    root: ET.Element,
    cid: str,
    html_label: str,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    fill: str,
    size: int = 18,
    font_size: float = 13,
) -> None:
    style = (
        f"shape=step;perimeter=stepPerimeter;whiteSpace=wrap;html=1;fixedSize=1;size={size};"
        f"fillColor={fill};strokeColor=#FFFFFF;strokeWidth=2;"
        f"fontFamily=Helvetica;fontSize={font_size};fontColor=#FFFFFF;fontStyle=1;"
        f"align=center;verticalAlign=middle;spacingLeft=10;spacingRight=8;"
    )
    cell = ET.SubElement(root, "mxCell", id=cid, value=html_label, style=style, vertex="1", parent="1")
    ET.SubElement(cell, "mxGeometry", x=str(x), y=str(y), width=str(w), height=str(h), **{"as": "geometry"})


def add_image(
    root: ET.Element,
    cid: str,
    fmt: str,
    b64_data: str,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    label: str = "",
    font_size: float = 9.5,
    font_color: str = "#334155",
) -> None:
    style = (
        f"shape=image;verticalLabelPosition=bottom;labelBackgroundColor=none;verticalAlign=top;"
        f"aspect=fixed;imageAspect=0;html=1;fontFamily=Helvetica;fontSize={font_size};"
        f"fontColor={font_color};image=data:image/{fmt},{b64_data};"
    )
    cell = ET.SubElement(root, "mxCell", id=cid, value=label, style=style, vertex="1", parent="1")
    ET.SubElement(cell, "mxGeometry", x=str(x), y=str(y), width=str(w), height=str(h), **{"as": "geometry"})


def add_text(
    root: ET.Element,
    cid: str,
    html_label: str,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    font_size: float = 10.5,
    color: str = "#1E293B",
    align: str = "center",
    valign: str = "middle",
    extra: str = "",
) -> None:
    style = (
        f"text;html=1;strokeColor=none;fillColor=none;align={align};verticalAlign={valign};"
        f"whiteSpace=wrap;rounded=0;fontFamily=Helvetica;fontSize={font_size};fontColor={color};{extra}"
    )
    cell = ET.SubElement(root, "mxCell", id=cid, value=html_label, style=style, vertex="1", parent="1")
    ET.SubElement(cell, "mxGeometry", x=str(x), y=str(y), width=str(w), height=str(h), **{"as": "geometry"})


def add_edge(
    root: ET.Element,
    cid: str,
    src: str | None,
    dst: str | None,
    *,
    label: str = "",
    color: str = "#475569",
    stroke_width: float = 2.0,
    dashed: bool = False,
    exit_x: float | None = None,
    exit_y: float | None = None,
    entry_x: float | None = None,
    entry_y: float | None = None,
    waypoints: list[tuple[float, float]] | None = None,
    src_pt: tuple[float, float] | None = None,
    dst_pt: tuple[float, float] | None = None,
    font_size: float = 10,
    orthogonal: bool = True,
) -> None:
    estyle = "edgeStyle=orthogonalEdgeStyle;" if orthogonal else "edgeStyle=none;"
    parts = [
        f"{estyle}rounded=1;orthogonalLoop=1;jettySize=auto;html=1;",
        f"endArrow=block;endFill=1;strokeColor={color};strokeWidth={stroke_width};",
        f"fontFamily=Helvetica;fontSize={font_size};fontColor={color};labelBackgroundColor=#FFFFFF;",
    ]
    if dashed:
        parts.append("dashed=1;dashPattern=6 4;")
    if exit_x is not None:
        parts.append(f"exitX={exit_x};exitY={exit_y};exitDx=0;exitDy=0;")
    if entry_x is not None:
        parts.append(f"entryX={entry_x};entryY={entry_y};entryDx=0;entryDy=0;")
    attrs = {"id": cid, "value": label, "style": "".join(parts), "edge": "1", "parent": "1"}
    if src is not None:
        attrs["source"] = src
    if dst is not None:
        attrs["target"] = dst
    cell = ET.SubElement(root, "mxCell", **attrs)
    geom = ET.SubElement(cell, "mxGeometry", relative="1", **{"as": "geometry"})
    if src_pt is not None:
        ET.SubElement(geom, "mxPoint", x=str(src_pt[0]), y=str(src_pt[1]), **{"as": "sourcePoint"})
    if dst_pt is not None:
        ET.SubElement(geom, "mxPoint", x=str(dst_pt[0]), y=str(dst_pt[1]), **{"as": "targetPoint"})
    if waypoints:
        arr = ET.SubElement(geom, "Array", **{"as": "points"})
        for px, py in waypoints:
            ET.SubElement(arr, "mxPoint", x=str(px), y=str(py))


def add_pill(
    root: ET.Element,
    cid: str,
    text: str,
    x: float,
    y: float,
    w: float,
    h: float,
    icon_b64: str,
    *,
    stroke: str = "#64748B",
    fill: str = "#FFFFFF",
    font_size: float = 9.8,
) -> None:
    add_box(
        root, cid, f"<span style='padding-left:18px;'>{text}</span>",
        x, y, w, h, fill=fill, stroke=stroke, stroke_width=1.4,
        arc_size=50, font_size=font_size, align="center", spacing_left=20, spacing_right=6
    )
    add_image(root, f"{cid}-ic", "svg+xml", icon_b64, x + 5, y + (h - 18) / 2, 18, 18)


# =============================================================================
# FIGURE 1 (NEW): Alloy End-to-End Transfer-Tuning Architecture (NestForge style)
# =============================================================================
def build_overview_pipeline(icons: dict[str, str]) -> Path:
    mxfile, root = new_diagram("alloy_overview_pipeline", 1290, 448)

    gear_svg = make_gear_svg("#334155")
    robot_green = make_robot_svg("#15803D", "#DCFCE7")
    robot_purple = make_robot_svg("#7E22CE", "#F3E8FF")
    star_white = make_star_svg("#FFFFFF")
    shield_red = make_shield_svg("#DC2626", "#FEE2E2")
    lib_svg = make_lib_svg("#0F172A")
    folder_svg = make_folder_svg("#4F46E5", "#EEF2FF")
    sdfg_svg = make_sdfg_mini_svg()

    # ------------------------------------------------------------------
    # Top Feedback Loop (Stage 5 Workspace -> Stage 2 Agent Schedule)
    # ------------------------------------------------------------------
    add_edge(
        root, "fb-arc", None, None,
        color="#7E22CE", stroke_width=2.2, dashed=True,
        src_pt=(1090, 74), dst_pt=(392, 74),
        waypoints=[(1090, 32), (392, 32)],
    )
    add_image(root, "fb-bot", "svg+xml", robot_purple, 704, 12, 42, 42)
    add_text(
        root, "fb-lbl-r",
        "<b style='color:#7E22CE;'>6. Feedback: compiler remarks, ranked report &amp; Tool 1 hints</b>",
        752, 10, 325, 22, font_size=10.5, color="#7E22CE", align="left"
    )
    add_text(
        root, "fb-lbl-l",
        "<b style='color:#7E22CE;'>Edit scopes or re-query</b>",
        245, 36, 142, 24, font_size=10, color="#7E22CE", align="right"
    )

    # ------------------------------------------------------------------
    # Left Inputs (NumPy, C/C++, Python)
    # ------------------------------------------------------------------
    if "numpy" in icons:
        add_image(root, "in-np", "png", icons["numpy"], 6, 134, 66, 30, label="", font_size=9.5)
    if "cpp" in icons:
        add_image(root, "in-cpp", "png", icons["cpp"], 18, 186, 40, 44, label="<b>Plain C/C++</b>", font_size=9.5)
    if "python" in icons:
        add_image(root, "in-py", "png", icons["python"], 18, 266, 40, 40, label="<b>Agent Code</b>", font_size=9.5)

    add_edge(root, "e-in-1", None, None, color="#334155", stroke_width=2.2, src_pt=(72, 210), dst_pt=(90, 210), orthogonal=False)

    # ------------------------------------------------------------------
    # 5-Stage Interlocking Chevron Banner (y=74..128, h=54)
    # ------------------------------------------------------------------
    chev_y, chev_h = 74, 52
    # Stage x/w coordinates (cards align cleanly underneath)
    stages = [
        ("ch-1", "1. Discover Host",        92, 186, "#5B21B6"),
        ("ch-2", "2. Agent Schedule",      270, 200, "#1D4ED8"),
        ("ch-3", "3. Tool 1: alloy_isa",   462, 248, "#0369A1"),
        ("ch-4", "4. Tool 2: alloy_sweep", 702, 270, "#0F766E"),
        ("ch-5", "5. Verify &amp; Select", 964, 214, "#B91C1C"),
    ]
    for cid, lbl, sx, sw, col in stages:
        add_chevron(root, cid, lbl, sx, chev_y, sw, chev_h, fill=col, size=16, font_size=12.5)

    # ------------------------------------------------------------------
    # Card 1: Discover Host (x=94, w=174, y=138..354)
    # ------------------------------------------------------------------
    card_y, card_h = 138, 216
    add_box(root, "c1", "", 94, card_y, 174, card_h, fill="#F5F3FF", stroke="#C4B5FD", stroke_width=1.8, arc_size=8)
    probes = [
        ("p1", "<b>Compilers &amp; Flags</b><br><span style='font-size:9px;color:#475569;'>GCC · Clang · icx · nvc</span>"),
        ("p2", "<b>Machine Probes</b><br><span style='font-size:9px;color:#475569;'>ISA · BW · 470 ns OMP</span>"),
        ("p3", "<b>ISA Validation</b><br><span style='font-size:9px;color:#475569;'>Execute vs. scalar ref</span>"),
        ("p4", "<b>Math Ladder Index</b><br><span style='font-size:9px;color:#475569;'>180 Remez rungs (f32/64)</span>"),
    ]
    for i, (pid, ptxt) in enumerate(probes):
        add_box(root, pid, ptxt, 104, card_y + 12 + i * 49, 154, 41, fill="#FFFFFF", stroke="#A78BFA", stroke_width=1.4, font_size=10, arc_size=14)
    add_pill(root, "pill-1", "Run Once Per Host", 94, 366, 174, 26, gear_svg, stroke="#7C3AED", font_size=9.5)

    # ------------------------------------------------------------------
    # Card 2: Agent Schedule + CPF/DaCe (x=280, w=186, y=138..354)
    # ------------------------------------------------------------------
    add_box(root, "c2", "", 280, card_y, 186, card_h, fill="#EFF6FF", stroke="#93C5FD", stroke_width=1.8, arc_size=8)
    add_box(
        root, "c2-sched",
        "<b style='color:#1E3A8A;'>Portable Schedule</b><br>"
        "<span style='font-size:9.5px;color:#334155;'>Tile · Fuse · Double-Buffer</span>",
        291, card_y + 14, 164, 48, fill="#FFFFFF", stroke="#3B82F6", stroke_width=1.6, dashed=True, font_size=10.5, arc_size=10
    )
    add_edge(root, "e-c2-down", "c2-sched", "c2-cpf", color="#1D4ED8", stroke_width=1.8, exit_x=0.5, exit_y=1.0, entry_x=0.5, entry_y=0.0)
    add_box(
        root, "c2-cpf",
        "", 291, card_y + 84, 164, 118, fill="#FFFFFF", stroke="#60A5FA", stroke_width=1.5, arc_size=10
    )
    add_text(root, "c2-cpf-t", "<b style='color:#1E40AF;'>Canonical Parallel Form</b>", 293, card_y + 88, 160, 18, font_size=9.8)
    if "dace" in icons:
        add_image(root, "c2-dace", "png", icons["dace"], 302, card_y + 116, 44, 46)
    add_image(root, "c2-sdfg", "svg+xml", sdfg_svg, 354, card_y + 109, 92, 62)
    add_text(root, "c2-cpf-b", "<span style='font-size:9px;color:#475569;'>Explicit maps · non-aliasing</span>", 293, card_y + 178, 160, 18, font_size=9)
    # Green Coding Agent robot badge overlapping top-right corner (signature NestForge cue!)
    add_image(root, "bot-sched", "svg+xml", robot_green, 434, 118, 42, 42)
    add_pill(root, "pill-2", "Portable Algorithm", 280, 366, 186, 26, robot_green, stroke="#15803D", font_size=9.5)

    # ------------------------------------------------------------------
    # Card 3: Tool 1 alloy_isa (x=478, w=228, y=138..354)
    # ------------------------------------------------------------------
    add_box(root, "c3", "", 478, card_y, 228, card_h, fill="#F0F9FF", stroke="#7DD3FC", stroke_width=1.8, arc_size=8)
    add_box(
        root, "c3-ask",
        "<font face='Courier New' style='font-size:9.8px;color:#0C4A6E;'><b>ask</b> &lt;target&gt; &lt;op&gt; &lt;operands&gt;</font>",
        488, card_y + 10, 208, 26, fill="#FFFFFF", stroke="#0284C7", stroke_width=1.5, arc_size=14, font_size=10
    )
    chips = [
        ("ch-cpu",  "<b>CPU SIMD</b><br><span style='font-size:8.5px;'>AVX · NEON · SVE</span>",   "#DBEAFE", "#2563EB"),
        ("ch-sme",  "<b>Arm SME</b><br><span style='font-size:8.5px;'>2D ZA · A<sup>T</sup></span>", "#DBEAFE", "#2563EB"),
        ("ch-sm90", "<b>Hopper</b><br><span style='font-size:8.5px;'>TMA · wgmma</span>",         "#D1FAE5", "#059669"),
        ("ch-cdna", "<b>CDNA2/3</b><br><span style='font-size:8.5px;'>XOR LDS · MFMA</span>",     "#D1FAE5", "#059669"),
        ("ch-tt",   "<b>Tensix</b><br><span style='font-size:8.5px;'>CB · FPU/SFPI</span>",       "#FFEDD5", "#EA580C"),
        ("ch-sh",   "<b>SoftHier</b><br><span style='font-size:8.5px;'>iDMA · RedMulE</span>",    "#F3E8FF", "#7C3AED"),
    ]
    for idx, (cid, lbl, bg, bd) in enumerate(chips):
        col, row = idx % 2, idx // 2
        add_box(root, cid, lbl, 488 + col * 106, card_y + 44 + row * 40, 102, 34, fill=bg, stroke=bd, stroke_width=1.4, font_size=9.5, arc_size=10)

    # 3 outcome micro-badges at bottom of Card 3
    add_box(root, "c3-o1", "<b style='color:#047857;'>&#10003; Checked</b><br><span style='font-size:8px;'>code + wait</span>", 488, card_y + 170, 66, 34, fill="#ECFDF5", stroke="#10B981", stroke_width=1.4, font_size=8.8, arc_size=10)
    add_box(root, "c3-o2", "<b style='color:#B91C1C;'>&#10007; Refusal</b><br><span style='font-size:8px;'>nearest fix</span>", 559, card_y + 170, 66, 34, fill="#FEF2F2", stroke="#EF4444", stroke_width=1.4, font_size=8.8, arc_size=10)
    add_box(root, "c3-o3", "<b style='color:#1D4ED8;'>&approx; Math</b><br><span style='font-size:8px;'>ulp rung</span>", 630, card_y + 170, 66, 34, fill="#EFF6FF", stroke="#3B82F6", stroke_width=1.4, font_size=8.8, arc_size=10)
    add_pill(root, "pill-3", "6 Checked Target Families", 478, 366, 228, 26, gear_svg, stroke="#0369A1", font_size=9.5)

    # ------------------------------------------------------------------
    # Card 4: Tool 2 alloy_sweep with Compiler x FP Heatmap Matrix! (x=718, w=250, y=138..354)
    # ------------------------------------------------------------------
    add_box(root, "c4", "", 718, card_y, 250, card_h, fill="#F0FDFA", stroke="#5EEAD4", stroke_width=1.8, arc_size=8)
    # Outlined scope pills at top
    add_box(root, "c4-s1", "<font face='Courier New' style='font-size:9px;color:#FFFFFF;'><b>scope_1.a</b></font>", 730, card_y + 10, 72, 24, fill="#0F766E", stroke="#0F766E", stroke_width=1, arc_size=10)
    add_box(root, "c4-s2", "<font face='Courier New' style='font-size:9px;color:#FFFFFF;'><b>scope_2.a</b></font>", 808, card_y + 10, 72, 24, fill="#0D9488", stroke="#0D9488", stroke_width=1, arc_size=10)
    add_box(root, "c4-s3", "<font face='Courier New' style='font-size:9px;color:#0F766E;'><b>... .a</b></font>", 886, card_y + 10, 70, 24, fill="#CCFBF1", stroke="#0F766E", stroke_width=1.2, dashed=True, arc_size=10)

    # Heatmap column headers (Strict, Contract, Remez, Fast)
    hm_x0 = 788
    hm_y0 = card_y + 62
    tile_w, tile_h, gap = 39, 29, 4
    col_hdrs = ["Strict", "Contr.", "Remez", "Fast"]
    for c_idx, ch in enumerate(col_hdrs):
        add_text(root, f"hm-ch-{c_idx}", f"<b>{ch}</b>", hm_x0 + c_idx * (tile_w + gap), hm_y0 - 20, tile_w, 18, font_size=8.8, color="#334155")

    # Compiler row badges (GCC wildebeest, LLVM dragon, icx, nvc)
    if "gcc" in icons:
        add_image(root, "hm-gcc", "png", icons["gcc"], 726, hm_y0 + 2, 23, 23)
        add_text(root, "hm-gcc-t", "<b>GCC</b>", 752, hm_y0 + 5, 32, 18, font_size=8.5, color="#334155", align="left")
    if "llvm" in icons:
        add_image(root, "hm-llvm", "png", icons["llvm"], 725, hm_y0 + (tile_h + gap) + 2, 24, 24)
        add_text(root, "hm-llvm-t", "<b>LLVM</b>", 752, hm_y0 + (tile_h + gap) + 5, 34, 18, font_size=8.5, color="#334155", align="left")
    add_box(root, "hm-icx", "<b style='color:#1D4ED8;'>icx</b>", 728, hm_y0 + 2 * (tile_h + gap) + 3, 50, 22, fill="#DBEAFE", stroke="#3B82F6", stroke_width=1.2, font_size=9, arc_size=12)
    add_box(root, "hm-nvc", "<b style='color:#15803D;'>nvc</b>", 728, hm_y0 + 3 * (tile_h + gap) + 3, 50, 22, fill="#DCFCE7", stroke="#22C55E", stroke_width=1.2, font_size=9, arc_size=12)

    # 4 x 4 Heatmap tiles (with pruned grey cells + crimson winning star cell!)
    hm_colors = [
        ["#FECACA", "#FCA5A5", "#99F6E4", "#E2E8F0"],
        ["#FED7AA", "#FDE68A", "#B91C1C", "#A7F3D0"],  # (row=1, col=2) = WINNER STAR!
        ["#E2E8F0", "#FCA5A5", "#6EE7B7", "#FDE68A"],
        ["#FECACA", "#E2E8F0", "#E2E8F0", "#99F6E4"],
    ]
    for r_idx in range(4):
        for c_idx in range(4):
            tx = hm_x0 + c_idx * (tile_w + gap)
            ty = hm_y0 + r_idx * (tile_h + gap)
            col = hm_colors[r_idx][c_idx]
            is_win = (r_idx == 1 and c_idx == 2)
            is_pruned = (col == "#E2E8F0")
            bd = "#7F1D1D" if is_win else ("#CBD5E1" if is_pruned else "#FFFFFF")
            lbl = "<span style='font-size:8px;color:#94A3B8;'>prune</span>" if is_pruned else ""
            add_box(root, f"hm-{r_idx}-{c_idx}", lbl, tx, ty, tile_w, tile_h, fill=col, stroke=bd, stroke_width=1.8 if is_win else 1.0, arc_size=12)
            if is_win:
                add_image(root, "hm-star", "svg+xml", star_white, tx + 10, ty + 4.5, 20, 20)

    add_text(root, "c4-foot", "<span style='font-size:8.8px;color:#0F766E;'><b>+ Neutral C/C++ · Intrinsics · Tails · Fission</b></span>", 724, card_y + 194, 238, 18, font_size=8.8)
    add_pill(root, "pill-4", "Pruned Multi-Axis Matrix", 718, 366, 250, 26, gear_svg, stroke="#0F766E", font_size=9.5)

    # ------------------------------------------------------------------
    # Card 5: Verify & Select (x=980, w=194, y=138..354)
    # ------------------------------------------------------------------
    add_box(root, "c5", "", 980, card_y, 194, card_h, fill="#FEF2F2", stroke="#FCA5A5", stroke_width=1.8, arc_size=8)
    add_box(
        root, "c5-ver",
        "<b style='color:#991B1B;'>Fuzzed Verify</b><br>"
        "<span style='font-size:8.8px;color:#7F1D1D;'>Bit-exact / Eq. (1) band<br>16&times; reduction race check</span>",
        990, card_y + 12, 174, 58, fill="#FFFFFF", stroke="#DC2626", stroke_width=1.6, font_size=9.8, arc_size=10,
        align="left", spacing_left=36
    )
    add_image(root, "c5-shd", "svg+xml", shield_red, 995, card_y + 26, 28, 28)

    add_box(
        root, "c5-prof",
        "<b style='color:#047857;'>Profiled Selection</b><br>"
        "<span style='font-size:8.8px;color:#065F46;'>-Wl,--wrap · shared buf<br>95% median CI win</span>",
        990, card_y + 84, 174, 54, fill="#ECFDF5", stroke="#059669", stroke_width=1.5, font_size=9.8, arc_size=10
    )
    add_box(
        root, "c5-spec",
        "<b style='color:#92400E;'>Speculative (Untimed)</b><br>"
        "<span style='font-size:8.8px;color:#78350F;'>llvm-mca + BW roofline<br>Margin <i>m</i> = 0.05 (Eq. 2)</span>",
        990, card_y + 150, 174, 54, fill="#FFFBEB", stroke="#D97706", stroke_width=1.5, font_size=9.8, arc_size=10
    )
    add_pill(root, "pill-5", "Keep Fastest Verified", 980, 366, 194, 26, gear_svg, stroke="#B91C1C", font_size=9.5)

    # ------------------------------------------------------------------
    # Right Output Column: Linked lib.so + Editable best/ Workspace
    # ------------------------------------------------------------------
    add_edge(root, "e-out-lib", None, None, color="#0F172A", stroke_width=2.2, src_pt=(1176, 198), dst_pt=(1204, 198), orthogonal=False)
    add_image(root, "out-lib", "svg+xml", lib_svg, 1208, 152, 58, 70, label="<b>Mixed Lib</b><br>(libomp)", font_size=9.5, font_color="#0F172A")

    add_edge(root, "e-out-ws", None, None, color="#4F46E5", stroke_width=2.0, dashed=True, src_pt=(1176, 294), dst_pt=(1204, 294), orthogonal=False)
    add_image(root, "out-ws", "svg+xml", folder_svg, 1208, 266, 58, 52, label="<b>best/</b><br>Make+Hints", font_size=9.5, font_color="#4F46E5")

    # ------------------------------------------------------------------
    # Bottom Legend Strip (y=406..438)
    # ------------------------------------------------------------------
    leg_y = 408
    add_image(root, "lg-1-ic", "svg+xml", gear_svg, 210, leg_y, 22, 22)
    add_text(root, "lg-1-t", "<b>Deterministic Host-Checked Tool</b>", 236, leg_y, 210, 22, font_size=10, align="left")

    add_image(root, "lg-2-ic", "svg+xml", robot_green, 458, leg_y - 2, 26, 26)
    add_text(root, "lg-2-t", "<b>Coding Agent (Schedule &amp; Edits)</b>", 488, leg_y, 210, 22, font_size=10, align="left")

    add_image(root, "lg-3-ic", "svg+xml", robot_purple, 706, leg_y - 2, 26, 26)
    add_text(root, "lg-3-t", "<b>Feedback &amp; Remarks Loop</b>", 736, leg_y, 175, 22, font_size=10, align="left")

    add_box(root, "lg-4-sq", "", 920, leg_y + 1, 20, 20, fill="#B91C1C", stroke="#7F1D1D", stroke_width=1.4, arc_size=18)
    add_image(root, "lg-4-ic", "svg+xml", star_white, 923, leg_y + 4, 14, 14)
    add_text(root, "lg-4-t", "<b>Verified Per-Scope Winner</b>", 946, leg_y, 175, 22, font_size=10, align="left")

    out_path = OUT_DIR / "alloy_overview_pipeline.drawio"
    ET.indent(mxfile)
    ET.ElementTree(mxfile).write(out_path, encoding="utf-8", xml_declaration=True)
    return out_path


# =============================================================================
# FIGURE 2 (UPGRADED): Tool 2 (alloy_sweep) Visual Per-Scope Sweep & Selection
# =============================================================================
def build_per_scope_sweep_v2(icons: dict[str, str]) -> Path:
    mxfile, root = new_diagram("alloy_per_scope_sweep", 1240, 428)

    robot_purple = make_robot_svg("#7E22CE", "#F3E8FF")
    shield_red = make_shield_svg("#DC2626", "#FEE2E2")
    star_white = make_star_svg("#FFFFFF")
    sdfg_svg = make_sdfg_mini_svg()
    ci_svg = make_ci_svg()
    roof_svg = make_roofline_svg()

    # 4 Column Panels (y=8..338, height=330)
    add_box(root, "p-in",  "<b>1. Entry &amp; Scope Outlining</b>", 10, 8, 240, 330, fill="#F8FAFC", stroke="#94A3B8", stroke_width=1.4, dashed=True, valign="top", font_size=11.5, spacing_top=7)
    add_box(root, "p-mat", "<b>2. Staged Pruning &amp; 6-Axis Matrix</b>", 272, 8, 356, 330, fill="#F8FAFC", stroke="#94A3B8", stroke_width=1.4, dashed=True, valign="top", font_size=11.5, spacing_top=7)
    add_box(root, "p-ver", "<b>3. Whole-Program Verify &amp; Select</b>", 650, 8, 314, 330, fill="#F8FAFC", stroke="#94A3B8", stroke_width=1.4, dashed=True, valign="top", font_size=11.5, spacing_top=7)
    add_box(root, "p-out", "<b>4. Linked Binary &amp; Workspace</b>", 986, 8, 244, 330, fill="#F8FAFC", stroke="#94A3B8", stroke_width=1.4, dashed=True, valign="top", font_size=11.5, spacing_top=7)

    # --- Panel 1: Entry & Outlining ---
    add_box(root, "in-np-box", "", 22, 42, 102, 72, fill="#EFF6FF", stroke="#2563EB", stroke_width=1.6, arc_size=10)
    if "numpy" in icons:
        add_image(root, "in-np-ic", "png", icons["numpy"], 40, 48, 66, 30)
    add_text(root, "in-np-t", "<b>NumPy / CPF</b><br><span style='font-size:8.5px;color:#475569;'>Explicit maps</span>", 24, 80, 98, 30, font_size=9.5)

    add_box(root, "in-c-box", "", 134, 42, 104, 72, fill="#EFF6FF", stroke="#2563EB", stroke_width=1.6, arc_size=10)
    if "cpp" in icons:
        add_image(root, "in-c-ic", "png", icons["cpp"], 172, 47, 28, 31)
    add_text(root, "in-c-t", "<b>Plain C</b><br><span style='font-size:8.5px;color:#475569;'>cnumpy (0 mis-lifts)</span>", 136, 80, 100, 30, font_size=9.5)

    add_box(root, "in-sdfg", "", 22, 134, 216, 104, fill="#FFFFFF", stroke="#3B6E9C", stroke_width=1.8, arc_size=10)
    add_text(root, "in-sdfg-t", "<b style='color:#1E40AF;'>DaCe SDFG Outlining</b>", 26, 138, 208, 18, font_size=10)
    if "dace" in icons:
        add_image(root, "in-dace-ic", "png", icons["dace"], 42, 166, 46, 48)
    add_image(root, "in-sdfg-ic", "svg+xml", sdfg_svg, 110, 158, 108, 72)

    add_box(root, "in-sc1", "<font face='Courier New' style='font-size:9.5px;color:#FFFFFF;'><b>scope_1.a</b></font>", 22, 260, 102, 34, fill="#0F766E", stroke="#0F766E", stroke_width=1.4, arc_size=12)
    add_box(root, "in-sc2", "<font face='Courier New' style='font-size:9.5px;color:#FFFFFF;'><b>scope_2.a</b></font>", 136, 260, 102, 34, fill="#0D9488", stroke="#0D9488", stroke_width=1.4, arc_size=12)
    add_text(root, "in-sc-note", "<span style='font-size:9px;color:#475569;'>1 TU / top-level nest behind <font face='Courier New'>extern \"C\"</font></span>", 18, 302, 224, 24, font_size=9)

    add_edge(root, "e1a", "in-np-box", "in-sdfg", color="#2563EB", stroke_width=1.6, exit_x=0.5, exit_y=1.0, entry_x=0.25, entry_y=0.0)
    add_edge(root, "e1b", "in-c-box",  "in-sdfg", color="#2563EB", stroke_width=1.6, exit_x=0.5, exit_y=1.0, entry_x=0.75, entry_y=0.0)
    add_edge(root, "e1c", "in-sdfg", "in-sc1", color="#0F766E", stroke_width=1.6, exit_x=0.3, exit_y=1.0, entry_x=0.5, entry_y=0.0)
    add_edge(root, "e1d", "in-sdfg", "in-sc2", color="#0F766E", stroke_width=1.6, exit_x=0.7, exit_y=1.0, entry_x=0.5, entry_y=0.0)

    # --- Panel 2: 3-Stage Pruning Funnel + Compiler x Axis Heatmap ---
    # Top pruning bar (3 stages + dedup)
    add_box(root, "st-1", "<b>Stage 1</b><br><span style='font-size:8.5px;'>Defaults</span>", 284, 42, 74, 42, fill="#EFF6FF", stroke="#2563EB", stroke_width=1.4, font_size=9.5, arc_size=10)
    add_box(root, "st-2", "<b>Stage 2</b><br><span style='font-size:8.5px;'>Non-vec axes</span>", 372, 42, 82, 42, fill="#F0FDFA", stroke="#0F766E", stroke_width=1.4, font_size=9.5, arc_size=10)
    add_box(root, "st-3", "<b>Stage 3</b><br><span style='font-size:8.5px;'>ISA &amp; tails*</span>", 468, 42, 74, 42, fill="#FFF7ED", stroke="#EA580C", stroke_width=1.4, font_size=9.5, arc_size=10)
    add_box(root, "st-d", "<b>.o Hash</b><br><span style='font-size:8.5px;'>Dedup</span>", 554, 42, 62, 42, fill="#F1F5F9", stroke="#475569", stroke_width=1.4, font_size=9.5, arc_size=10)
    add_edge(root, "es12", "st-1", "st-2", color="#475569", stroke_width=1.4, exit_x=1.0, exit_y=0.5, entry_x=0.0, entry_y=0.5, orthogonal=False)
    add_edge(root, "es23", "st-2", "st-3", color="#475569", stroke_width=1.4, exit_x=1.0, exit_y=0.5, entry_x=0.0, entry_y=0.5, orthogonal=False)
    add_edge(root, "es3d", "st-3", "st-d", color="#475569", stroke_width=1.4, exit_x=1.0, exit_y=0.5, entry_x=0.0, entry_y=0.5, orthogonal=False)
    add_text(root, "st-note", "<span style='font-size:8.5px;color:#64748B;'>*Stage 3 skipped if S1–S2 stay scalar; tails dropped on exact multiples</span>", 282, 86, 336, 16, font_size=8.5)

    # Compiler x 5-Axis Matrix (y=124..284)
    mx0, my0 = 342, 130
    mw, mh, mg = 50, 32, 5
    ax_hdrs = ["Neutral<br>C / C++", "Tool 1<br>Tasklet", "ISA / Tail<br>Veclibs", "FP Level<br>+ Remez", "Serial /<br>Fission"]
    for j, htxt in enumerate(ax_hdrs):
        add_text(root, f"axh-{j}", f"<b>{htxt}</b>", mx0 + j * (mw + mg) - 2, my0 - 26, mw + 4, 24, font_size=8.3, color="#1E293B")

    # Left compiler logos/badges
    if "gcc" in icons:
        add_image(root, "m-gcc", "png", icons["gcc"], 281, my0 + 3, 24, 24)
        add_text(root, "m-gcc-t", "<b>GCC</b>", 308, my0 + 6, 32, 18, font_size=8.8, align="left")
    if "llvm" in icons:
        add_image(root, "m-llvm", "png", icons["llvm"], 280, my0 + (mh + mg) + 3, 25, 25)
        add_text(root, "m-llvm-t", "<b>Clang</b>", 308, my0 + (mh + mg) + 6, 34, 18, font_size=8.8, align="left")
    add_box(root, "m-icx", "<b style='color:#1D4ED8;'>icx</b>", 286, my0 + 2 * (mh + mg) + 4, 48, 24, fill="#DBEAFE", stroke="#3B82F6", stroke_width=1.2, font_size=9, arc_size=12)
    add_box(root, "m-nvc", "<b style='color:#15803D;'>nvc /<br>GPU</b>", 286, my0 + 3 * (mh + mg) + 1, 48, 30, fill="#DCFCE7", stroke="#22C55E", stroke_width=1.2, font_size=8.3, arc_size=12)

    grid = [
        ["#BBF7D0", "#C7D2FE", "#BFDBFE", "#FDE68A", "#DDD6FE"],  # GCC (col 2 = win scope 1)
        ["#A7F3D0", "#B91C1C", "#BFDBFE", "#FED7AA", "#E2E8F0"],  # Clang (col 1 = win scope 2)
        ["#E2E8F0", "#E2E8F0", "#93C5FD", "#FCA5A5", "#DDD6FE"],  # icx
        ["#BBF7D0", "#C7D2FE", "#E2E8F0", "#FDE68A", "#E9D5FF"],  # nvc/GPU
    ]
    for r in range(4):
        for c in range(5):
            tx = mx0 + c * (mw + mg)
            ty = my0 + r * (mh + mg)
            col = grid[r][c]
            is_win1 = (r == 0 and c == 2)
            is_win2 = (r == 1 and c == 1)
            is_pruned = (col == "#E2E8F0")
            if is_win1:
                col = "#0F766E"
            bd = "#064E3B" if is_win1 else ("#7F1D1D" if is_win2 else ("#CBD5E1" if is_pruned else "#FFFFFF"))
            lbl = "<span style='font-size:8px;color:#94A3B8;'>pruned</span>" if is_pruned else ""
            add_box(root, f"mg-{r}-{c}", lbl, tx, ty, mw, mh, fill=col, stroke=bd, stroke_width=1.8 if (is_win1 or is_win2) else 1.0, arc_size=10)
            if is_win1 or is_win2:
                add_image(root, f"mg-st-{r}-{c}", "svg+xml", star_white, tx + 15, ty + 6, 20, 20)

    add_box(
        root, "gpu-strip",
        "<b>GPU Device Sweep:</b> <span style='font-size:8.8px;'>CUDA/HIP compilers · atomics · 1D/2D block shapes (spills, occ., coord. descent)</span>",
        284, 288, 332, 38, fill="#FAF5FF", stroke="#8B5CF6", stroke_width=1.3, font_size=9.2, arc_size=10
    )

    # --- Panel 3: Verification & Dual Selection ---
    add_box(
        root, "v-gate",
        "<div style='padding-left:34px;' align='left'><b style='color:#991B1B;'>Whole-Program Fuzzed Verify</b><br>"
        "<span style='font-size:9px;color:#7F1D1D;'>• Link candidate w/ reference peers<br>"
        "• <font face='Courier New'>strict</font>: bit-exact · Relaxed: Eq. (1) <font face='Courier New'>u&radic;&#8467;&#8214;r&#8214;<sub>&infin;</sub></font><br>"
        "• Reductions: 16&times; repeats, 1–5 threads</span></div>",
        662, 42, 290, 86, fill="#FEF2F2", stroke="#DC2626", stroke_width=1.8, font_size=10, arc_size=10
    )
    add_image(root, "v-shd", "svg+xml", shield_red, 668, 66, 32, 32)

    # Profiled Selection card with CI whisker glyph
    add_box(root, "s-prof", "", 662, 148, 290, 82, fill="#ECFDF5", stroke="#059669", stroke_width=1.8, arc_size=10)
    add_text(
        root, "s-prof-t",
        "<b style='color:#047857;'>Profiled Selection</b><br>"
        "<span style='font-size:8.8px;color:#065F46;'><font face='Courier New'>-Wl,--wrap</font> · shared buffers<br>"
        "64B align · 11&rarr;31 rounds<br>95% median CI &lt; default</span>",
        670, 154, 182, 70, font_size=10, align="left"
    )
    add_image(root, "s-prof-ic", "svg+xml", ci_svg, 854, 166, 90, 48)

    # Speculative Selection card with Roofline glyph
    add_box(root, "s-spec", "", 662, 244, 290, 82, fill="#FFFBEB", stroke="#D97706", stroke_width=1.8, arc_size=10)
    add_text(
        root, "s-spec-t",
        "<b style='color:#92400E;'>Speculative (Untimed)</b><br>"
        "<span style='font-size:8.8px;color:#78350F;'><font face='Courier New'>llvm-mca</font> + BW roofline<br>"
        "Eq. (2) · margin <i>m</i> = 0.05<br>Bounded held-out regret</span>",
        670, 250, 182, 70, font_size=10, align="left"
    )
    add_image(root, "s-spec-ic", "svg+xml", roof_svg, 854, 262, 90, 48)

    add_edge(root, "ev-p", "v-gate", "s-prof", color="#059669", stroke_width=1.8, exit_x=0.5, exit_y=1.0, entry_x=0.5, entry_y=0.0)
    add_edge(root, "ev-s", "v-gate", "s-spec", color="#D97706", stroke_width=1.6, exit_x=0.08, exit_y=1.0, entry_x=0.0, entry_y=0.5, waypoints=[(685, 138), (654, 138), (654, 285)])

    # --- Panel 4: Mixed-Compiler Binary & Editable Workspace ---
    add_box(root, "o-lib", "", 998, 42, 220, 132, fill="#ECFDF5", stroke="#059669", stroke_width=1.8, arc_size=10)
    add_text(root, "o-lib-t", "<b style='color:#047857;'>Mixed-Compiler Library</b><br><span style='font-size:8.8px;color:#065F46;'>Unified LLVM <font face='Courier New'>libomp</font> pool</span>", 1004, 48, 208, 30, font_size=10.5)
    add_box(root, "o-sc1", "<div style='padding-left:20px;' align='left'><b>Scope 1:</b> GCC AVX-512 &#9733;</div>", 1010, 86, 196, 30, fill="#FFFFFF", stroke="#0F766E", stroke_width=1.4, font_size=9.5, arc_size=10)
    if "gcc" in icons:
        add_image(root, "o-gcc-ic", "png", icons["gcc"], 1014, 90, 22, 22)
    add_box(root, "o-sc2", "<div style='padding-left:20px;' align='left'><b>Scope 2:</b> Clang Tasklet &#9733;</div>", 1010, 124, 196, 30, fill="#FFFFFF", stroke="#B91C1C", stroke_width=1.4, font_size=9.5, arc_size=10)
    if "llvm" in icons:
        add_image(root, "o-llvm-ic", "png", icons["llvm"], 1014, 128, 22, 22)
    add_text(root, "o-lib-f", "<span style='font-size:8.5px;color:#047857;'>Zero-token DaCe backend floor</span>", 1004, 155, 208, 16, font_size=8.5)

    add_box(
        root, "o-ws",
        "<b style='color:#3730A3;'>Editable Agent Workspace (<font face='Courier New'>best/</font>)</b><br>"
        "<div align='left' style='font-size:9.2px;margin-top:4px;color:#312E81;'>"
        "• <font face='Courier New'>scopes/*.{c,cpp}</font> + entry wrapper<br>"
        "• Per-scope <font face='Courier New'>Makefile</font> (compilers/flags)<br>"
        "• Ranked <font face='Courier New'>report.md</font> + missed-vec remarks<br>"
        "• Actionable Tool 1 (<font face='Courier New'>alloy_isa</font>) hints"
        "</div>",
        998, 194, 220, 132, fill="#EEF2FF", stroke="#4F46E5", stroke_width=1.8, font_size=10, arc_size=10
    )

    # Inter-panel flow arrows
    add_edge(root, "e12", "p-in",  "p-mat", color="#3B6E9C", stroke_width=2.0, exit_x=1.0, exit_y=0.5, entry_x=0.0, entry_y=0.5, orthogonal=False)
    add_edge(root, "e23", "p-mat", "v-gate", color="#475569", stroke_width=2.0, exit_x=1.0, exit_y=0.23, entry_x=0.0, entry_y=0.5, orthogonal=False)
    add_edge(root, "e34a", "s-prof", "o-lib", color="#059669", stroke_width=1.8, exit_x=1.0, exit_y=0.32, entry_x=0.0, entry_y=0.68)
    add_edge(root, "e34b", "s-prof", "o-ws",  color="#059669", stroke_width=1.6, exit_x=1.0, exit_y=0.72, entry_x=0.0, entry_y=0.28)
    add_edge(root, "e34c", "s-spec", "o-ws",  color="#D97706", stroke_width=1.6, exit_x=1.0, exit_y=0.5,  entry_x=0.0, entry_y=0.72)

    # Bottom Agent Transfer-Tuning Loop bar
    add_box(
        root, "ag-loop",
        "<div style='padding-left:34px;'><b>Coding Agent Transfer-Tuning Loop:</b> Inspects remarks &amp; queries Tool 1 (<font face='Courier New'>alloy_isa</font>) &rarr; edits scope C/C++/HIP &rarr; resubmits folder to <font face='Courier New'>alloy_sweep</font></div>",
        272, 372, 958, 44, fill="#F3E8FF", stroke="#7E22CE", stroke_width=1.8, dashed=True, font_size=10.5, arc_size=14
    )
    add_image(root, "ag-bot", "svg+xml", robot_purple, 282, 376, 36, 36)
    add_edge(root, "e-ag-in",  "o-ws",    "ag-loop", label="inspect &amp; edit", color="#7E22CE", stroke_width=1.8, dashed=True, exit_x=0.5, exit_y=1.0, entry_x=0.88, entry_y=0.0)
    add_edge(root, "e-ag-out", "ag-loop", "p-mat",   label="re-sweep edited scopes", color="#7E22CE", stroke_width=1.8, dashed=True, exit_x=0.18, exit_y=0.0, entry_x=0.5, entry_y=1.0)

    out_path = OUT_DIR / "alloy_per_scope_sweep.drawio"
    ET.indent(mxfile)
    ET.ElementTree(mxfile).write(out_path, encoding="utf-8", xml_declaration=True)
    return out_path


# =============================================================================
# FIGURE 3 (UPGRADED): Tool 1 (alloy_isa) Visual Cross-ISA Lookup
# =============================================================================
def build_cross_isa_lookup_v2() -> Path:
    mxfile, root = new_diagram("alloy_cross_isa_lookup", 1200, 412)

    robot_green = make_robot_svg("#15803D", "#DCFCE7")
    shield_red = make_shield_svg("#DC2626", "#FEE2E2")
    gear_svg = make_gear_svg("#0369A1")

    add_box(root, "g1", "<b>1. Target-Agnostic Semantic Query</b>", 10, 8, 280, 394, fill="#F8FAFC", stroke="#94A3B8", stroke_width=1.4, dashed=True, valign="top", font_size=11.5, spacing_top=7)
    add_box(root, "g2", "<b>2. Host-Checked Cross-ISA Store (6 Target Families)</b>", 314, 8, 520, 394, fill="#F8FAFC", stroke="#94A3B8", stroke_width=1.4, dashed=True, valign="top", font_size=11.5, spacing_top=7)
    add_box(root, "g3", "<b>3. Structured Ground-Truth Responses</b>", 858, 8, 332, 394, fill="#F8FAFC", stroke="#94A3B8", stroke_width=1.4, dashed=True, valign="top", font_size=11.5, spacing_top=7)

    # Left: Agent + visual token ribbon + ask_all
    add_box(
        root, "q-caller",
        "<div style='padding-left:34px;' align='left'><b style='color:#15803D;'>Coding Agent / Compiler</b><br>"
        "<span style='font-size:9.2px;color:#334155;'>Keeps portable tiling &amp; fusion;<br>delegates ISA spellings &amp; waits</span></div>",
        24, 44, 252, 62, fill="#F0FDF4", stroke="#16A34A", stroke_width=1.8, font_size=10.5, arc_size=12
    )
    add_image(root, "q-bot", "svg+xml", robot_green, 32, 57, 36, 36)

    add_box(root, "q-ask", "", 24, 126, 252, 162, fill="#FFFFFF", stroke="#0284C7", stroke_width=1.8, arc_size=10)
    add_text(root, "q-ask-t", "<b style='color:#0369A1;'>Uniform Request (<font face='Courier New'>ask</font>)</b>", 30, 132, 240, 20, font_size=10.5)
    # 3 Color-coded syntax pills
    add_box(root, "tok-1", "<font face='Courier New' style='font-size:9.2px;'><b>&lt;target&gt;</b></font>", 34, 156, 72, 24, fill="#DBEAFE", stroke="#2563EB", stroke_width=1.2, arc_size=20)
    add_box(root, "tok-2", "<font face='Courier New' style='font-size:9.2px;'><b>&lt;op&gt;</b></font>", 112, 156, 56, 24, fill="#FEF3C7", stroke="#D97706", stroke_width=1.2, arc_size=20)
    add_box(root, "tok-3", "<font face='Courier New' style='font-size:9.2px;'><b>&lt;operands&gt;</b></font>", 174, 156, 92, 24, fill="#DCFCE7", stroke="#16A34A", stroke_width=1.2, arc_size=20)
    add_text(
        root, "q-ask-b",
        "<div align='left' style='font-size:9.2px;color:#334155;line-height:1.35;'>"
        "<b>6 Ops:</b> load/store, copy, elem/math,<br>reduce_{add,min,max}, scan_add, mma<br>"
        "<b>Desc:</b> <font face='Courier New'>space:dtype:shape[:layout]</font><br>"
        "<b>Math:</b> <font face='Courier New'>--max-ulp / --max-abs</font></div>",
        34, 188, 232, 92, font_size=9.2, align="left"
    )

    add_box(
        root, "q-all",
        "<b style='color:#A16207;'>Coupled Sequence (<font face='Courier New'>ask_all</font>)</b><br>"
        "<span style='font-size:9.2px;color:#713F12;'>Validates producer copy + consumer<br>mma/compute + wait order together</span>",
        24, 308, 252, 78, fill="#FEFCE8", stroke="#CA8A04", stroke_width=1.8, font_size=10, arc_size=10
    )

    # Center: 2x3 sleek target cards + bottom variant-tagged verdict bar
    tcards = [
        ("tc-1", "CPU SIMD",       "414 rows + 22 assists", "AVX2 · AVX-512 · NEON · SVE", "390 llvm-mca · Native / QEMU", "#EFF6FF", "#2563EB"),
        ("tc-2", "Arm SME",        "2D ZA outer-product",   "Streaming SVE · A<sup>T</sup> layout", "QEMU (sme=on)", "#EFF6FF", "#2563EB"),
        ("tc-3", "NVIDIA Hopper",  "sm_90a · 26 CUDA rows", "128B TMA · wgmma · mbarrier", "GH200 silicon (OCP FP8)", "#ECFDF5", "#059669"),
        ("tc-4", "AMD CDNA2/3",    "gfx90a/942 · 26 HIP",   "XOR LDS · MFMA · s_waitcnt", "MI250X &amp; MI300A (FNUZ FP8)", "#ECFDF5", "#059669"),
        ("tc-5", "Tenstorrent",    "Blackhole · 23+2 rows", "CB · FPU (TF32) · SFPI math", "46/46 ttsim · 30/34 card-0.63", "#FFF7ED", "#EA580C"),
        ("tc-6", "SoftHier NPU",   "14 rows · 19 programs", "Spatz RVV · iDMA · RedMulE", "19/19 GVSoC · 8/8 mutants", "#FAF5FF", "#7C3AED"),
    ]
    for i, (cid, name, cnt, mech, ver, bg, bd) in enumerate(tcards):
        col, row = i % 2, i // 2
        x, y = 328 + col * 248, 44 + row * 94
        add_box(
            root, cid,
            f"<b style='color:{bd};font-size:11px;'>{name}</b> <span style='font-size:9px;color:#475569;'>({cnt})</span><br>"
            f"<span style='font-size:9.5px;color:#0F172A;'><b>{mech}</b></span><br>"
            f"<span style='font-size:8.8px;color:#475569;'><i>{ver}</i></span>",
            x, y, 238, 82, fill=bg, stroke=bd, stroke_width=1.8, font_size=10, arc_size=10
        )

    add_box(
        root, "tc-verdict",
        "<div style='padding-left:28px;' align='left'><b>Variant-Tagged Execution Verdicts:</b> "
        "<span style='background:#DCFCE7;padding:1px 4px;border-radius:3px;'><font face='Courier New' style='font-size:9px;'>run(hw)</font></span> · "
        "<span style='background:#DBEAFE;padding:1px 4px;border-radius:3px;'><font face='Courier New' style='font-size:9px;'>run(sim)</font></span> · "
        "<span style='background:#FEF3C7;padding:1px 4px;border-radius:3px;'><font face='Courier New' style='font-size:9px;'>compiled</font></span> · "
        "<span style='background:#FEE2E2;padding:1px 4px;border-radius:3px;'><font face='Courier New' style='font-size:9px;'>unverified</font></span><br>"
        "<span style='font-size:8.8px;color:#475569;'>Exposes silent SDK regressions (e.g., tt-metal 0.63 <font face='Courier New'>log_tile</font> err 0.0165 vs. 0.8x sim)</span></div>",
        328, 330, 486, 56, fill="#FFFFFF", stroke="#0369A1", stroke_width=1.6, font_size=9.5, arc_size=10
    )
    add_image(root, "tc-gear", "svg+xml", gear_svg, 334, 344, 26, 26)

    # Right: 3 Structured Response Cards
    add_box(
        root, "r-ok",
        "<b style='color:#047857;'>&#10003; Feasible + Async Wait</b><br>"
        "<div align='left' style='font-size:9.2px;color:#065F46;margin-top:3px;'>"
        "• Checked C/CUDA/HIP/tile code + headers<br>"
        "• Variant verdict, measured error &amp; <font face='Courier New'>llvm-mca</font><br>"
        "• Completion token, wait call &amp; fence order</div>",
        874, 44, 300, 102, fill="#ECFDF5", stroke="#059669", stroke_width=1.8, font_size=10.5, arc_size=10
    )
    add_box(
        root, "r-no",
        "<b style='color:#B91C1C;'>&#10007; Infeasible (No Silent Guess)</b><br>"
        "<span style='font-size:9.2px;color:#7F1D1D;'>• Exact blocking constraint &amp; block size<br>"
        "• Nearest legal shapes &amp; repair recipe<br>"
        "  (mask tail, transpose <i>A<sup>T</sup></i>, negate-max)</span>",
        874, 162, 300, 106, fill="#FEF2F2", stroke="#DC2626", stroke_width=1.8, font_size=10.5, arc_size=10,
        align="left", spacing_left=40
    )
    add_image(root, "r-shd", "svg+xml", shield_red, 882, 200, 28, 28)

    add_box(
        root, "r-math",
        "<b style='color:#1D4ED8;'>&approx; Precision-Bounded Math Rung</b><br>"
        "<div align='left' style='font-size:9.2px;color:#1E3A8A;margin-top:3px;'>"
        "• 180 Remez minimax rungs (19 functions)<br>"
        "• Exhaustive f32 ulp bounds + contracts<br>"
        "• Powers CPU SIMD &amp; Blackhole SFPI (10<sup>4</sup>–10<sup>5</sup>&times; fix)</div>",
        874, 284, 300, 102, fill="#EFF6FF", stroke="#2563EB", stroke_width=1.8, font_size=10.5, arc_size=10
    )

    add_edge(root, "ek1", "q-caller", "q-ask", color="#16A34A", stroke_width=1.8, exit_x=0.5, exit_y=1.0, entry_x=0.5, entry_y=0.0)
    add_edge(root, "ek2", "q-ask", "q-all", color="#CA8A04", stroke_width=1.6, dashed=True, exit_x=0.5, exit_y=1.0, entry_x=0.5, entry_y=0.0)
    add_edge(root, "ek3", "q-ask", "g2", color="#0284C7", stroke_width=2.0, exit_x=1.0, exit_y=0.5, entry_x=0.0, entry_y=0.5, orthogonal=False)
    add_edge(root, "ek4", "q-all", "g2", color="#CA8A04", stroke_width=1.8, exit_x=1.0, exit_y=0.5, entry_x=0.0, entry_y=0.86, orthogonal=False)
    add_edge(root, "ek5", "g2", "r-ok", color="#059669", stroke_width=1.8, exit_x=1.0, exit_y=0.22, entry_x=0.0, entry_y=0.5, orthogonal=False)
    add_edge(root, "ek6", "g2", "r-no", color="#DC2626", stroke_width=1.8, exit_x=1.0, exit_y=0.52, entry_x=0.0, entry_y=0.5, orthogonal=False)
    add_edge(root, "ek7", "g2", "r-math", color="#2563EB", stroke_width=1.8, exit_x=1.0, exit_y=0.83, entry_x=0.0, entry_y=0.5, orthogonal=False)

    out_path = OUT_DIR / "alloy_cross_isa_lookup.drawio"
    ET.indent(mxfile)
    ET.ElementTree(mxfile).write(out_path, encoding="utf-8", xml_declaration=True)
    return out_path


if __name__ == "__main__":
    icons = load_embedded_pngs()
    print(f"Loaded {len(icons)} official embedded PNG icons: {sorted(icons.keys())}")
    for path in (
        build_overview_pipeline(icons),
        build_per_scope_sweep_v2(icons),
        build_cross_isa_lookup_v2(),
    ):
        print(f"Wrote {path}")
