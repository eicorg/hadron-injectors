"""Draw layout.svg, a plan view of survey.csv. Standard library only.

Polylines join element exit points. Panels: the whole chain, the Linac and Booster area, and the C5 injection
detail with the LTB end and the ring IJFOIL marker.

Usage: python plan.py [survey.csv] [layout.svg]
"""

import csv
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
COLORS = {
    "rfq_mebt_dtl": "#7b3294", "hebt": "#c2a5cf", "ltb": "#e66101",
    "booster": "#1b7837", "bta": "#5aae61", "ags": "#2166ac",
    "ags_h10_to_h13": "#2166ac", "atr_hsr": "#b2182b",
    "hsr_warm_inj": "#d6604d", "hsr": "#4d4d4d",
}
LABELS = {
    "rfq_mebt_dtl": "RFQ, MEBT, DTL", "hebt": "HEBT", "ltb": "LTB",
    "booster": "Booster", "bta": "BtA", "ags": "AGS", "atr_hsr": "AtR",
    "hsr_warm_inj": "HSR warm injection", "hsr": "HSR",
}
PANEL = 420
PAD = 28


def read(path):
    branches = {}
    for r in csv.DictReader(open(path)):
        branches.setdefault(r["branch"], []).append(
            (float(r["z_east_m"]), float(r["x_north_m"]), r["element"]))
    return branches


def panel(branches, box, origin, title, width=1.2, marks=()):
    (e0, e1), (n0, n1) = box
    scale = (PANEL - 2 * PAD) / max(e1 - e0, n1 - n0)
    ox, oy = origin

    def xy(e, n):
        return ox + PAD + (e - e0) * scale, oy + PANEL - PAD - (n - n0) * scale

    out = [f'<rect x="{ox}" y="{oy}" width="{PANEL}" height="{PANEL}" fill="white" stroke="#bbb"/>',
           f'<clipPath id="c{ox}"><rect x="{ox}" y="{oy}" width="{PANEL}" height="{PANEL}"/></clipPath>',
           f'<g clip-path="url(#c{ox})">']
    for name, pts in branches.items():
        path = " ".join(f"{x:.2f},{y:.2f}" for x, y in (xy(e, n) for e, n, _ in pts))
        out.append(f'<polyline points="{path}" fill="none" stroke="{COLORS[name]}" '
                   f'stroke-width="{width}" stroke-linejoin="round"/>')
    for branch, element, label, dy in marks:
        e, n, _ = next(p for p in branches[branch] if p[2] == element)
        x, y = xy(e, n)
        # A negative dy puts the label on the left of the mark.
        dx, anchor = (-7, "end") if dy < 0 else (7, "start")
        out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="3.5" fill="none" stroke="{COLORS[branch]}" stroke-width="1.5"/>')
        out.append(f'<text x="{x + dx:.2f}" y="{y + abs(dy):.2f}" font-size="11" text-anchor="{anchor}">{label}</text>')
    out.append("</g>")
    # Scale bar: a round length near a quarter of the panel.
    span = (PANEL - 2 * PAD) / scale / 4
    bar = next(v for v in (1000, 500, 200, 100, 50, 20, 10, 5, 2, 1, 0.5, 0.2) if v <= span)
    x, y = ox + PAD, oy + PANEL - 10
    out.append(f'<line x1="{x}" y1="{y}" x2="{x + bar * scale:.2f}" y2="{y}" stroke="black" stroke-width="2"/>')
    out.append(f'<text x="{x + bar * scale + 5:.2f}" y="{y + 4}" font-size="11">{bar:g} m</text>')
    out.append(f'<text x="{ox + 8}" y="{oy + 16}" font-size="13" font-weight="bold">{title}</text>')
    return out


def bounds(branches, names, margin):
    pts = [p for name in names for p in branches[name]]
    es, ns = [p[0] for p in pts], [p[1] for p in pts]
    ce, cn = (min(es) + max(es)) / 2, (min(ns) + max(ns)) / 2
    half = max(max(es) - min(es), max(ns) - min(ns)) / 2 + margin
    return (ce - half, ce + half), (cn - half, cn + half)


def main():
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "survey.csv"
    dst = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / "layout.svg"
    branches = read(src)
    foil_e, foil_n, _ = next(p for p in branches["booster"] if p[2] == "IJFOIL")
    detail = ((foil_e - 2.5, foil_e + 2.5), (foil_n - 4.0, foil_n + 1.0))
    body = []
    body += panel(branches, bounds(branches, branches, 40), (0, 0), "Whole chain, RHIC floor")
    body += panel(branches, bounds(branches, ["rfq_mebt_dtl", "booster"], 8), (PANEL + 10, 0),
                  "Linac and Booster", marks=[("rfq_mebt_dtl", "RFQ_VANE_SPAN", "RFQ", 4),
                                              ("booster", "IJFOIL", "foil", 14)])
    body += panel(branches, detail, (2 * PANEL + 20, 0), "C5 injection detail", width=2.5,
                  marks=[("ltb", "IJFOIL", "LTB end", -4), ("booster", "IJFOIL", "ring IJFOIL", 4),
                         ("booster", "DHC5Z", "ring C5 exit", 12), ("ltb", "QV13", "QV13 exit", -4),
                         ("ltb", "DREND", "LTB DHC5 entrance", -4)])
    legend_y = PANEL + 22
    for i, (name, label) in enumerate(LABELS.items()):
        if label.startswith("HSR warm"):
            label = "HSR warm inj."
        x = 10 + i * 140
        body.append(f'<line x1="{x}" y1="{legend_y - 4}" x2="{x + 22}" y2="{legend_y - 4}" stroke="{COLORS[name]}" stroke-width="3"/>')
        body.append(f'<text x="{x + 28}" y="{legend_y}" font-size="12">{label}</text>')
    width, height = 3 * PANEL + 20, PANEL + 64
    dst.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="sans-serif">\n'
        f'<rect width="100%" height="100%" fill="white"/>\n' + "\n".join(body) + "\n</svg>\n")
    print(f"wrote {dst}")


if __name__ == "__main__":
    main()
