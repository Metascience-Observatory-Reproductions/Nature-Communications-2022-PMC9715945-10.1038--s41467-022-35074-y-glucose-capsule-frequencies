# Reproducing data in "A self-powered ingestible wireless biosensing system for real-time in situ monitoring of gastrointestinal tract metabolites" with a random number generator

**Summary**

- 4,974 of the 11,402 frequency values in Fig. 4b, 4c and 4d of the source data (the in situ pig recordings) are reproduced exactly by MATLAB's default stream (`rng('default')`, seed 5489, `rand`), in 26 blocks of the form `frequency = round(A + B·u)/G`.
- A further 4,961 "IGL (mM)" cells in the same rows equal a fixed linear calibration of the printed frequency. The blocks are the flat, noisy stretches of the curves; the 6,428 frequency cells of the rising and falling stretches are not reproduced.
- The paper presents these columns as device recordings from a porcine model ("Data obtained from the device was recorded every 5 s") and says nothing about simulated or generated values.
- First blocks end at the 30-min dose. Smooth curves with 3–40 times less noise join the blocks' band edges; some blocks copy or overwrite others.
- Fig. 4c and 4d in the PDF plot these values point for point. Fig. 4b plots another version: the same plateaus, but shorter rises and the b-iii final plateau 2 kHz higher; the sheet's IGL offset shifts by 2 to keep IGL the same.

## Paper

