"""Consistency checks for the Figure 4 reproduction. They use the dots read from the PDF
(extract_figure_points.py) and, for the controls, replay.py's generator. Run: python checks.py"""

import csv
import math
from pathlib import Path

import numpy as np

import replay as R

HERE = Path(__file__).resolve().parent
pts = list(csv.DictReader(open(R.POINTS, encoding="utf-8")))
cmp_ = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
d_pub = np.array([float(r["Distance (m)"]) for r in pts])
y_pub = np.array([float(r["RSS (dBm)"]) for r in pts])
tol_x = R.TOL_PT * R.axis_scale("x")
tol_y = R.TOL_PT * R.axis_scale("y")
dist, rss = R.generate()
k = np.flatnonzero((rss >= R.YMIN) & (rss <= R.YMAX))

print("1. Dots in the PDF")
import fitz  # PyMuPDF
doc = fitz.open(str(HERE / "sources" / "10.3390--s17081927.pdf"))
n_circ = {}
for i, page in enumerate(doc, 1):
    c = sum(1 for d in page.get_drawings(extended=True)
            if d.get("type") == "f" and [it[0] for it in d["items"]] == ["c"] * 4 and abs(d["rect"].width - 0.9) < 0.01)
    if c:
        n_circ[i] = c
print(f"   0.9-pt filled circles per page: {n_circ} (994 plotted samples + 1 legend key on page 6; none elsewhere)")
order = np.array([int(r["draw_order"]) for r in pts])
print(f"   drawing order of the dots is increasing: {bool(np.all(np.diff(order) > 0))}")

print("2. Distance of every dot = 20 * rand draw, in the order drawn")
print(f"   994 dots take 994 of the 1000 consecutive rand draws {R.SKIP}-{R.SKIP + R.N - 1}; "
      f"the other 6 are {', '.join(str(R.SKIP + i) for i in np.flatnonzero(rss > R.YMAX))}")
print(f"   their distances: {', '.join(f'{dist[i]:.4f}' for i in np.flatnonzero(rss > R.YMAX))} m; "
      f"their generated RSS: {', '.join(f'{rss[i]:.1f}' for i in np.flatnonzero(rss > R.YMAX))} dBm "
      f"(above the axis top at {R.YMAX:g}); smallest plotted distance {d_pub.min():.4f} m")
print(f"   generated samples below {R.YMIN:g} dBm: {int((rss < R.YMIN).sum())}")

print("3. Controls: the same in-order comparison with another stream position or seed")
for label, seed, shift in [("position -1", R.SEED, -1), ("position +1", R.SEED, 1), ("position +10", R.SEED, 10),
                           ("seed 0", 0, 0), ("seed 1", 1, 0), ("seed 42", 42, 0), ("seed 2024", 2024, 0)]:
    u = np.random.RandomState(seed).random_sample(R.SKIP + R.N + 20)
    d = R.XMAX * u[R.SKIP + shift + k]
    print(f"   {label}: {int((abs(d_pub - d) <= tol_x).sum())} of 994 plotted distances within {tol_x:.1e} m")
print(f"   seed 5489, position 0 (as replayed): {int((abs(d_pub - dist[k]) <= tol_x).sum())} of 994")

print("4. The noise: the plotted RSS minus the model, divided by sqrt(10)")
z_pub = (y_pub - (R.P1M - 10 * R.ALPHA * np.log10(d_pub))) / math.sqrt(R.SIGMA2)
z_gen = R.matlab_randn(R.N, 2 * (R.SKIP + R.N))[k]
print(f"   994 values: mean {z_pub.mean():.3f}, sd {z_pub.std():.3f}; correlation with MATLAB randn(1000,1) "
      f"(same positions) {np.corrcoef(z_pub, z_gen)[0, 1]:.6f}; largest |difference| {np.abs(z_pub - z_gen).max():.1e}")
A = np.c_[np.ones(994), -10 * np.log10(d_pub), z_gen]
c, *_ = np.linalg.lstsq(A, y_pub, rcond=None)
print(f"   least squares y = P1m - 10 alpha log10(d) + s z over the dots: P1m {c[0]:.4f}, alpha {c[1]:.5f}, "
      f"s {c[2]:.6f} (sqrt(10) = {math.sqrt(10):.6f})")
alt = R.matlab_randn(R.N, 2 * (R.SKIP + R.N) + 2)[k]
print(f"   control, randn started one draw later: correlation {np.corrcoef(z_pub, alt)[0, 1]:.3f}")

print("5. The plotted 'Model' curve (red line, read from the PDF) against -56 - 25 log10(d)")
page = doc[5]
xs = R.axis_scale("x"); ys = R.axis_scale("y")
ax = {r["axis"]: [] for r in csv.DictReader(open(HERE / "axes.csv"))}
for r in csv.DictReader(open(HERE / "axes.csv")):
    ax[r["axis"]].append((float(r["tick_pt"]), float(r["tick_label"])))
bx, ax0 = np.polyfit(*zip(*ax["x"]), 1)
by, ay0 = np.polyfit(*zip(*ax["y"]), 1)
line = None
for d in page.get_drawings(extended=True):
    if d.get("type") == "s" and len(d["items"]) > 3 and tuple(d["color"]) == (1.0, 0.0, 0.0):
        line = d
P = np.array([(p.x, p.y) for it in line["items"] if it[0] == "l" for p in (it[1], it[2])])
dm, rm = bx * P[:, 0] + ax0, by * P[:, 1] + ay0
m = dm > 0
print(f"   {len(set(map(tuple, P.round(3))))} vertices, distance {dm[m].min():.3f}-{dm[m].max():.3f} m; "
      f"largest |plotted - (-56 - 25 log10 d)| = {np.abs(rm[m] - (R.P1M - 25 * np.log10(dm[m]))).max():.3f} dBm "
      f"(the polyline is straight between vertices)")
print(f"   the curve starts where the model reaches the axis top: d = {dm[m].min():.3f} m, "
      f"-56 - 25 log10 d = {R.P1M - 25 * np.log10(dm[m].min()):.2f} dBm")

print("6. The 2039 draws before the samples")
_, pos = R.matlab_randn(1000, 0, return_pos=True)
_, pos2 = R.matlab_randn(1020, 0, return_pos=True)
print(f"   randn(1000,1) from the start of the stream ends at word {pos} (= {pos / 2:.0f} doubles); "
      f"randn(1020,1) ends at word {pos2}")
print(f"   2039 doubles = 4078 words = randn(1000,1) + rand(1020,1) ({pos} + 2040) = randn(1020,1) + rand(1000,1) ({pos2} + 2000): "
      f"{pos + 2040 == 4078} / {pos2 + 2000 == 4078}. Both are only arithmetic fits; nothing in the paper says what was drawn.")

print("7. Compare file")
print(f"   compare.csv: {len(cmp_)} rows; largest |diff| {max(abs(float(r['Distance (m)_diff'])) for r in cmp_):.2e} m, "
      f"{max(abs(float(r['RSS (dBm)_diff'])) for r in cmp_):.2e} dBm")
