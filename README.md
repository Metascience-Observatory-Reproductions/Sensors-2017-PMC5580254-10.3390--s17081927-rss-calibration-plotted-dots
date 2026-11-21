# Reproducing data in "A Review of Pedestrian Indoor Positioning Systems for Mass Market Applications" with a random number generator

**Summary**

- All 994 samples plotted in Figure 4 ("Calibration of a propagation model", page 6 of the article PDF) are reproduced by MATLAB's default random stream (`rng('default')`, Mersenne Twister seed 5489): both the distance (1 rand draw each) and the RSS (the model plus a `randn` draw each), 1,988 of 1,988 plotted values.
- Recipe: `d = 20*rand`, `RSS = -56 - 25*log10(d) + sqrt(10)*randn`, drawn as 1,000 consecutive samples after 2,039 earlier rand draws; the 6 samples whose RSS lies above the axis top (-30 dBm) are not drawn.
- The article is a review and says of the figure: "Figure 4 shows the calibration process with the collected samples and the computed log-distance path loss model." It does not say the samples were simulated (Figure 6, by contrast, is captioned "Simulated distribution of RSS in an indoor scenario").
- The plotted "Model" curve is the same `-56 - 25*log10(d)` (P1m = -56 dBm, path loss exponent 2.5) that the generated samples scatter around.

## Paper

