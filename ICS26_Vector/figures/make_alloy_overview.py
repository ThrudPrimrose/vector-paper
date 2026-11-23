#!/usr/bin/env python3
"""Generate a compact, double-column iconic draw.io XML architecture overview for Alloy (ICS '27).

Enforces the paper's 1 global color scheme (matching hpcagent_bench.stats.palette tab20 dark-first +
style neutrals and Figure 1's TikZ/CPF badges) and a sleek ~2.95:1 double-column aspect ratio
(7.00 x 2.37 in placed height) while keeping all text legible at 7-8.5 pt in print.

Usage:
    python3 make_alloy_overview.py
"""

from __future__ import annotations

import base64
import io
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image

FIG_DIR = Path(__file__).resolve().parent

# ---- 1 Global Paper Color Scheme (exact hpcagent_bench.stats.palette tab20 dark-first) ----
BLUE = "#1F77B4"
BLUE_BG = "#EEF5FB"
BLUE_MID = "#7FB3D5"

ORANGE = "#FF7F0E"
ORANGE_DARK = "#C85A00"
ORANGE_BG = "#FFF4EB"

GREEN = "#2CA02C"
GREEN_DARK = "#1E741E"
GREEN_BG = "#EDF7ED"

RED = "#D62728"
RED_DARK = "#9E1B1C"
RED_BG = "#FCEEED"

PURPLE = "#9467BD"
PURPLE_DARK = "#6B4291"
PURPLE_BG = "#F4EFF8"

INK = "#1C1C1E"
MUTED = "#6B6B70"
RULE = "#D6D6DA"
SURFACE = "#F7F7F9"


def extract_uri(xml_path: str | Path, cell_id: str) -> str:
    tree = ET.parse(xml_path)
    for c in tree.iter("mxCell"):
        if c.get("id") == cell_id:
            st = c.get("style", "")
            i = st.find("image=data:")
            if i == -1:
                raise ValueError(f"No data URI in {xml_path}:{cell_id}")
            end = st.find(";", i)
            return st[i + 6 : end] if end != -1 else st[i + 6 :]
    raise KeyError(f"Cell {cell_id} not found in {xml_path}")


def crop_bottom_png(uri: str, keep_ratio: float = 0.80) -> str:
    _, b64 = uri.split(",", 1)
    im = Image.open(io.BytesIO(base64.b64decode(b64))).convert("RGBA")
    w, h = im.size
    cropped = im.crop((0, 0, w, int(h * keep_ratio)))
    bbox = cropped.getbbox()
    if bbox:
        cropped = cropped.crop(bbox)
    buf = io.BytesIO()
    cropped.save(buf, format="PNG", optimize=True)
    return "data:image/png," + base64.b64encode(buf.getvalue()).decode("ascii")


