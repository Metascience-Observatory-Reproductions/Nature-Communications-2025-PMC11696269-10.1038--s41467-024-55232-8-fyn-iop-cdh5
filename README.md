# Reproducing data in "FYN regulates aqueous humor outflow and IOP through the phosphorylation of VE-CADHERIN" with a random number generator

**Summary**

- **357 cells of the paper's Source data workbook** are reproduced exactly by R's default generator, `set.seed(42); runif()`: all 288 values of the sheet `pY685CDH5 -CDH5` (Fig. 4B) and 69 of the 137 intraocular-pressure (IOP) values of control (B6) mice in the sheet `AGE IOP`.
- The recipe is a linear map of the draws, for example `35 + 11 * u` for the 16 mmHg column, and all of it sits in one stretch of the stream, draws 5470 to 5784. Forty-two draws (5497 to 5538) feed both an IOP-B6 value and a 16 mmHg value.
- The paper presents these values as measurements: "Each of the 96 points represents data from a 246 µm length of SC" (Fig. 4 legend), and "Source data are provided with this paper" (Data availability). It never mentions simulated or random values.
- The paper's own summaries recompute from these values: Fig. 4B means and SDs, its ANOVA, and the IOP variances and MADs in the Results text (which use the whole IOP-B6 column).
- The three other colocalization sheets, the two outflow-facility sheets, the IOP-Fyn column and the remaining 68 IOP-B6 values are not matched by any indexed generator.

## Paper