Alejandro Correa, Marc Barcelo, Antoni Morell, Jose Lopez Vicario, "A Review of Pedestrian Indoor Positioning Systems for Mass Market Applications", *Sensors* 17(8), 1927 (2017). DOI: [10.3390/s17081927](https://doi.org/10.3390/s17081927). Europe PMC: [PMC5580254](https://europepmc.org/article/PMC/PMC5580254).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

Figure 4 is a scatter plot of "RSS samples" (dBm, y axis) against "Distance (m)" (0 to 20 m, x axis) with a red "Model" curve. It is a vector graphic in the article PDF: each sample is a filled circle 0.9 pt wide. `extract_figure_points.py` reads the 994 circles (one further circle is the legend key) and converts their page positions to axis units with the tick marks; the result is `Sensors-2017-PMC5580254-10.3390--s17081927-rss-calibration-plotted-dots.csv`. The values carry about 0.0003 pt of rounding in the PDF, so the comparison tolerance is 0.001 pt (1.0e-4 m, 4.4e-4 dBm).

What the paper says (section 2.1.3, RSS): "Note that in order to obtain the parameters of the model, i.e., P1m and α, a small calibration campaign is done at each scenario. The calibration process consists in the collection of the RSS in predefined positions with known distance to anchors and the computation of the model parameters, which is usually done using regression methods. Figure 4 shows the calibration process with the collected samples and the computed log-distance path loss model." The caption is "Calibration of a propagation model." The article has no Methods or data availability section and cites no source for the figure.

## Finding

The program below (MATLAB; it also runs in GNU Octave, whose own `randn` is a different algorithm, so there the count printed differs; `replay.m` rebuilds MATLAB's `randn` for Octave):

```matlab
rng('default');                 % Mersenne Twister, seed 5489
rand(2039, 1);                  % 2039 draws are consumed before the samples
d = 20 * rand(1000, 1);         % Distance (m)
z = randn(1000, 1);
rss = -56 - 25 * log10(d) + sqrt(10) * z;   % RSS (dBm): P1m = -56, alpha = 2.5, variance 10
inside = rss >= -100 & rss <= -30;          % the axis limits of Figure 4
d = d(inside);
rss = rss(inside);
printf('%d samples inside the axes\n', numel(d));
```

- Distance: `20 * rand`, 1,000 consecutive `rand` doubles at stream positions 2039-3038 (0-based). The 994 plotted dots, in the order the PDF draws them, are 994 of these in order.
- RSS: the log-distance model with P1m = -56 dBm, exponent 2.5 and Gaussian noise of variance 10 (sd = sqrt(10)), noise from `randn(1000,1)` called right after the `rand` calls. Sample *i* uses the *i*-th `randn` draw whether or not it is plotted.
- Not drawn: the samples with RSS above -30 dBm (stream positions 2368, 2512, 2513, 2759, 2873, 2889; distances 0.013-0.087 m, generated RSS -6.9 to -26.1 dBm). No generated sample falls below -100 dBm. The red model curve starts at the axis top for the same reason (d = 0.091 m).
- Derived values: none; the plotted RSS values use the unrounded draws.
- The paper does not say the samples were simulated.

Run `python replay.py`; it ends with:
`1988 of 1988 plotted values reproduced (994 of 994 distances, 994 of 994 RSS values)`.
`octave --no-gui --quiet replay.m` ends with
`1988 of 1988 plotted values reproduced in MATLAB/Octave (994 of 994 distances, 994 of 994 RSS values)`.

## Published vs generated values

Published = the dot as read from the PDF, in axis units; generated = the program above. First and last five of 994 rows; the rest is in `compare.csv` (exact generated values and differences). Largest |published - generated|: 3.4e-05 m and 1.5e-04 dBm.

<table>
<tr><th rowspan="2">sample</th><th rowspan="2">rand draw</th><th colspan="2">Distance (m)</th><th colspan="2">RSS (dBm)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>2039</td><td>16.598</td><td>16.598</td><td>-87.08</td><td>-87.08</td></tr>
<tr><td>2</td><td>2040</td><td>5.809</td><td>5.809</td><td>-74.97</td><td>-74.97</td></tr>
<tr><td>3</td><td>2041</td><td>8.051</td><td>8.051</td><td>-77.50</td><td>-77.50</td></tr>
<tr><td>4</td><td>2042</td><td>17.241</td><td>17.241</td><td>-84.21</td><td>-84.21</td></tr>
<tr><td>5</td><td>2043</td><td>12.295</td><td>12.295</td><td>-85.80</td><td>-85.80</td></tr>
<tr><td colspan="6">&hellip; 984 more rows in compare.csv</td></tr>
<tr><td>990</td><td>3034</td><td>12.202</td><td>12.202</td><td>-88.39</td><td>-88.39</td></tr>
<tr><td>991</td><td>3035</td><td>4.072</td><td>4.072</td><td>-69.09</td><td>-69.09</td></tr>
<tr><td>992</td><td>3036</td><td>10.398</td><td>10.398</td><td>-80.99</td><td>-80.99</td></tr>
<tr><td>993</td><td>3037</td><td>1.076</td><td>1.076</td><td>-56.92</td><td>-56.92</td></tr>
<tr><td>994</td><td>3038</td><td>17.244</td><td>17.244</td><td>-89.11</td><td>-89.11</td></tr>
</table>


## Figure overlays

Red ring: published point the generator reproduces; black `+`: the generated value (placed at its generated distance and RSS); grey ring: published point not reproduced (none).

![Figure 4: 994 of 994 points reproduced](overlays/figure_4_overlay.png)

Figure 4 of Correa et al. 2017 (CC BY 4.0), with markers added.

## Supporting observations (`python checks.py`)

1. Page 6 holds 995 filled 0.9-pt circles (994 samples and the legend key); no other page of the PDF has any. The PDF draws the dots in stream order.
2. In-order comparison of the distances: 994 of 994 match seed 5489 at position 2039; 0 of 994 match for positions -1, +1, +10 or for seeds 0, 1, 42, 2024.
3. The plotted RSS minus the model, divided by sqrt(10), has mean 0.026 and sd 0.989 and correlates 1.000000 with `randn(1000,1)` (largest difference 3.3e-04); started one draw later the correlation is -0.028. A least-squares fit of the dots recovers P1m = -56.0000, alpha = 2.50000 and noise sd 3.162279 (sqrt(10) = 3.162278).
4. The red "Model" polyline read from the PDF stays within 0.039 dBm of `-56 - 25*log10(d)` (it is straight between its 34 vertices).

## Technical notes

`rand` is NumPy's `random_sample` on `RandomState(5489)` (two 32-bit words per double, identical to MATLAB's). MATLAB's `randn` is a 256-layer ziggurat on the same words (two words per attempt, extra words for wedge and tail tests); `replay.py` rebuilds it and starts it at word 6078, the word after the last `rand` draw. In Octave the same state is loaded from `mt19937_seed5489_state.txt`.

The automatically generated kit below (`rngdetect_replay_kit/`) works on the x position of the dots in page points and reports "0 of 986 claimed values reproduced (986 more within the screen's fit tolerance)". That count comes from its 1e-8 pt tolerance, finer than the 0.0003 pt rounding of the coordinates in the PDF; its 6 blocks are the 994 dots split at the 6 undrawn samples (8 values held at a bound are left out of its claim). Here the tolerance is 0.001 pt and the same dots reproduce, in axis units, as shown above.

## Not explained

- The first 2,039 draws of the stream are not identified. `checks.py` item 6 notes that `randn(1000,1)` plus `rand(1020,1)`, or `randn(1020,1)` plus `rand(1000,1)`, would consume exactly 4,078 words; these are arithmetic fits only and nothing in the paper says what was drawn.
- Figure 6 ("Simulated distribution of RSS in an indoor scenario") is a raster image and was not tested.
- Why the samples are described as "collected samples" while equal to generator output is not known; a generic illustration in a review article is one possible explanation.

## Open checks

- `replay.py` and Octave rebuild MATLAB's `randn`; the rebuild has not been run against MATLAB itself for this paper (it matched a MATLAB export in an earlier reproduction).
- An earlier version of the figure (the first author's thesis or a conference paper) was not searched for.
- Whether the authors' own text elsewhere states the data were simulated.

## Status

- Found with `rngdetect` version 0.1.0 (PMC PDF vector-figure screen, 2026-11-21).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC5580254.1/PMC5580254.1.pdf [page 6], x 'p6-fam0' | `np.random.seed(5489)`, then `206.73895589537287 + 200.7001712937555 * np.random.random_sample(2368)` | `rng('default')`, then `206.73895589537287 + 200.7001712937555 * rand(2368, 1)` | 2039–2367 | 0 of 327 |
| F1B2 | https://pmc-oa-opendata.s3.amazonaws.com/PMC5580254.1/PMC5580254.1.pdf [page 6], x 'p6-fam0' | `np.random.seed(5489)`, then `206.73902358171947 + 200.699998170131 * np.random.random_sample(2759)` | `rng('default')`, then `206.73902358171947 + 200.699998170131 * rand(2759, 1)` | 2514–2758 | 0 of 244 |
| F1B3 | https://pmc-oa-opendata.s3.amazonaws.com/PMC5580254.1/PMC5580254.1.pdf [page 6], x 'p6-fam0' | `np.random.seed(5489)`, then `206.7389596772188 + 200.69993880544183 * np.random.random_sample(3039)` | `rng('default')`, then `206.7389596772188 + 200.69993880544183 * rand(3039, 1)` | 2890–3038 | 0 of 147 |
| F1B4 | https://pmc-oa-opendata.s3.amazonaws.com/PMC5580254.1/PMC5580254.1.pdf [page 6], x 'p6-fam0' | `np.random.seed(5489)`, then `206.73897481079797 + 200.7001988575646 * np.random.random_sample(2512)` | `rng('default')`, then `206.73897481079797 + 200.7001988575646 * rand(2512, 1)` | 2369–2511 | 0 of 142 |
| F1B5 | https://pmc-oa-opendata.s3.amazonaws.com/PMC5580254.1/PMC5580254.1.pdf [page 6], x 'p6-fam0' | `np.random.seed(5489)`, then `206.73900421592234 + 200.69987565018377 * np.random.random_sample(2873)` | `rng('default')`, then `206.73900421592234 + 200.69987565018377 * rand(2873, 1)` | 2760–2872 | 0 of 112 |
| F1B6 | https://pmc-oa-opendata.s3.amazonaws.com/PMC5580254.1/PMC5580254.1.pdf [page 6], x 'p6-fam0' | `np.random.seed(5489)`, then `206.73907771202397 + 200.69973369146885 * np.random.random_sample(2889)` | `rng('default')`, then `206.73907771202397 + 200.69973369146885 * rand(2889, 1)` | 2874–2888 | 0 of 14 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `Sensors-2017-PMC5580254-10.3390--s17081927-rss-calibration-plotted-dots.csv` | the 994 plotted samples read from the PDF (page coordinates and axis units) |
| `axes.csv` | tick marks used to convert page coordinates to axis units |
| `extract_figure_points.py` | reads the dots and ticks from `sources/10.3390--s17081927.pdf` |
| `replay.py`, `compare.csv` | NumPy replay; published, exact generated value and difference for every dot |
| `replay.m`, `zig_randn_from_state.m`, `mt19937_seed5489_state.txt` | MATLAB / Octave replay |
| `checks.py` | the supporting observations |
| `make_overlays.py`, `overlays/figure_4_overlay.png` | the overlay figure |
| `readme_tables.py` | builds the table above from `compare.csv` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
python make_overlays.py
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Acknowledgments). "This work is supported by the Spanish Government under Project TEC2014-53656-R."