Ernesto De la Paz, Nikhil Harsha Maganti, Alexander Trifonov, Itthipon Jeerapan, Kuldeep Mahato, Lu Yin, Thitaporn Sonsa-ard, Nicolas Ma, Won Jung, Ryan Burns, Amir Zarrinpar, Joseph Wang and Patrick P. Mercier, "A self-powered ingestible wireless biosensing system for real-time in situ monitoring of gastrointestinal tract metabolites", *Nature Communications* 13, article 7405 (2022). DOI: [10.1038/s41467-022-35074-y](https://doi.org/10.1038/s41467-022-35074-y). Europe PMC: [PMC9715945](https://europepmc.org/article/PMC/PMC9715945).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

Source-data workbook `41467_2022_35074_MOESM3_ESM.xlsx`, sheets "Fig. 4b" to "Fig. 4d" and Supplementary Figs. 10–14 (the same frequency columns). `Nature-Communications-2022-PMC9715945-10.1038--s41467-022-35074-y-glucose-capsule-frequencies.csv` transcribes them.

- Fig. 4 caption: "Capsule in situ performance in a porcine model." Panel b: "IGL and BGL monitoring after delivering a 360 mL of 60 mM glucose saline dosage (t = 30 min) in 3 independent in situ experiments (i–iii)."
- Methods: "Data obtained from the device was recorded every 5 s."
- Data availability: "All data generated that supports the findings of this study are available in the source data file provided with the manuscript."
- The word "simulate" is used only for the set-up ("fed with saline solutions with glucose to simulate food consumption").

## Finding

All 26 blocks, in the order of the draws they use (MATLAB indices, from 1):

```matlab
rng('default');                                         % Mersenne Twister, seed 5489
u = rand(15000, 1);                                     % one stream; blocks below in order of draw, indexed by sheet row
b2(3:363)       = round(67000 + 3000*u(1:361))/937.7;          % Fig. 4b, "b-ii Freq (KHz)"
d(1181:1496)    = round(10113200 + 200000*u(385:700))/93800;   % Fig. 4d, "Freq (kHz)"
d(2:362)        = round(7000000 + 200000*u(541:901))/93800;    % Fig. 4d, "Freq (kHz)"
d(3598:3779)    = round(7000000 + 200000*u(716:897))/93800;    % Fig. 4d, "Freq (kHz)"
b2(1302:1401)   = round(102000 + 2000*u(721:820))/937.7;       % Fig. 4b, "b-ii Freq (KHz)"
c(2:361)        = round(7000000 + 200000*u(721:1080))/98000;   % Fig. 4c, "Frequency (kHz)"
d(3854:3872)    = round(7000000 + 200000*u(861:879))/93800;    % Fig. 4d, "Freq (kHz)"
d(3780:3816)    = round(7000000 + 200000*u(861:897))/93800;    % Fig. 4d, "Freq (kHz)"
d(3817:3853)    = round(7000000 + 200000*u(861:897))/93800;    % Fig. 4d, "Freq (kHz)"
d(3873:3909)    = round(7000000 + 200000*u(861:897))/93800;    % Fig. 4d, "Freq (kHz)"
d(3925:3961)    = round(7000000 + 200000*u(861:897))/93800;    % Fig. 4d, "Freq (kHz)"
d(3910:3921)    = round(7000000 + 200000*u(886:897))/93800;    % Fig. 4d, "Freq (kHz)"
d(3922:3924)    = round(7000000 + 200000*u(892:894))/93800;    % Fig. 4d, "Freq (kHz)"
d(3962)         = round(7000000 + 200000*u(896))/93800;        % Fig. 4d, "Freq (kHz)"
b3(979:1384)    = round(10400000 + 200000*u(1081:1486))/97500; % Fig. 4b, "b-iii Freq (KHz)"
c(1112:1801)    = round(8200000 + 200000*u(1931:2620))/98000;  % Fig. 4c, "Frequency (kHz)"
b3(3:363)       = round(7200000 + 200000*u(2161:2521))/97500;  % Fig. 4b, "b-iii Freq (KHz)"
c(2452:3241)    = round(9600000 + 200000*u(3271:4060))/98000;  % Fig. 4c, "Frequency (kHz)"
b1(1134:1322)   = round(102000 - 2000*u(9850:10038))/896;      % Fig. 4b, "b-i Freq (KHz)"
b1(1323:1330)   = round(104000 - 4000*u(10971:10978))/896;     % Fig. 4b, "b-i Freq (KHz)"
b1(1381:1422)   = round(104000 - 4000*u(11029:11070))/896;     % Fig. 4b, "b-i Freq (KHz)"
b2(1087:1211)   = round(104000 - 2000*u(12899:13023))/937.7;   % Fig. 4b, "b-ii Freq (KHz)"
b2(1260:1301)   = round(104000 - 2000*u(12905:12946))/937.7;   % Fig. 4b, "b-ii Freq (KHz)"
b2(1212:1259)   = round(104000 - 2000*u(13140:13187))/937.7;   % Fig. 4b, "b-ii Freq (KHz)"
b1(3:362)       = round(70000 - 4000*u(14159:14518))/896;      % Fig. 4b, "b-i Freq (KHz)"
b1(1331:1380)   = round(100000 + 2000*u(14928:14977))/896;     % Fig. 4b, "b-i Freq (KHz)"
r5 = @(x) round(x*1e5)/1e5;                             % frequency as printed, 5 decimals
igl1 = (r5(b1) - 69.97)/1.96;                           % Fig. 4b, "b-i IGL (mM)"
igl2 = (r5(b2) - 69.97)/1.96;                           % Fig. 4b, "b-ii IGL (mM)"
igl3 = (r5(b3) - 69.97)/1.96;                           % Fig. 4b, "b-iii IGL (mM)", rows up to 980
igl3(981:end) = (r5(b3(981:end)) - 67.97)/1.96;         % Fig. 4b, "b-iii IGL (mM)", rows from 981
iglc = (r5(c) - 74.645)/1.952;                          % Fig. 4c, "IGL (mM)"
igld = (r5(d) - 74.64)/1.952;                           % Fig. 4d, "IGL (mM)"
```

Note there are overlapping regions of the `rand(15000, 1)` sequence that are used more than once.

- **Blocks.** 26 blocks cover 4,974 frequency cells (table below). Draws are consecutive within a block; rounding is half-up.
- **Distribution.** Each block is uniform over `B/G` kHz (2.04 in Fig. 4c), with sd near width/√12 and no autocorrelation (observation 5).
- **Counts.** The frequency is an integer count over a constant: G = 896 (Fig. 4b b-i), 937.7 (b-ii), 97,500 (b-iii), 98,000 (Fig. 4c) and 93,800 (Fig. 4d). In Fig. 4b b-i and b-ii every printed value, including those in the unreproduced stretches, is a multiple of 1/G (observation 3).
- **Stream positions.** Draws 0 to 14,976 of one stream, in no fixed order, some reused.
- **Derived column.** "IGL (mM)" = (printed frequency − f0)/k, with f0 = 69.97 and k = 1.96 (Fig. 4b), and f0 = 74.645 (Fig. 4c) or 74.64 (Fig. 4d) with k = 1.952. It uses the **rounded** frequency (4,961 cells equal; 4,320 with the unrounded one, observation 10).

Run `python replay.py`; it writes `compare.csv` and ends with:

```
9935 of 9935 claimed cells reproduced exactly (4974 frequency cells in 26 blocks, 4961 derived IGL cells; 13 further IGL cells in the same rows are not claimed).
```


## Published vs generated values

First and last row of each block, generated values rounded as printed (all rows are in `compare.csv`).

<table>
<tr><th rowspan="2">block</th><th rowspan="2">sheet: frequency column</th><th rowspan="2">rows</th><th colspan="2">first row, frequency (kHz)</th><th colspan="2">last row, frequency (kHz)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>S01</td><td>4b: b-i Freq (KHz)</td><td>3–362</td><td>74.07143</td><td>74.07143</td><td>76.95089</td><td>76.95089</td></tr>
<tr><td>S02</td><td>4b: b-i Freq (KHz)</td><td>1134–1322</td><td>113.58929</td><td>113.58929</td><td>112.41964</td><td>112.41964</td></tr>
<tr><td>S03</td><td>4b: b-i Freq (KHz)</td><td>1331–1380</td><td>113</td><td>113</td><td>112.86272</td><td>112.86272</td></tr>
<tr><td>S04</td><td>4b: b-i Freq (KHz)</td><td>1381–1422</td><td>113.26116</td><td>113.26116</td><td>114.8817</td><td>114.8817</td></tr>
<tr><td>S05</td><td>4b: b-ii Freq (KHz)</td><td>3–363</td><td>74.0578</td><td>74.0578</td><td>71.55593</td><td>71.55593</td></tr>
<tr><td>S06</td><td>4b: b-ii Freq (KHz)</td><td>1087–1211</td><td>110.88514</td><td>110.88514</td><td>109.32388</td><td>109.32388</td></tr>
<tr><td>S07</td><td>4b: b-ii Freq (KHz)</td><td>1212–1259</td><td>110.41591</td><td>110.41591</td><td>110.05226</td><td>110.05226</td></tr>
<tr><td>S08</td><td>4b: b-ii Freq (KHz)</td><td>1260–1301</td><td>109.40599</td><td>109.40599</td><td>109.56809</td><td>109.56809</td></tr>
<tr><td>S09</td><td>4b: b-ii Freq (KHz)</td><td>1302–1401</td><td>109.15645</td><td>109.15645</td><td>110.05226</td><td>110.05226</td></tr>
<tr><td>S10</td><td>4b: b-iii Freq (KHz)</td><td>3–363</td><td>74.06778</td><td>74.06778</td><td>75.74599</td><td>75.74599</td></tr>
<tr><td>S11</td><td>4b: b-iii Freq (KHz)</td><td>979–1384</td><td>107.51096</td><td>107.51096</td><td>107.80284</td><td>107.80284</td></tr>
<tr><td>S12</td><td>4c: Frequency (kHz)</td><td>2–361</td><td>71.79207</td><td>71.79207</td><td>72.50581</td><td>72.50581</td></tr>
<tr><td>S13</td><td>4c: Frequency (kHz)</td><td>1112–1801</td><td>83.96716</td><td>83.96716</td><td>85.33874</td><td>85.33874</td></tr>
<tr><td>S14</td><td>4c: Frequency (kHz)</td><td>2452–3241</td><td>98.54377</td><td>98.54377</td><td>99.85872</td><td>99.85872</td></tr>
<tr><td>S15</td><td>4d: Freq (kHz)</td><td>2–362</td><td>75.36826</td><td>75.36826</td><td>76.73334</td><td>76.73334</td></tr>
<tr><td>S16</td><td>4d: Freq (kHz)</td><td>1181–1496</td><td>109.57436</td><td>109.57436</td><td>109.61238</td><td>109.61238</td></tr>
<tr><td>S17</td><td>4d: Freq (kHz)</td><td>3598–3779</td><td>75.51071</td><td>75.51071</td><td>75.81618</td><td>75.81618</td></tr>
<tr><td>S18</td><td>4d: Freq (kHz)</td><td>3780–3816</td><td>76.06246</td><td>76.06246</td><td>75.81618</td><td>75.81618</td></tr>
<tr><td>S19</td><td>4d: Freq (kHz)</td><td>3817–3853</td><td>76.06246</td><td>76.06246</td><td>75.81618</td><td>75.81618</td></tr>
<tr><td>S20</td><td>4d: Freq (kHz)</td><td>3854–3872</td><td>76.06246</td><td>76.06246</td><td>74.89659</td><td>74.89659</td></tr>
<tr><td>S21</td><td>4d: Freq (kHz)</td><td>3873–3909</td><td>76.06246</td><td>76.06246</td><td>75.81618</td><td>75.81618</td></tr>
<tr><td>S22</td><td>4d: Freq (kHz)</td><td>3910–3921</td><td>75.30156</td><td>75.30156</td><td>75.81618</td><td>75.81618</td></tr>
<tr><td>S23</td><td>4d: Freq (kHz)</td><td>3922–3924</td><td>75.02012</td><td>75.02012</td><td>74.79178</td><td>74.79178</td></tr>
<tr><td>S24</td><td>4d: Freq (kHz)</td><td>3925–3961</td><td>76.06246</td><td>76.06246</td><td>75.81618</td><td>75.81618</td></tr>
<tr><td>S25</td><td>4d: Freq (kHz)</td><td>3962–3962</td><td>76.13372</td><td>76.13372</td><td>76.13372</td><td>76.13372</td></tr>
<tr><td>S26</td><td>4b: b-i Freq (KHz)</td><td>1323–1330</td><td>116.04018</td><td>116.04018</td><td>112.60268</td><td>112.60268</td></tr>
</table>

## How the blocks were placed (`python block_structure.py`)

- **Noise.** Point-to-point noise is 0.56–1.08 kHz inside blocks and 0.01–0.20 kHz between them. The paper credits the gut: "significantly less noise during the raising and lowering steps".
- **Edges in time.** First blocks end at 30 min, the first dose; the Fig. 4c middle block at 150.00 min, the second dose; the Fig. 4d plateau at 124.5 min (saline at 120 min). Other plateaus start at times the text does not name.
- **Edges in value.** A block fills the band A/G to (A+B)/G, A round. In Fig. 4c each curve leaves the top of one band and ends at the bottom of the next within 0.002–0.020 kHz at all four edges, though A moves bands in about 1 kHz steps (Fig. 4d: 0.08 and 0.18 at two edges, 3–5 at two; Fig. 4b: 0.1–4.1).
- **Fig. 4d curves.** The rise ends with 24 cells repeating an earlier stretch plus 2.00000 kHz, then 99.0, 99.2, … 103.0 (one 101.4 for 102.4), then jumps 6.6 kHz to S16. The fall ends in 8-cell pieces repeated every 28 rows.
- **Copies.** S17 is S15's rows 177–358; S18–S25 repeat its rows 322–358; S08 is S06's rows 1093–1134.
- **Overwrite.** S26 and S04 share A, B and row-to-draw offset: one 100-row block (rows 1323–1422) with S03 pasted over its middle.
- **Draws.** The blocks use 10 separate stretches of the stream. S11 continues S12's draws; S10 lies inside S13; S13 and S14 share one offset (draw = row + 818).

## Figure 4 compared with the source data

`make_overlays.py` reads Fig. 4's vector points on the figure's ticks and pairs them in order with sheet rows.

| panel | plotted points | sheet rows | equal to a sheet value (±0.05 kHz) |
|---|---|---|---|
| 4c | 2,687 | 3,240 | 2,668 (99%) |
| 4d | 2,035 | 3,961 | 1,791 (88%) |
| 4b-i, ii, iii | 1,311; 1,310; 1,362 | 1,420; 1,399; 1,382 | 59%, 51%, 35% |

- **Fig. 4c and 4d plot these values**, plateaus included; Fig. 4d's 100–120 min plateau sits 0.08 kHz high.
- **Fig. 4b plots another version.** Both plateaus match point for point; the final one comes 132, 133 and 80 points earlier (3–5 min on the figure's axis).
- **b-iii level.** Its final plateau is drawn about 2 kHz above the sheet (means 109.82 and 107.75 kHz). At row 981 the sheet's IGL offset f0 drops by 2.00, from 69.97 to 67.97, so IGL is the same: 20.33 mM (figure) and 20.29 mM (sheet). b-ii's is 0.25 kHz lower.
- **Time.** Fig. 4b starts at 1.7–2.7 min, points 4.65–4.68 s apart.
- **IGL axes** do not follow the calibration: Fig. 4d's (2.27 kHz/mM, stated 1.952) reads about 15 mM on the plateau; the IGL column has 17.0–18.1, the text "approximately to 16 mM".

## Figure overlays

Top: the panel as published. Bottom: the same panel with the source-data frequency column drawn in blue on the figure's own ticks.

![Fig. 4b: published, and with the source data drawn on top](overlays/figure_4b_overlay.png)
Fig. 4 of De la Paz et al. 2022 (CC BY 4.0), with the source-data values drawn on top.

![Fig. 4b: published curves and source data by point number](overlays/figure_4b_points.png)
Fig. 4b by point number. Top: published curve (black, plotted points in drawing order) and sheet (red, by row); grey: the final plateau. Bottom: 60 points of the final plateau, with the sheet rows shifted by the row offset (and, for b-iii, raised by 1.85 kHz in blue).

![Fig. 4c: published, and with the source data drawn on top](overlays/figure_4c_overlay.png)
Fig. 4 of De la Paz et al. 2022 (CC BY 4.0), with the source-data values drawn on top.

![Fig. 4d: published, and with the source data drawn on top](overlays/figure_4d_overlay.png)
Fig. 4 of De la Paz et al. 2022 (CC BY 4.0), with the source-data values drawn on top.

![Fig. 4c and 4d: published minus source data for every plotted point](overlays/figure_4cd_residuals.png)
Fig. 4c and 4d: published value minus the paired source-data value for each plotted point.

![Each series with its generated blocks in colour](overlays/block_map.png)
Each Fig. 4 frequency series of the source data: generated blocks in colour, the rows between them in black (`block_structure.py`).

## Supporting observations (`python checks.py`)

1. All five series have a 5 s step, matching "recorded every 5 s".
2. IGL is a fixed line of the printed frequency in all but 0–8 rows per series; in Fig. 4b b-iii f0 is 69.97 for rows 3–980 and 67.97 for rows 981–1380.
3. Fig. 4b b-i: 1,420 of 1,420 values lie within 0.005 counts of a multiple of 1/896 kHz; b-ii: 1,399 of 1,399 for 1/937.7 kHz (chance about 1%).
4. Reproduced blocks hold 4,974 of 11,402 frequency cells; each block's rows and times, and the runs between blocks, are listed.
5. Block sd is within 4% of width/√12 in blocks of 100 or more cells; lag-1 autocorrelations are −0.13 to +0.09 in blocks of 40 or more cells (+0.33 in the repeated Fig. 4d cycle).
6. Fig. 4d rows 3817–3853 equal rows 3780–3816 cell for cell (37 of 37); rows 3780–3962 hold 37 distinct values in 183 rows.
7. Supplementary Figs. 10–14, column B, equal the Fig. 4 frequency columns cell for cell (1,420, 1,399, 1,382, 3,240, 3,961 values).
8. Fig. 4c plateau means are 5.16 and 12.49 mM (text: "plateaued at 6 mM", "to 12 mM"); Fig. 4b after 90 min, 20.3–21.7 mM (text: "a plateau of 20–22 mM"). Fig. 4c has 520 negative IGL values.
9. All 4,241 cells of Fig. 4b–d that the automatic kit lists lie inside the blocks of `replay.py`.
10. IGL from the unrounded generated frequency equals the printed IGL in 4,320 of 4,974 cells; from the printed frequency, 4,961.
11. The IGL cells that differ from the calibration are listed.

## Not explained

- **Rising and falling stretches.** 6,428 frequency cells in 7 runs (observation 4), almost monotone, not reproduced by the recipe above. `rngdetect screen` (ordered, sorted, trend; no deep search) on the 13 runs of 8 or more cells (before S26 was found) found no hit (`screen/`).
- **Thirteen IGL cells inside blocks.** Fig. 4b b-ii S1203 (20.71 printed to two decimals; the same two-decimal pattern appears at S483 and S963, rows not in a block) and S1397–S1401; Fig. 4b b-iii U1381–U1384; Fig. 4c C1315, Fig. 4d C1272 and C1363 (1e-5 away).
- **Offset in b-iii.** Why f0 drops by 2 at row 981; it cancels the sheet's 2 kHz lower plateau (Fig. 4 section).
- **Filtered columns** (high-pass in Supplementary Figs. 10–14, low-pass in Supplementary Fig. 15) were not tested.
- Blood-glucose columns (7 to 17 values each): no screen finding.
- A, B and G were fitted; the evidence is that they are round and every cell of every block fits.

## Open checks

- Whether raw recordings or earlier versions of Fig. 4 exist (not searched).
- Whether the curves between blocks are recordings or constructed; Fig. 4d's holds copied and typed stretches.
- Which Fig. 4b version, figure or sheet, came from the device.

## Technical notes

- MATLAB's `rand` doubles equal `numpy.random.RandomState(5489).random_sample()`; Octave loads that state from `mt19937_seed5489_state.txt`. N is `floor(A + B·u + 0.5)`.
- A plain line `a + b·u` fits the Fig. 4c and 4d blocks only to about 1e-5; the integer count fits exactly.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-14).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match; it does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper
presents as data or results exactly from a standard random-number generator with a
well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
authors probably used that language), so you do not need to trust any detection tool: run
them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and
this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
cell it reports as reproduced equals the published value, and any published cell that does
not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's
output. It does not show how they got there. There can be innocent explanations, such as a
placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
anonymisation. The sections above state what the paper says about the values and what is
still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2022_35074_MOESM3_ESM.xlsx [Fig. 4b], column 'Freq (KHz)' | `np.random.seed(5489)`, then `71.4514212146231 + 3.1993223751379913 * np.random.random_sample(361)` | `rng('default')`, then `71.4514212146231 + 3.1993223751379913 * rand(361, 1)` | 0–360 | 7 of 359 |
| F1B2 | 41467_2022_35074_MOESM3_ESM.xlsx [Fig. 4b], column 'b-iii' | `np.random.seed(5489)`, then `73.84615331793574 + 2.0512822308500014 * np.random.random_sample(2521)` | `rng('default')`, then `73.84615331793574 + 2.0512822308500014 * rand(2521, 1)` | 2160–2520 | 268 of 360 |
| F1B3 | 41467_2022_35074_MOESM3_ESM.xlsx [Fig. 4b], column 'b-ii' | `np.random.seed(5489)`, then `0.7558263172828732 + 1.632305955506944 * np.random.random_sample(361)` | `rng('default')`, then `0.7558263172828732 + 1.632305955506944 * rand(361, 1)` | 0–360 | 14 of 359 |
| F1B4 | 41467_2022_35074_MOESM3_ESM.xlsx [Fig. 4b], column 'Freq (KHz)' | `np.random.seed(5489)`, then `78.12499274963986 + -4.464267121762153 * np.random.random_sample(14518)` | `rng('default')`, then `78.12499274963986 + -4.464267121762153 * rand(14518, 1)` | 14158–14517 | 8 of 359 |
| F1B5 | 41467_2022_35074_MOESM3_ESM.xlsx [Fig. 4b], column 'b-i' | `np.random.seed(5489)`, then `4.160710045673132 + -2.2776830794245546 * np.random.random_sample(14518)` | `rng('default')`, then `4.160710045673132 + -2.2776830794245546 * rand(14518, 1)` | 14158–14517 | 12 of 359 |
| F2B1 | 41467_2022_35074_MOESM3_ESM.xlsx [Fig. 4c], column 'Frequency (kHz)' | `np.random.seed(5489)`, then `71.42857043371372 + 2.0408171279338223 * np.random.random_sample(1080)` | `rng('default')`, then `71.42857043371372 + 2.0408171279338223 * rand(1080, 1)` | 720–1079 | 272 of 360 |
| F2B2 | 41467_2022_35074_MOESM3_ESM.xlsx [Fig. 4c], column 'IGL (mM)' | `np.random.seed(5489)`, then `-1.6477591232808784 + 1.0454966544640716 * np.random.random_sample(1080)` | `rng('default')`, then `-1.6477591232808784 + 1.0454966544640716 * rand(1080, 1)` | 720–1079 | 287 of 360 |
| F3B1 | 41467_2022_35074_MOESM3_ESM.xlsx [Fig. 4d], column 'Freq (kHz)' | `np.random.seed(5489)`, then `74.62686599761544 + 2.1321957045623923 * np.random.random_sample(901)` | `rng('default')`, then `74.62686599761544 + 2.1321957045623923 * rand(901, 1)` | 540–900 | 256 of 360 |
| F3B2 | 41467_2022_35074_MOESM3_ESM.xlsx [Fig. 4d], column 'IGL (mM)' | `np.random.seed(5489)`, then `-0.006729582691601502 + 1.092314964566179 * np.random.random_sample(901)` | `rng('default')`, then `-0.006729582691601502 + 1.092314964566179 * rand(901, 1)` | 540–900 | 301 of 361 |
| F3B3 | 41467_2022_35074_MOESM3_ESM.xlsx [Fig. 4d], column 'Freq (kHz)' | `np.random.seed(5489)`, then `107.81663053804476 + 2.132196764476517 * np.random.random_sample(700)` | `rng('default')`, then `107.81663053804476 + 2.132196764476517 * rand(700, 1)` | 384–699 | 240 of 316 |
| F3B4 | 41467_2022_35074_MOESM3_ESM.xlsx [Fig. 4d], column 'IGL (mM)' | `np.random.seed(5489)`, then `16.99622412787465 + 1.0923149925687912 * np.random.random_sample(700)` | `rng('default')`, then `16.99622412787465 + 1.0923149925687912 * rand(700, 1)` | 384–699 | 258 of 316 |
| F3B5 | 41467_2022_35074_MOESM3_ESM.xlsx [Fig. 4d], column 'Freq (kHz)' | `np.random.seed(5489)`, then `74.62686647878931 + 2.1321949464109666 * np.random.random_sample(897)` | `rng('default')`, then `74.62686647878931 + 2.1321949464109666 * rand(897, 1)` | 715–896 | 135 of 182 |
| F3B6 | 41467_2022_35074_MOESM3_ESM.xlsx [Fig. 4d], column 'IGL (mM)' | `np.random.seed(5489)`, then `-0.0067292257205941175 + 1.0923141238298018 * np.random.random_sample(897)` | `rng('default')`, then `-0.0067292257205941175 + 1.0923141238298018 * rand(897, 1)` | 715–896 | 153 of 182 |
| F4B1 | 41467_2022_35074_MOESM3_ESM.xlsx [Supplementary Fig. 10], column 'Frequency (kHz)' | `np.random.seed(5489)`, then `78.12499274963986 + -4.464267121762153 * np.random.random_sample(14518)` | `rng('default')`, then `78.12499274963986 + -4.464267121762153 * rand(14518, 1)` | 14158–14517 | 8 of 359 |
| F5B1 | 41467_2022_35074_MOESM3_ESM.xlsx [Supplementary Fig. 11], column 'Frequency (kHz)' | `np.random.seed(5489)`, then `71.4514212146231 + 3.1993223751379913 * np.random.random_sample(361)` | `rng('default')`, then `71.4514212146231 + 3.1993223751379913 * rand(361, 1)` | 0–360 | 7 of 359 |
| F6B1 | 41467_2022_35074_MOESM3_ESM.xlsx [Supplementary Fig. 12], column 'Frequency (kHz)' | `np.random.seed(5489)`, then `73.84615331793574 + 2.0512822308500014 * np.random.random_sample(2521)` | `rng('default')`, then `73.84615331793574 + 2.0512822308500014 * rand(2521, 1)` | 2160–2520 | 268 of 360 |
| F7B1 | 41467_2022_35074_MOESM3_ESM.xlsx [Supplementary Fig. 13], column 'Frequency (kHz)' | `np.random.seed(5489)`, then `71.42857043371372 + 2.0408171279338223 * np.random.random_sample(1080)` | `rng('default')`, then `71.42857043371372 + 2.0408171279338223 * rand(1080, 1)` | 720–1079 | 272 of 360 |
| F8B1 | 41467_2022_35074_MOESM3_ESM.xlsx [Supplementary Fig. 14], column 'Frequency (kHz)' | `np.random.seed(5489)`, then `74.62686599761544 + 2.1321957045623923 * np.random.random_sample(901)` | `rng('default')`, then `74.62686599761544 + 2.1321957045623923 * rand(901, 1)` | 540–900 | 256 of 360 |
| F8B2 | 41467_2022_35074_MOESM3_ESM.xlsx [Supplementary Fig. 14], column 'Frequency (kHz)' | `np.random.seed(5489)`, then `107.81663053804476 + 2.132196764476517 * np.random.random_sample(700)` | `rng('default')`, then `107.81663053804476 + 2.132196764476517 * rand(700, 1)` | 384–699 | 240 of 316 |
| F8B3 | 41467_2022_35074_MOESM3_ESM.xlsx [Supplementary Fig. 14], column 'Frequency (kHz)' | `np.random.seed(5489)`, then `74.62686647878931 + 2.1321949464109666 * np.random.random_sample(897)` | `rng('default')`, then `74.62686647878931 + 2.1321949464109666 * rand(897, 1)` | 715–896 | 135 of 182 |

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
| `README.md` | this file |
| `Nature-Communications-2022-PMC9715945-10.1038--s41467-022-35074-y-glucose-capsule-frequencies.csv` | published values of Fig. 4b–d and Supplementary Figs. 10–14, transcribed cell by cell |
| `replay.py` | NumPy replay of the 26 blocks; writes `compare.csv`; exits non-zero on any mismatch |
| `replay.m`, `mt19937_seed5489_state.txt` | the same in MATLAB / GNU Octave |
| `checks.py` | checks that need no generator (run after `replay.py`); writes `screen/uncovered_runs.csv` |
| `compare.csv` | published, generated and diff for every reproduced cell |
| `block_structure.py` | noise, edges, copies and draws of the blocks; draws `overlays/block_map.png` |
| `make_overlays.py` | compares Fig. 4 in the PDF (in `sources/`) with the sheet; draws `overlays/` |
| `figure_comparison.csv` | each plotted point of Fig. 4b–d and its paired sheet row |
| `screen/` | the unreproduced runs as CSV and the `rngdetect screen` output on them |
| `requirements.txt` | `numpy`; `pymupdf` and `matplotlib` for `make_overlays.py` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python block_structure.py
python make_overlays.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Acknowledgements). "This research was supported by the UCSD Center of Wearable Sensors (CWS). E.D. acknowledges support from UC MEXUS-CONACYT collaborative fellowship (2017–2022)."