Kizhatil K., Clark G. M., Sunderland D. K., Bhandari A., Horbal L. J., Balasubramanian R., John S. W. M. "FYN regulates aqueous humor outflow and IOP through the phosphorylation of VE-CADHERIN." *Nature Communications* 2025; 16: 51.
[doi:10.1038/s41467-024-55232-8](https://doi.org/10.1038/s41467-024-55232-8) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC11696269).

## Dataset

The workbook `41467_2024_55232_MOESM4_ESM.xlsx` is the paper's only supplementary spreadsheet; its caption is "Source data". It has 13 sheets, with no figure labels. Two matter here and are transcribed unchanged:

- **`pY685CDH5 -CDH5`** (`py685_cdh5.csv`): three columns, 16, 25 and 45 mmHg, 96 values each. Its summary matches the Fig. 4B legend, "Quantification of pYCDH5-CDH5 colocalization within the inner wall of SC", which gives "16 mmHg (mean ± SD. = 40.4 ± 3.4 %), 25 mmHg (mean ± SD. = 9.6 ± 2.6%) and 45 mmHg (mean ± SD = 2.6 ± 0.92%)". The 96 points per pressure are "4 tiles per quadrant x 4 quadrants x 6 eyes".
- **`AGE IOP`** (`age_iop.csv`): columns `AGE`, `IOP-Fyn`, an unnamed column of six-digit numbers, `AGE` and `IOP-B6`, rows 2 to 138. Its IOP-B6 and IOP-Fyn columns also appear, in the same order, in the sheet `IOP B6 v Fyn Quartiles etc`, which feeds the quartile comparison of Fig. 8A (legend: "N = 138 eyes. 35 female and 34 male mice of 4-20 months of age"). A workbook cell notes "b6 mice came from surplus and were housed for 2 weeks in same room" (H10).

The Methods say the IOP was measured "using the microneedle method" and that colocalization percentages "were recorded and graphed" (Methods, 3D rendering). Under Statistical analysis: "Statistical analysis of data t-test, was done using Microsoft Excel and R." Under Data availability: "Source data are provided with this paper."

## Finding

```r
set.seed(42)
u <- runif(5785)                                  # positions 0-5784; u[k + 1] is position k
# pY685CDH5 -CDH5, A2:C97
c16mmHg <- round(35 + 11 * u[5498:5593], 5)       # positions 5497-5592
c25mmHg <- round( 5 + 10 * u[5594:5689], 6)       # positions 5593-5688
c45mmHg <- round( 1 +  3 * u[5690:5785], 6)       # positions 5689-5784
# AGE IOP, IOP-B6, E2:E70 (69 values), positions 5470-5538
iop_b6  <- round(11.79 + 4.17 * u[5471:5539], 2)  # placed in the sheet in a different order, below
```

- **pY685 sheet: 288 of 288 cells.** Each column is a uniform draw on a round-number interval: [35, 46], [5, 15] and [1, 4]. The three columns are consecutive blocks of 96 draws. The 16 mmHg column is printed to 5 decimals and the others to 6, and every cell equals the generated value rounded that way.
- **IOP-B6, E2:E70: 69 of 69 cells.** The values are `11.79 + 4.17 * u`, a uniform draw on [11.79, 15.96], rounded to 2 decimals. They are 69 consecutive draws, but the sheet orders them differently: E2:E43 hold draws 5470 to 5511, E44:E56 hold draws 5526 to 5538, and E57:E70 hold draws 5512 to 5525.
- **Shared draws.** Draws 5497 to 5538 appear twice, once in IOP-B6 and once in the first 42 cells of the 16 mmHg column (see observation 3).
- **Not described as simulated.** The article contains none of the words simulated, random, synthetic, seed, hypothetical, illustrative or example.

`python replay.py` (NumPy only) and `Rscript replay.R` (base R) regenerate every cell and exit non-zero on a mismatch. `replay.py` writes `compare.csv`. They print:

    357 of 357 cells reproduced
    357 of 357 cells reproduced in R.

### Published vs generated values (from `compare.csv`)

<table>
<tr><th rowspan="2">Sheet row</th><th colspan="2">16mmHg</th><th colspan="2">25mmHg</th><th colspan="2">45mmHg</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>2</td><td>36.59068</td><td>36.59068</td><td>9.321011</td><td>9.321011</td><td>2.841347</td><td>2.841347</td></tr>
<tr><td>3</td><td>39.01274</td><td>39.01274</td><td>9.956651</td><td>9.956651</td><td>3.192719</td><td>3.192719</td></tr>
<tr><td>97</td><td>37.11049</td><td>37.11049</td><td>9.920784</td><td>9.920784</td><td>3.494832</td><td>3.494832</td></tr>
</table>

<table>
<tr><th>AGE IOP cell</th><th>stream position</th><th>published</th><th>generated (11.79 + 4.17 u)</th></tr>
<tr><td>E2</td><td>5470</td><td>13.11</td><td>13.11</td></tr>
<tr><td>E3</td><td>5471</td><td>11.87</td><td>11.87</td></tr>
<tr><td>E43</td><td>5511</td><td>11.93</td><td>11.93</td></tr>
<tr><td>E44</td><td>5526</td><td>14.63</td><td>14.63</td></tr>
<tr><td>E56</td><td>5538</td><td>13.95</td><td>13.95</td></tr>
<tr><td>E57</td><td>5512</td><td>14.37</td><td>14.37</td></tr>
<tr><td>E70</td><td>5525</td><td>13.25</td><td>13.25</td></tr>
</table>

`compare.csv` has all 357 pairs, with the exact generated values and their differences.

## Supporting observations (`python checks.py`)

1. **The Fig. 4B statistics recompute.** The columns have mean 40.37, 9.62 and 2.60, and SD 3.37, 2.62 and 0.92, against the legend's 40.4 ± 3.4, 9.6 ± 2.6 and 2.6 ± 0.92. A one-way ANOVA gives F(2,285) = 6093.44 (the workbook's own ANOVA sheet: 6093.4369; the legend: 6094.9), p = 1.4e-234.
2. **Every value lies inside its interval.** The 288 values fall in [35.04, 45.88], [5.06, 14.91] and [1.01, 4.00]. Against a uniform distribution, the Kolmogorov-Smirnov p-values are 0.61, 0.04 and 0.46.
3. **The same draws sit under two different quantities.** Inverting the two linear maps for the 42 pairs at positions 5497 to 5538 gives the same u to within 0.0012, the rounding of IOP-B6. Their Pearson correlation is r = 0.999997. Paired by sheet row instead (E2:E43 with A2:A43), r = -0.23.
4. **The IOP-B6 column changes character at row 71.** Rows 2 to 70 have at most 2 decimals; rows 71 to 138 (68 values) have 4 or 5. The sheet is sorted by age, and the break falls inside the 210-day group (30 rows above it, 15 below).
5. **The IOP statistics in the text recompute from the whole columns.** B6 and Fyn have variances 1.56 and 7.01, median absolute deviations 1.06 and 1.86, and Levene's test (median-centred) p = 1.63e-11 (F = 49.5; the text: VAR = 1.6 and 7, MAD = 1.06 and 1.86, F = 49.8, p = 1.63x10-11). Rows 2 to 70 are part of the B6 column, so the text's IOP variance of the controls includes the 69 reproduced values.
6. **Counts.** The Fig. 8A legend gives 138 eyes and 35 + 34 = 69 mice. Each genotype column has 137 values, and 69 is also the number of reproduced IOP-B6 values. The data do not show whether these numbers are related.

## Not explained

- **IOP-B6 E71:E138 (68 values).** No indexed generator and seed reproduces them (`screen/AGE_IOP_IOP-B6_E71-E138.json`). Their 4 to 5 decimals differ from the 2 decimals above them.
- **IOP-Fyn (137 values), outflow facility (B6 and Fyn), and `Lec-CDH5`, `pY658CDH5 -CDH5` and `pY418SFK-CDH5`** (3 x 96 values each). None is matched; see `screen/summary.txt`. 
- **The use of the stream.** Why the first 42 pY685 draws also appear in IOP-B6, why E44:E56 are placed between E43 and E57, and what draws 0 to 5469 and 5785 onward were used for are not known.
- **Possible explanations.** The values may be a placeholder or a template filled with random numbers and left in the Source data, a stand-in made for the deposited file, or something else. The workbook cannot distinguish these.

