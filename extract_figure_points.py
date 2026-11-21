"""Read the plotted RSS samples of Figure 4 out of the article PDF and convert them to axis units.

Needs PyMuPDF (`pip install pymupdf`) and the article PDF saved as
sources/10.3390--s17081927.pdf (open access, not redistributed with this repository).
Writes the two CSV files that the other scripts read:

  axes.csv    the tick marks of Figure 4 (PDF coordinate and tick label), for both axes
  <name>.csv  one row per plotted sample, in the order the PDF draws them: PDF x and y
              coordinates (pt) and the values read off the axes (Distance in m, RSS in dBm)

How it works: every sample of the figure (page 6) is a small filled blue circle (four Bezier
curves, 0.9 pt wide); its centre is the centre of its bounding box. The axes are calibrated from
their tick marks (a short line next to a numeric label): value = a + b * pt, by least squares.
The one circle inside the legend box ("RSS samples") is the legend key and is not exported.

Run:  python extract_figure_points.py
"""

import csv
import re
import sys
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--s17081927.pdf"
OUT = HERE / "Sensors-2017-PMC5580254-10.3390--s17081927-rss-calibration-plotted-dots.csv"
AXES = HERE / "axes.csv"
PAGE = 6


def main():
    if not PDF.exists():
        sys.exit(f"missing {PDF}: save the open-access article PDF there first")
    page = fitz.open(str(PDF))[PAGE - 1]
    words = page.get_text("words")
    items = [d for d in page.get_drawings(extended=True) if d.get("type") not in ("clip", "group")]
    dots, xticks, yticks, rects = [], [], [], []
    for order, d in enumerate(items, 1):
        r, ops = d["rect"], [it[0] for it in d["items"]]
        if d["type"] == "f" and ops == ["c"] * 4 and abs(r.width - 0.9) < 0.01 and abs(r.height - 0.9) < 0.01:
            dots.append({"order": order, "x": (r.x0 + r.x1) / 2, "y": (r.y0 + r.y1) / 2})
        elif d["type"] == "s" and ops == ["l"] and r.width == 0 and abs(r.height - 2.01) < 0.01:
            xticks.append(r.x0)
        elif d["type"] == "s" and ops == ["l"] and r.height == 0 and abs(r.width - 2.01) < 0.01:
            yticks.append(r.y0)
        elif d["type"] == "s" and ops == ["re"] and 40 < r.width < 60 and 10 < r.height < 20:
            rects.append(r)                      # the legend box
    assert len(rects) == 1, rects
    legend = rects[0]

    def label(pt, axis):
        """Numeric label of a tick: the word centred under (x ticks) or left of (y ticks) it."""
        for w in words:
            if not re.fullmatch(r"-?\d+", w[4].replace("−", "-")):
                continue
            if axis == "x" and abs((w[0] + w[2]) / 2 - pt) < 3 and 449 < w[1] < 460:
                return float(w[4])
            if axis == "y" and abs((w[1] + w[3]) / 2 - pt) < 3 and w[2] < 206:
                return float(w[4].replace("−", "-"))
        raise SystemExit(f"no label for {axis} tick at {pt}")

    xt = sorted((p, label(p, "x")) for p in xticks)
    yt = sorted((p, label(p, "y")) for p in yticks)
    fits = {}
    axes_rows = []
    for ax, tk in (("x", xt), ("y", yt)):
        pt = np.array([t[0] for t in tk])
        v = np.array([t[1] for t in tk])
        b, a = np.polyfit(pt, v, 1)
        fits[ax] = (a, b)
        print(f"{ax} axis: {len(tk)} ticks, value = {a:.5f} + {b:.6f} * pt, "
              f"largest tick residual {np.abs(a + b * pt - v).max():.5f}")
        for p, lab in tk:
            axes_rows.append({"axis": ax, "tick_pt": f"{p:.4f}", "tick_label": f"{lab:g}"})
    keep = [d for d in dots if not (legend.x0 <= d["x"] <= legend.x1 and legend.y0 <= d["y"] <= legend.y1)]
    print(f"{len(dots)} circles, {len(dots) - len(keep)} in the legend box, {len(keep)} plotted samples")
    rows = []
    for i, d in enumerate(keep, 1):
        rows.append({"sample": i, "draw_order": d["order"], "x_pt": f"{d['x']:.4f}", "y_pt": f"{d['y']:.4f}",
                     "Distance (m)": f"{fits['x'][0] + fits['x'][1] * d['x']:.5f}",
                     "RSS (dBm)": f"{fits['y'][0] + fits['y'][1] * d['y']:.5f}"})
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(AXES, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(axes_rows[0]))
        w.writeheader()
        w.writerows(axes_rows)
    print(f"wrote {OUT.name} ({len(rows)} samples) and {AXES.name}")


if __name__ == "__main__":
    main()
