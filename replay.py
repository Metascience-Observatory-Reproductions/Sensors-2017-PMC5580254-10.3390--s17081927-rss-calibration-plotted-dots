"""Regenerate the 994 plotted samples of Figure 4 ("Calibration of a propagation model") of
Correa, Barcelo, Morell & Lopez Vicario, Sensors 17(8):1927 (2017), https://doi.org/10.3390/s17081927
from MATLAB's default random stream (Mersenne Twister, seed 5489), with NumPy only.

The recipe (MATLAB):
    rng('default'); rand(2039,1);           % 2039 draws are consumed before the samples
    d   = 20*rand(1000,1);                  % Distance (m)
    rss = -56 - 25*log10(d) + sqrt(10)*randn(1000,1);   % RSS (dBm); P1m = -56, alpha = 2.5
and a sample is drawn only if -100 <= rss <= -30 (the axis limits; 6 of the 1000 lie above -30).

`rand` is NumPy's random_sample() on RandomState(5489).  MATLAB's `randn` is a ziggurat on the same
32-bit words, rebuilt below (matlab_randn); it starts at the word after the last `rand` draw.

Reads  <name>.csv  (written by extract_figure_points.py: the dots as read from the PDF, in axis units)
and axes.csv (tick marks).  Writes compare.csv.  Exits non-zero unless every plotted value is
within TOL_PT of the generated one; TOL_PT is a length on the page (pt): the dot positions in the
PDF carry about 0.0003 pt of rounding, so no tighter tolerance is meaningful.
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
POINTS = HERE / "Sensors-2017-PMC5580254-10.3390--s17081927-rss-calibration-plotted-dots.csv"
SEED = 5489
SKIP = 2039              # rand() draws consumed before the samples (0-based position of the first sample)
N = 1000                 # samples drawn
P1M, ALPHA, SIGMA2 = -56.0, 2.5, 10.0
XMAX, YMIN, YMAX = 20.0, -100.0, -30.0     # axis limits of Figure 4
TOL_PT = 0.001

# ---------------------------------------------------------------- MATLAB randn (ziggurat on MT19937)
R_TAIL = 3.6541528853610088        # start of the tail (Marsaglia & Tsang, 256 layers)


def _ziggurat_tables():
    M = 2.0 ** 52
    v = R_TAIL * math.exp(-R_TAIL ** 2 / 2) + math.sqrt(math.pi / 2) * math.erfc(R_TAIL / math.sqrt(2))
    w, k, f = [0.0] * 256, [0.0] * 256, [0.0] * 256
    x1 = R_TAIL
    w[255], f[255] = x1 / M, math.exp(-0.5 * x1 * x1)
    k[0], w[0], f[0] = int(x1 * f[255] / v * M), v / f[255] / M, 1.0
    for i in range(254, 0, -1):
        x = math.sqrt(-2 * math.log(v / x1 + f[i + 1]))
        k[i + 1], w[i], f[i] = int(x / x1 * M), x / M, math.exp(-0.5 * x * x)
        x1 = x
    k[1] = 0.0
    return w, k, f


def matlab_randn(n, first_word, seed=SEED, return_pos=False):
    """n draws of MATLAB's randn, starting at 32-bit word `first_word` of the Mersenne Twister stream.
    Per draw: two words a, b; layer = (b >> 24) + 1 mod 256; mantissa = ((a >> 3) << 24 | b & 0xFFFFFF)
    - 2**52 (53 bits, signed); accepted when below the layer's bound, else a wedge test with one 53-bit
    uniform (two words) or, in the base layer, the tail algorithm (two uniforms per try).
    With return_pos=True also returns the word position after the last draw."""
    w, k, f = _ziggurat_tables()
    raw = np.random.RandomState(seed).randint(0, 2 ** 32, size=first_word + int(n * 2.4) + 400, dtype=np.uint32)
    words = [int(x) for x in raw]
    pos = first_word

    def nxt():
        nonlocal pos
        pos += 1
        return words[pos - 1]

    def u53():
        a, b = nxt() >> 5, nxt() >> 6
        return (a * 67108864.0 + b) / 9007199254740992.0

    out = np.empty(n)
    for j in range(n):
        while True:
            a, b = nxt(), nxt()
            layer = ((b >> 24) + 1) & 255
            q = (((a >> 3) << 24) | (b & 0xFFFFFF)) - 2 ** 52
            x = q * w[layer]
            if abs(q) < k[layer]:
                break
            if layer == 0:                                   # tail
                while True:
                    xx, yy = -math.log(u53()) / R_TAIL, -math.log(u53())
                    if yy + yy >= xx * xx:
                        break
                x = (R_TAIL + xx) if q > 0 else -(R_TAIL + xx)
                break
            if f[layer] + u53() * (f[layer - 1] - f[layer]) < math.exp(-0.5 * x * x):
                break
        out[j] = x
    return (out, pos) if return_pos else out


def generate():
    """All 1000 samples: (stream position of its rand draw, randn index, distance, RSS)."""
    u = np.random.RandomState(SEED).random_sample(SKIP + N)        # MATLAB rand
    dist = XMAX * u[SKIP:]
    z = matlab_randn(N, first_word=2 * (SKIP + N))                 # randn(1000,1) right after
    rss = P1M - 10 * ALPHA * np.log10(dist) + math.sqrt(SIGMA2) * z
    return dist, rss


def axis_scale(axis):
    """Axis units per pt of page length, from the tick marks."""
    rows = [r for r in csv.DictReader(open(HERE / "axes.csv")) if r["axis"] == axis]
    b, _ = np.polyfit([float(r["tick_pt"]) for r in rows], [float(r["tick_label"]) for r in rows], 1)
    return abs(b)


def main():
    dist, rss = generate()
    drawn = (rss >= YMIN) & (rss <= YMAX)             # inside the axes
    k = np.flatnonzero(drawn)
    pts = list(csv.DictReader(open(POINTS, encoding="utf-8")))
    print(f"{N} samples generated, {len(k)} inside the axes (RSS from {YMIN:g} to {YMAX:g} dBm), "
          f"{len(pts)} dots in the PDF; samples above {YMAX:g} dBm: {', '.join(str(SKIP + i) for i in np.flatnonzero(rss > YMAX))}")
    if len(pts) != len(k):
        sys.exit("number of plotted dots differs from the number of generated samples inside the axes")
    tol_x, tol_y = TOL_PT * axis_scale("x"), TOL_PT * axis_scale("y")

    out, ok_x, ok_y, worst_x, worst_y = [], 0, 0, 0.0, 0.0
    for r, i in zip(pts, k):
        px, py = float(r["Distance (m)"]), float(r["RSS (dBm)"])
        dx, dy = px - dist[i], py - rss[i]
        ok_x += abs(dx) <= tol_x
        ok_y += abs(dy) <= tol_y
        worst_x, worst_y = max(worst_x, abs(dx)), max(worst_y, abs(dy))
        out.append({"sample": r["sample"], "rand_position": SKIP + int(i), "randn_index": int(i),
                    "x_pt": r["x_pt"], "y_pt": r["y_pt"],
                    "Distance (m)_published": r["Distance (m)"], "Distance (m)_generated": repr(float(dist[i])),
                    "Distance (m)_diff": "0" if dx == 0 else f"{dx:.2e}",
                    "RSS (dBm)_published": r["RSS (dBm)"], "RSS (dBm)_generated": repr(float(rss[i])),
                    "RSS (dBm)_diff": "0" if dy == 0 else f"{dy:.2e}"})
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(f"tolerance {TOL_PT} pt = {tol_x:.2e} m on the x axis, {tol_y:.2e} dBm on the y axis")
    print(f"largest |published - generated|: {worst_x:.2e} m, {worst_y:.2e} dBm")
    print(f"{ok_x + ok_y} of {2 * len(pts)} plotted values reproduced "
          f"({ok_x} of {len(pts)} distances, {ok_y} of {len(pts)} RSS values)")
    sys.exit(0 if ok_x == ok_y == len(pts) else 1)


if __name__ == "__main__":
    main()
