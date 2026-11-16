# Usage: python3 make_alloy_workflow.py vectorizer_workflow_two.drawio alloy_workflow.drawio
#        drawio -x -f pdf --crop -o alloy_workflow.drawio.pdf alloy_workflow.drawio && pdfcrop alloy_workflow.drawio.pdf alloy_workflow.drawio.pdf
# Regenerating overwrites manual edits of alloy_workflow.drawio; once the owner polishes it in drawio, edit that file instead.
"""Build figures/alloy_workflow.drawio from the Vectra figure: same flow and style, relabeled for Alloy, with a
Discover band above and the agent's tools below."""

import sys
import xml.etree.ElementTree as ET

src, out = sys.argv[1], sys.argv[2]
tree = ET.parse(src)
root = tree.find(".//root")
DY = 210.0  # room for the Discover band
BLUE = "fillColor=#F7FCFF;strokeColor=#6c8ebf;strokeWidth=3;"
ARROW = "endArrow=classic;html=1;rounded=0;strokeColor=#6c8ebf;strokeWidth=6;"

cells = {c.get("id"): c for c in root.iter("mxCell")}
for c in cells.values():
    if c.get("parent") != "1":
        continue
    g = c.find("mxGeometry")
    if g is None:
        continue
    if g.get("y") is not None:
        g.set("y", str(float(g.get("y")) + DY))
    for p in g.iter("mxPoint"):
        if p.get("y") is not None:
            p.set("y", str(float(p.get("y")) + DY))


def relabel(suffix: str, text: str, size: int) -> None:
    (cell,) = [c for i, c in cells.items() if i.endswith(suffix)]
    cell.set("value", f'<div align="center"><font style="font-size: {size}px; color: rgb(0, 0, 0);">{text}</font></div>')


relabel("Tq-0-41", "Ingest the canonical parallel form", 42)
relabel("Tq-0-6", "Emit candidates per scope", 36)
(emit,) = [c for i, c in cells.items() if i.endswith("Tq-0-6")]
emit.find("mxGeometry").set("x", "300")
relabel("sfz7-110", "Verify on fuzzed inputs, then time or predict", 36)
relabel("Tq-0-44", "Select per scope, link one library", 38)
for suffix, text in (("Acm-2", "gcc<br>strict"), ("Acm-3", "clang<br>contract"), ("Acm-4", "icx<br>fast")):
    (cell,) = [c for i, c in cells.items() if i.endswith(suffix)]
    cell.set("value", f'<font style="font-size: 26px;">{text}</font>')


def box(ident: str, text: str, x: float, y: float, w: float, h: float, size: int = 32, extra: str = "") -> None:
    cell = ET.SubElement(root, "mxCell", id=ident, parent="1", vertex="1",
                         value=f'<font style="font-size: {size}px;">{text}</font>',
                         style=f"rounded=1;whiteSpace=wrap;html=1;arcSize=8;align=center;verticalAlign=middle;{BLUE}{extra}")
    ET.SubElement(cell, "mxGeometry", x=str(x), y=str(y), width=str(w), height=str(h), **{"as": "geometry"})


def arrow(ident: str, source: str, target: str, style: str = "", label: str = "") -> None:
    cell = ET.SubElement(root, "mxCell", id=ident, parent="1", edge="1", source=source, target=target,
                         value=f'<font style="font-size: 26px;">{label}</font>' if label else "",
                         style=f"edgeStyle=orthogonalEdgeStyle;{ARROW}{style}")
    ET.SubElement(cell, "mxGeometry", relative="1", **{"as": "geometry"})


box("alloy-discover",
    "<b>Discover</b> the host once: compilers and the flags they honor, memory bandwidth, the cost of a parallel "
    "region, an instruction-set table checked by execution (373 vector rows, CUDA and HIP rows, Tensix tile calls), "
    "and math kernel ladders with measured error", 50, 20, 1425, 150, 30)
ROW = DY + 760
box("alloy-codegen", "<b>Code generator</b><br>calls Alloy as its backend and takes the selected library", 50, ROW, 330,
    170, 26)
box("alloy-agent", "<b>Coding agent</b><br>decides whether and when to call the tools", 420, ROW, 330, 170, 26)
box("alloy-search", "<b>Search tools</b>, profiled or speculative: the library, per-scope sources, makefile, and "
    "report", 790, ROW, 330, 170, 26)
box("alloy-lookup", "<b>Lookup</b>, one request form for every target: code with its check, or infeasible with the "
    "fix, or invalid", 1160, ROW, 315, 170, 26)

arrow("alloy-a1", "alloy-discover", "R7YQS9j6T7NX4j1Bsfz7-108", "exitX=0.53;exitY=1;entryX=1;entryY=0.5;")
arrow("alloy-a2", "alloy-agent", "alloy-search")
arrow("alloy-a4", "alloy-search", "R7YQS9j6T7NX4j1Bsfz7-108", "exitX=0.5;exitY=0;entryX=0;entryY=0.5;")
arrow("alloy-a5", "alloy-discover", "alloy-lookup", "exitX=0.97;exitY=1;entryX=0.9;entryY=0;")
arrow("alloy-a6", "alloy-codegen", "taiwbFhAwXaF9Ebom2k--84", "exitX=0.62;exitY=0;entryX=0;entryY=0.2;")
arrow("alloy-a7", "alloy-agent", "alloy-lookup", "exitX=0.5;exitY=1;entryX=0.5;entryY=1;")

ET.indent(tree)
tree.write(out, encoding="unicode")