def shrink_png_uri(uri: str, max_px: int = 220) -> str:
    if "image/png" not in uri:
        return uri
    _, b64 = uri.split(",", 1)
    im = Image.open(io.BytesIO(base64.b64decode(b64))).convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    if max(im.size) > max_px:
        im.thumbnail((max_px, max_px), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    return "data:image/png," + base64.b64encode(buf.getvalue()).decode("ascii")


def load_icons() -> dict[str, str]:
    alloy_wf = FIG_DIR / "alloy_workflow.drawio"
    cfg_prop = Path("/tmp/gdrive_visuals/config_propagation.drawio")
    cost_mod = Path("/tmp/gdrive_visuals/cost_model.drawio")
    for p in (alloy_wf, cfg_prop, cost_mod):
        if not p.exists():
            raise FileNotFoundError(f"Missing icon source {p}")
    return {
        "c": shrink_png_uri(extract_uri(cfg_prop, "Oh4NLDovJbAWCyvIZ9-_-1"), 160),
        "cpp": shrink_png_uri(extract_uri(alloy_wf, "taiwbFhAwXaF9Ebom2k--74"), 160),
        "python": shrink_png_uri(extract_uri(alloy_wf, "taiwbFhAwXaF9Ebom2k--76"), 160),
        "numpy": shrink_png_uri(extract_uri(alloy_wf, "taiwbFhAwXaF9Ebom2k--75"), 200),
        "code_doc": extract_uri(alloy_wf, "R7YQS9j6T7NX4j1Bsfz7-12"),
        "code_gear_sm": extract_uri(alloy_wf, "R7YQS9j6T7NX4j1Bsfz7-13"),
        "code_gear": extract_uri(alloy_wf, "R7YQS9j6T7NX4j1Bsfz7-43"),
        "dace_d": extract_uri(cfg_prop, "m51WQg6QiHyv3QD8OZC4-100"),
        "binary_lower": extract_uri(alloy_wf, "R7YQS9j6T7NX4j1Bsfz7-29"),
        "speedo": shrink_png_uri(extract_uri(alloy_wf, "R7YQS9j6T7NX4j1Bsfz7-80"), 160),
        "bolt": shrink_png_uri(extract_uri(alloy_wf, "R7YQS9j6T7NX4j1Bsfz7-82"), 160),
        "agent": shrink_png_uri(crop_bottom_png(extract_uri(cfg_prop, "m51WQg6QiHyv3QD8OZC4-12"), 0.80), 200),
        "exe": shrink_png_uri(crop_bottom_png(extract_uri(cfg_prop, "m51WQg6QiHyv3QD8OZC4-14"), 0.80), 180),
        "nvidia": extract_uri(cfg_prop, "m51WQg6QiHyv3QD8OZC4-98"),
        "riscv": shrink_png_uri(extract_uri(cfg_prop, "m51WQg6QiHyv3QD8OZC4-99"), 160),
        "db": shrink_png_uri(extract_uri(cost_mod, "gifjQ0JJSmmLTV7xaXKZ-31"), 180),
        "gnu": shrink_png_uri(extract_uri(cost_mod, "gifjQ0JJSmmLTV7xaXKZ-32"), 180),
        "llvm": shrink_png_uri(extract_uri(cost_mod, "gifjQ0JJSmmLTV7xaXKZ-33"), 200),
    }


def build_overview() -> ET.Element:
    icons = load_icons()

    # Compact double-column canvas: 1640 x 556 (~2.95:1 -> 2.37 in tall at 7.0 in ACM text width!)
    mxfile = ET.Element("mxfile", host="app.diagrams.net", type="device")
    diagram = ET.SubElement(mxfile, "diagram", name="Alloy Overview", id="alloy-overview")
    model = ET.SubElement(
        diagram,
        "mxGraphModel",
        dx="1680",
        dy="600",
        grid="1",
        gridSize="10",
        guides="1",
        tooltips="1",
        connect="1",
        arrows="1",
        fold="1",
        page="1",
        pageScale="1",
        pageWidth="1640",
        pageHeight="560",
        math="0",
        shadow="0",
    )
    root = ET.SubElement(model, "root")
    ET.SubElement(root, "mxCell", id="0")
    ET.SubElement(root, "mxCell", id="1", parent="0")

    def box(
        cid: str,
        label: str,
        x: float,
        y: float,
        w: float,
        h: float,
        *,
        fill: str = "#FFFFFF",
        stroke: str = BLUE,
        sw: float = 2.4,
        dashed: bool = False,
        arc: int = 8,
        fs: int = 21,
        color: str = INK,
        align: str = "center",
        valign: str = "middle",
    ) -> None:
        dash = "dashed=1;dashPattern=8 5;" if dashed else ""
        st = (
            f"rounded=1;whiteSpace=wrap;html=1;arcSize={arc};"
            f"fillColor={fill};strokeColor={stroke};strokeWidth={sw};{dash}"
            f"align={align};verticalAlign={valign};fontFamily=Helvetica;fontSize={fs};"
            f"fontColor={color};spacingTop=2;spacingLeft=4;spacingRight=4;"
        )
        c = ET.SubElement(root, "mxCell", id=cid, value=label, style=st, vertex="1", parent="1")
        ET.SubElement(c, "mxGeometry", x=str(x), y=str(y), width=str(w), height=str(h), **{"as": "geometry"})

    def text(
        cid: str,
        label: str,
        x: float,
        y: float,
        w: float,
        h: float,
        *,
        fs: int = 21,
        color: str = INK,
        align: str = "center",
        valign: str = "middle",
    ) -> None:
        st = (
            f"text;html=1;strokeColor=none;fillColor=none;align={align};verticalAlign={valign};"
            f"whiteSpace=wrap;rounded=0;fontFamily=Helvetica;fontSize={fs};fontColor={color};"
        )
        c = ET.SubElement(root, "mxCell", id=cid, value=label, style=st, vertex="1", parent="1")
        ET.SubElement(c, "mxGeometry", x=str(x), y=str(y), width=str(w), height=str(h), **{"as": "geometry"})

    def img(cid: str, key: str, x: float, y: float, w: float, h: float) -> None:
        st = f"shape=image;verticalLabelPosition=bottom;verticalAlign=top;imageAspect=1;aspect=fixed;image={icons[key]};"
        c = ET.SubElement(root, "mxCell", id=cid, value="", style=st, vertex="1", parent="1")
        ET.SubElement(c, "mxGeometry", x=str(x), y=str(y), width=str(w), height=str(h), **{"as": "geometry"})

    def rect(cid: str, x: float, y: float, w: float, h: float, fill: str, stroke: str, sw: float = 1.5) -> None:
        st = f"rounded=0;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};strokeWidth={sw};"
        c = ET.SubElement(root, "mxCell", id=cid, value="", style=st, vertex="1", parent="1")
        ET.SubElement(c, "mxGeometry", x=str(x), y=str(y), width=str(w), height=str(h), **{"as": "geometry"})

    def chevron_v(cid: str, label: str, x: float, y: float, w: float, h: float, fs: int = 21) -> None:
        st = (
            "shape=offPageConnector;whiteSpace=wrap;html=1;direction=north;size=0.30;"
            f"fillColor={BLUE_BG};strokeColor={BLUE};strokeWidth=2.4;"
            f"fontFamily=Helvetica;fontSize={fs};fontColor={BLUE};fontStyle=1;horizontal=0;"
        )
        c = ET.SubElement(root, "mxCell", id=cid, value=label, style=st, vertex="1", parent="1")
        ET.SubElement(c, "mxGeometry", x=str(x), y=str(y), width=str(w), height=str(h), **{"as": "geometry"})

    def edge(
        cid: str,
        pts: list[tuple[float, float]],
        *,
        color: str = BLUE,
        sw: float = 3.2,
        start_arrow: str = "none",
        end_arrow: str = "classic",
        dashed: bool = False,
    ) -> None:
        dash = "dashed=1;dashPattern=8 5;" if dashed else ""
        st = (
            f"endArrow={end_arrow};endFill=1;startArrow={start_arrow};startFill=1;"
            f"html=1;rounded=1;strokeColor={color};strokeWidth={sw};{dash}"
        )
        c = ET.SubElement(root, "mxCell", id=cid, value="", style=st, edge="1", parent="1")
        g = ET.SubElement(c, "mxGeometry", relative="1", **{"as": "geometry"})
        ET.SubElement(g, "mxPoint", x=str(pts[0][0]), y=str(pts[0][1]), **{"as": "sourcePoint"})
        ET.SubElement(g, "mxPoint", x=str(pts[-1][0]), y=str(pts[-1][1]), **{"as": "targetPoint"})
        if len(pts) > 2:
            arr = ET.SubElement(g, "Array", **{"as": "points"})
            for px, py in pts[1:-1]:
                ET.SubElement(arr, "mxPoint", x=str(px), y=str(py))

    # =========================================================================
    # Top Feedback Rail: y = 4 .. 44
    # Top Band (Agent + Tool 1): y = 48 .. 258   (height 210)
    # Gap (intrinsics/math flow): y = 258 .. 292 (height 34)
    # Bottom Band (Source + Tool 2): y = 292 .. 554 (height 262)
    # =========================================================================

    # 1. LEFT COLUMN: Coding Agent (Purple) + Source & SDFG (Neutral)
    box("agent-box", "", 15, 48, 248, 210, fill=PURPLE_BG, stroke=PURPLE, sw=2.6, arc=10)
    img("agent-ico", "agent", 97, 60, 84, 84)
    text("agent-title", "<b>Coding Agent</b>", 24, 148, 230, 32, fs=25, color=PURPLE_DARK)
    text("agent-sub", "High-level schedule<br>(tiling, fusion, buffering)", 20, 182, 238, 66, fs=20, color=MUTED)

    box("src-box", "", 15, 292, 248, 262, fill=SURFACE, stroke=MUTED, sw=2.2, arc=10)
    text("src-hdr", "<b>Source &amp; SDFG</b>", 24, 298, 230, 30, fs=23, color=INK)
    img("ico-c", "c", 48, 334, 48, 48)
    img("ico-cpp", "cpp", 156, 334, 48, 48)
    img("ico-py", "python", 48, 388, 48, 48)
    img("ico-np", "numpy", 126, 398, 106, 40)
    edge("e-lang-sdfg", [(139, 440), (139, 462)], color=MUTED, sw=2.8)
    img("ico-src-doc", "code_doc", 42, 466, 62, 62)
    img("ico-src-dace", "dace_d", 80, 478, 38, 40)
    text("src-sdfg-lbl", "<b>Canonical<br>SDFG</b>", 132, 470, 120, 52, fs=19, color=BLUE, align="left")
    text("src-lift-lbl", "C-to-NumPy / DaCe", 24, 526, 230, 24, fs=18, color=MUTED)

    # 2. MIDDLE-TOP BAND: Tool 1 — alloy_isa (Primary Blue)
    box("t1-band", "", 326, 48, 996, 210, fill=BLUE_BG, stroke=BLUE, sw=2.6, arc=8)
    text(
        "t1-hdr",
        f"<b>Tool 1: <font face='Courier New'>alloy_isa</font></b>"
        f" &nbsp;<font color='{MUTED}'>— Host Discovery · Checked Cross-ISA Lookup · Math Ladder</font>",
        342, 54, 968, 30, fs=22, color=BLUE, align="left",
    )

    img("t1-db", "db", 358, 92, 68, 68)
    img("t1-gear", "code_gear_sm", 406, 124, 40, 40)
    text("t1-db-lbl", "<b>Host Probes</b><br>414+22 SIMD<br>180 math rungs", 332, 166, 140, 82, fs=18, color=INK)

    targets = [
        ("CPU SIMD", "AVX · NEON · SVE", None, 492, 92),
        ("Arm SME", "2D ZA tiles (QEMU)", None, 666, 92),
        ("Hopper", "TMA + wgmma", "nvidia", 840, 92),
        ("CDNA2/3", "MI300A · MFMA", None, 492, 174),
        ("Tensix", "Blackhole · SFPI", None, 666, 174),
        ("SoftHier", "iDMA + RedMulE", "riscv", 840, 174),
    ]
    for idx, (title, sub, icon_k, tx, ty) in enumerate(targets):
        box(f"tgt-{idx}", "", tx, ty, 166, 72, fill="#FFFFFF", stroke=BLUE_MID, sw=1.8, arc=12)
        if icon_k == "nvidia":
            img(f"tgt-ico-{idx}", "nvidia", tx + 10, ty + 9, 40, 26)
            text(f"tgt-t-{idx}", f"<b>{title}</b>", tx + 54, ty + 7, 106, 28, fs=20, color=INK, align="left")
        elif icon_k == "riscv":
            img(f"tgt-ico-{idx}", "riscv", tx + 8, ty + 7, 40, 30)
            text(f"tgt-t-{idx}", f"<b>{title}</b>", tx + 54, ty + 7, 106, 28, fs=20, color=INK, align="left")
        else:
            text(f"tgt-t-{idx}", f"<b>{title}</b>", tx + 6, ty + 7, 154, 28, fs=20, color=INK, align="center")
        text(f"tgt-s-{idx}", sub, tx + 4, ty + 39, 158, 26, fs=17, color=MUTED, align="center")

    edge("e-t1-guar", [(1010, 168), (1038, 168)], color=BLUE, sw=3.0)

    # 3 Structured Guarantees (Green / Red / Orange from global palette)
    box(
        "g-ok",
        f"<b>✓ Checked code + wait</b><br><span style='font-size:16px;color:{MUTED};'>Variant-tagged silicon / sim</span>",
        1044, 92, 264, 48, fill=GREEN_BG, stroke=GREEN, sw=2.0, arc=14, fs=19, color=GREEN_DARK,
    )
    box(
        "g-ref",
        f"<b>✗ Infeasible + repair</b><br><span style='font-size:16px;color:{MUTED};'>Nearest legal shape &amp; tail</span>",
        1044, 146, 264, 48, fill=RED_BG, stroke=RED, sw=2.0, arc=14, fs=19, color=RED_DARK,
    )
    box(
        "g-math",
        f"<b>∿ Minimax math rung</b><br><span style='font-size:16px;color:{MUTED};'>≤ ulp bound · 19 functions</span>",
        1044, 200, 264, 48, fill=ORANGE_BG, stroke=ORANGE, sw=2.0, arc=14, fs=19, color=ORANGE_DARK,
    )

    # 3. MIDDLE-BOTTOM BAND: Tool 2 — alloy_sweep (Primary Blue)
    box("t2-band", "", 326, 292, 996, 262, fill=BLUE_BG, stroke=BLUE, sw=2.6, arc=8)
    text(
        "t2-hdr",
        f"<b>Tool 2: <font face='Courier New'>alloy_sweep</font></b>"
        f" &nbsp;<font color='{MUTED}'>— Per-Scope Outlining · Multi-Compiler Sweep · Verify &amp; Select</font>",
        342, 298, 968, 30, fs=22, color=BLUE, align="left",
    )

    # Stage A: 3 Outlined Scope Docs
    for idx, sy in enumerate((338, 396, 454)):
        img(f"sc-doc-{idx}", "code_doc", 356, sy, 54, 54)
        img(f"sc-dace-{idx}", "dace_d", 390, sy + 10, 32, 34)
    text("sc-lbl", "<b>Scopes 1..k</b><br><font face='Courier New'>extern \"C\"</font>", 336, 510, 126, 40, fs=17, color=INK)

    # Chevron 1
    chevron_v("chev-1", "Emit & Sweep", 468, 336, 52, 204, fs=21)

    # Stage B: 3 Compiler Rows + Verification Squares (Red / Orange / Green from global palette!)
    img("cmp-g-1", "code_gear", 542, 338, 56, 56)
    img("cmp-gnu", "gnu", 574, 344, 48, 48)
    text("cmp-lbl-1", "<b>GCC</b><br>flags / tails", 632, 342, 134, 46, fs=18, color=INK, align="left")
    for k, (fc, sc) in enumerate([(RED_BG, RED), (ORANGE_BG, ORANGE), (GREEN_BG, GREEN)]):
        rect(f"v1-{k}", 778, 340 + k * 17, 20, 17, fc, sc)

    img("cmp-g-2", "code_gear", 542, 400, 56, 56)
    img("cmp-llvm", "llvm", 566, 404, 62, 50)
    text("cmp-lbl-2", "<b>Clang</b><br>inline math", 632, 404, 134, 46, fs=18, color=INK, align="left")
    for k, (fc, sc) in enumerate([(RED_BG, RED), (GREEN_BG, GREEN), (ORANGE_BG, ORANGE)]):
        rect(f"v2-{k}", 778, 402 + k * 17, 20, 17, fc, sc)

    img("cmp-g-3", "code_gear", 542, 462, 56, 56)
    box("cmp-gpu-badge", "<b>icx · nvc<br>nvcc · hipcc</b>", 632, 466, 132, 48, fill="#FFFFFF", stroke=BLUE_MID, sw=1.8, arc=10, fs=17, color=BLUE)
    for k, (fc, sc) in enumerate([(ORANGE_BG, ORANGE), (GREEN_BG, GREEN), ("#B7E4B7", GREEN_DARK)]):
        rect(f"v3-{k}", 778, 464 + k * 17, 20, 17, fc, sc)

    text("ver-cap", "<b>Verify:</b> fuzz band + 16× reduction check", 524, 522, 306, 26, fs=16, color=MUTED, align="left")

    # Chevron 2
    chevron_v("chev-2", "Select / Scope", 834, 336, 52, 204, fs=21)

    # Stage C: Profiled (Blue) & Speculative (Orange) Selection Cards
    box("sel-prof", "", 910, 338, 396, 94, fill="#FFFFFF", stroke=BLUE, sw=2.0, arc=12)
    img("ico-speedo", "speedo", 926, 353, 64, 64)
    text(
        "txt-prof",
        f"<b>Profiled Selection</b><br>Shared-buffer timing<br><font color='{MUTED}'>95% median CI vs. default</font>",
        1002, 344, 294, 82, fs=19, color=INK, align="left",
    )

    box("sel-spec", "", 910, 444, 396, 94, fill="#FFFFFF", stroke=ORANGE, sw=2.0, arc=12)
    img("ico-roof", "binary_lower", 928, 460, 60, 60)
    text(
        "txt-spec",
        f"<b>Speculative Selection</b><br><font face='Courier New'>llvm-mca</font> roofline model<br><font color='{MUTED}'>Zero timing · bounded regret</font>",
        1002, 450, 294, 82, fs=19, color=INK, align="left",
    )

    # 4. RIGHT COLUMN: Verified Binary & Workspace (Success Green)
    box("out-box", "", 1378, 162, 246, 298, fill=GREEN_BG, stroke=GREEN, sw=2.8, arc=12)
    img("out-exe", "exe", 1412, 182, 84, 84)
    img("out-bolt", "bolt", 1512, 192, 68, 68)
    text("out-title", "<b>Verified Binary<br>&amp; Workspace</b>", 1388, 276, 226, 52, fs=24, color=GREEN_DARK)
    text(
        "out-sub",
        "• Linked <font face='Courier New'>.so</font> (<font face='Courier New'>libomp</font>)<br>"
        "• Checked target kernel<br>"
        "• Per-scope C + Makefile<br>"
        "• Ranked timing report",
        1394, 336, 220, 112, fs=18, color=INK, align="left",
    )

    # 5. CONNECTORS (Global palette: Purple agent, Blue data, Orange math/intrinsics, Green output)
    edge("e-agent-t1", [(263, 152), (326, 152)], color=PURPLE, sw=3.2, start_arrow="classic", end_arrow="classic")
    text("lbl-agent-t1", "ask /<br>facts", 262, 98, 66, 48, fs=18, color=PURPLE_DARK)

    edge("e-src-t2", [(263, 424), (326, 424)], color=BLUE, sw=3.2)

    edge("e-t1-t2", [(758, 258), (758, 292)], color=ORANGE, sw=3.2)
    text("lbl-t1-t2", "checked intrinsic tasklets &amp; inline math rungs", 770, 260, 440, 28, fs=18, color=ORANGE_DARK, align="left")

    edge("e-t1-out", [(1322, 168), (1352, 168), (1352, 242), (1378, 242)], color=GREEN, sw=3.0)
    edge("e-t2-out", [(1322, 424), (1352, 424), (1352, 376), (1378, 376)], color=GREEN, sw=3.2)

    edge("e-feedback", [(1501, 162), (1501, 20), (139, 20), (139, 48)], color=PURPLE, sw=2.8, dashed=True)
    box(
        "lbl-feedback",
        "<b>Iterative agent loop:</b> inspect report, edit any scope, re-query or re-sweep",
        455, 4, 770, 32, fill="#FFFFFF", stroke="none", sw=0, fs=19, color=PURPLE_DARK,
    )

    ET.indent(mxfile)
    return mxfile


def main() -> None:
    out_drawio = FIG_DIR / "alloy_overview.drawio"
    mxfile = build_overview()
    ET.ElementTree(mxfile).write(out_drawio, encoding="utf-8", xml_declaration=False)
    print(f"Wrote {out_drawio} ({out_drawio.stat().st_size // 1024} KB)")

    out_pdf = FIG_DIR / "alloy_overview.pdf"
    env_cmd = (
        f"WAYLAND_DISPLAY= HOME=/tmp/drawio-home XDG_CONFIG_HOME=/tmp/drawio-home/.config "
        f"xvfb-run -a /tmp/drawio-test/squashfs-root/drawio "
        f"--no-sandbox --disable-gpu --disable-dev-shm-usage --ozone-platform=x11 "
        f"-x -f pdf --crop -o {out_pdf} {out_drawio} && "
        f"pdfcrop {out_pdf} {out_pdf} >/dev/null && "
        f"pdftoppm -png -r 150 {out_pdf} /tmp/alloy_overview_v2"
    )
    subprocess.run(["bash", "-c", env_cmd], check=True)
    print(f"Exported & cropped {out_pdf} ({out_pdf.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