## Open checks

- Compare the points plotted in Fig. 4B and Fig. 8A with these cells. The figures were not digitised.
- The bioRxiv preprint (10.1101/2023.09.04.556253, cited in the article's XML) was not checked. Europe PMC lists no full text or supplementary files for it.
- The original instrument exports or analysis files for the colocalization and IOP measurements have not been seen.

## Technical notes

- **Stream.** `r_mt:uniform`, seed 42: R's Mersenne Twister, where each `runif()` is one 32-bit output times 2^-32. R scrambles the seed before loading the state (50 steps of `69069 * s + 1`, then 625 words), which `replay.py` reproduces. It uses NumPy's `MT19937` only to produce the 32-bit outputs, and its first 5,785 draws are bit-identical to `Rscript`'s `runif(5785)` after `set.seed(42)` (R 4.3.3).
- **Positions** count from 0. The screen's blocks were F1B1 and F1B2 (IOP-B6, 56 values at draws 5470 to 5525) and F2B1 to F2B3 (the three pY685 columns). The 13 values at draws 5526 to 5538 (E44:E56) were found afterwards, by screening them separately: they continue the same stream.
- **Rounding.** `replay.py` compares each cell as `float(f"{g:.Nf}") == published`, with N the column's printed decimals. `replay.R` uses `round(g, N)` with a 1e-9 tolerance and gives the same result.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-11).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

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
| F1B1 | 41467_2024_55232_MOESM4_ESM.xlsx [AGE IOP], column 'IOP-B6' | — (R's generator) | R: `set.seed(42)`, then `runif(5512, 11.79, 15.96)` | 5470–5511 | 42 of 42 |
| F1B2 | 41467_2024_55232_MOESM4_ESM.xlsx [AGE IOP], column 'IOP-B6' | — (R's generator) | R: `set.seed(42)`, then `runif(5526, 11.79, 15.96)` | 5512–5525 | 14 of 14 |
| F2B1 | 41467_2024_55232_MOESM4_ESM.xlsx [pY685CDH5 -CDH5], column '16mmHg' | — (R's generator) | R: `set.seed(42)`, then `runif(5593, 35, 46.0)` | 5497–5592 | 96 of 96 |
| F2B2 | 41467_2024_55232_MOESM4_ESM.xlsx [pY685CDH5 -CDH5], column '25mmHg' | — (R's generator) | R: `set.seed(42)`, then `runif(5689, 5, 15.0)` | 5593–5688 | 96 of 96 |
| F2B3 | 41467_2024_55232_MOESM4_ESM.xlsx [pY685CDH5 -CDH5], column '45mmHg' | — (R's generator) | R: `set.seed(42)`, then `runif(5785, 1, 4.0)` | 5689–5784 | 96 of 96 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py` and `replay.R`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `age_iop.csv` | sheet `AGE IOP`, rows 2 to 138, transcribed |
| `py685_cdh5.csv` | sheet `pY685CDH5 -CDH5`, rows 2 to 97, transcribed |
| `replay.py` | regenerates the 357 cells with NumPy only, writes `compare.csv`, exits non-zero on a mismatch |
| `replay.R` | the same in base R |
| `compare.csv` | published, generated (exact) and difference for every reproduced cell |
| `checks.py` | the supporting observations (needs `scipy`) |
| `screen/` | `rngdetect` screen outputs for the columns listed under "Not explained", and the original screen's findings |
| `requirements.txt`, `.gitignore` | `sources/` (the downloaded workbook) is not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.R`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
Rscript replay.R
cd rngdetect_replay_kit && python replay.py && Rscript replay.R
```

**Funding stated** (Acknowledgements). "The project was funded by National Eye Institute (NEI) grant R01EY032062 (KK and SWMJ), with partial contributions from R01EY028175 (KK), R01EY032507, and R01EY018606 and New York Fund for Innovation in Research and Scientific Talent (NYFIRST; EMPIRE CU19-2660) award (SWMJ). The content is solely the responsibility of the authors and does not necessarily represent the official views of the National Institutes of Health. Additional support was provided by Bright Focus Foundation grant BFOCUS CG2020004 (KK and SWMJ) and startup funds at Columbia University, including the Precision Medicine Initiative. Initial funding was provided by HHMI (SWMJ). The project was also supported by a Vison Core grant P30 EY019007 and an unrestricted departmental award from RPB."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
