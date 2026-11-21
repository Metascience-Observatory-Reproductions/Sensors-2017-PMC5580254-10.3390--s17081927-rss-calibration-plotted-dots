"""Overlay the generated values on Figure 4 of the article PDF.

Left: the figure as published. Right: the same figure with
  - every dot that replay.py reproduces (distance and RSS both within the tolerance) circled in red,
  - the generated value (20 * rand draw; -56 - 25 log10 d + sqrt(10) * randn) drawn as a black cross
    at its position on both axes (converted to the page with the tick-mark calibration),
  - dots that are not reproduced circled in grey (none),
  - the recipe as a label.

Writes overlays/figure_4_overlay.png. Needs PyMuPDF, NumPy and matplotlib. Run replay.py first: it
writes compare.csv, which holds the generated values.
"""
import csv
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

import replay  # noqa: E402  (only for the tolerance and the axis scale)

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--s17081927.pdf"
OUT = HERE / "overlays"
ZOOM = 6          # render scale (pixels per pt)
RED = "#d62728"


def calibration():
    """pt -> axis value fits from axes.csv: value = a + b * pt, for both axes."""
    rows = list(csv.DictReader(open(HERE / "axes.csv")))
    fit = {}
    for ax in ("x", "y"):
        t = [(float(r["tick_pt"]), float(r["tick_label"])) for r in rows if r["axis"] == ax]
        b, a = np.polyfit([p for p, _ in t], [v for _, v in t], 1)
        fit[ax] = (a, b)
    return fit


def main():
    OUT.mkdir(exist_ok=True)
    fit = calibration()
    to_pt = {ax: (lambda v, a=a, b=b: (v - a) / b) for ax, (a, b) in fit.items()}
    rows = list(csv.DictReader(open(HERE / "compare.csv")))
    tol_x = replay.TOL_PT * replay.axis_scale("x")
    tol_y = replay.TOL_PT * replay.axis_scale("y")
    x = np.array([float(r["x_pt"]) for r in rows])
    y = np.array([float(r["y_pt"]) for r in rows])
    gx = to_pt["x"](np.array([float(r["Distance (m)_generated"]) for r in rows]))
    gy = to_pt["y"](np.array([float(r["RSS (dBm)_generated"]) for r in rows]))
    dx = np.array([float(r["Distance (m)_diff"]) for r in rows])
    dy = np.array([float(r["RSS (dBm)_diff"]) for r in rows])
    ok = (np.abs(dx) <= tol_x) & (np.abs(dy) <= tol_y)
    print(f"{int(ok.sum())} of {len(ok)} dots reproduced")

    page = fitz.open(PDF)[5]
    left, right = to_pt["x"](0), to_pt["x"](20)
    top, bottom = to_pt["y"](-30), to_pt["y"](-100)
    clip = fitz.Rect(left - 42, top - 10, right + 20, bottom + 42)
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
    img = np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]
    ext = [clip.x0, clip.x1, clip.y1, clip.y0]

    w_in = 6.2
    h_in = w_in * clip.height / clip.width + 0.9
    fig, axes = plt.subplots(1, 2, figsize=(2 * w_in, h_in), dpi=200)
    for ax in axes:
        ax.imshow(img, extent=ext, interpolation="lanczos")
        ax.set_xlim(clip.x0, clip.x1)
        ax.set_ylim(clip.y1, clip.y0)
        ax.axis("off")
    axes[0].set_title("Figure 4 as published", fontsize=11)
    axes[1].set_title(f"Figure 4: {int(ok.sum())} of {len(ok)} dots reproduced by MATLAB rng('default'); "
                      "rand, randn", fontsize=10)
    ax = axes[1]
    if (~ok).any():
        ax.scatter(x[~ok], y[~ok], s=14, facecolors="none", edgecolors="0.55", linewidths=0.35)
    ax.scatter(x[ok], y[ok], s=14, facecolors="none", edgecolors=RED, linewidths=0.35)
    ax.scatter(gx[ok], gy[ok], s=7, marker="+", color="black", linewidths=0.3)
    first = int(rows[0]["rand_position"])
    last = int(rows[-1]["rand_position"])
    ax.annotate(f"draws {first}-{last}\nd = 20 u\nRSS = -56 - 25 log10(d) + sqrt(10) z",
                (to_pt["x"](13.2), to_pt["y"](-48)), ha="center", va="top", fontsize=6, color=RED,
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=RED, lw=0.4, alpha=0.9))
    handles = [
        Line2D([], [], ls="", marker="o", mfc="none", mec=RED, label="published dot, reproduced"),
        Line2D([], [], ls="", marker="+", color="black", label="generated value"),
        Line2D([], [], ls="", marker="o", mfc="none", mec="0.55", label=f"published dot, not reproduced ({int((~ok).sum())})"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=8, frameon=False)
    fig.text(0.5, 0.045, f"max |published - generated| in this figure: {np.abs(dx).max():.1e} m (distance), "
                         f"{np.abs(dy).max():.1e} dBm (RSS)", ha="center", fontsize=7.5, color="0.3")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.92, bottom=0.1, wspace=0.03)
    fig.savefig(OUT / "figure_4_overlay.png")
    plt.close(fig)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
