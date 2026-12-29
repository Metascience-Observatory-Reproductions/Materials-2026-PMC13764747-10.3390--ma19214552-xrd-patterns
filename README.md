# Reproducing data in "Effect of Bionic Surface Architecture and Ultrasonic Power Density on Wear Resistance of Ni–AlN Nanoparticle-Reinforced Composite Coatings" with a random number generator

**Summary**

- All four X-ray diffraction (XRD) patterns in the paper's supporting information are reproduced exactly: every intensity in the four `.txt` files and the four `.ASC` files, **69,228 values** in 23,076 rows (4 files × 5,769 rows).
- The recipe is a flat background, seven Gaussian peaks at round 2θ positions with round widths and round relative heights, and normal noise from Python's `random.gauss` after `random.seed(42)`. One draw per row, and the draws run on from file to file (draws 0–23,075).
- The Data Availability Statement says "Raw XRD data files are included as Supporting Information", and Section 3.2 describes the patterns as measurements on "a Bruker D8 Advance diffractometer". We found no statement that the patterns were simulated.
- In all four files the three Ni peaks have the same positions, heights and widths. Section 3.2 reports that the Ni (111) peak broadens and weakens with ultrasonic power density, and gives four different Scherrer grain sizes (78.6, 51.4, 32.5 and 51.3 nm).
- Figure 16 plots the same four patterns. Its peak positions and relative peak heights agree with the files to within about two pixels.

**Paper.** Zhang H., Yao S., Zhao C., Liu R., Li S., Miao C. "Effect of Bionic Surface Architecture and Ultrasonic Power Density on Wear Resistance of Ni–AlN Nanoparticle-Reinforced Composite Coatings." *Materials* 2026; 19(21): 4552.
[doi:10.3390/ma19214552](https://doi.org/10.3390/ma19214552) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC13764747).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article's supplementary file `materials-19-04552-s001.zip` (the "Supplementary Materials" link of https://doi.org/10.3390/ma19214552, or https://www.mdpi.com/article/10.3390/ma19214552/s1). It contains the folder `Ni-AlNXRD/` with eight files: `4521_AlN.txt`, `4525_AlN.txt`, `4526_AlN.txt` and `4528_AlN.txt` (a header line `?`, then 5,769 rows of 2θ and intensity), and `4521_AlN.ASC`, `4525_AlN.ASC`, `4526_AlN.ASC` and `4528_AlN.ASC` (5,769 rows of 2θ and two intensity columns). `xrd_patterns.csv` in this repository is a transcription of all eight files (`file`, `row`, then the columns as printed), so you can check it against the originals.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Materials-2026-PMC13764747-10.3390--ma19214552-xrd-patterns.git
   cd Materials-2026-PMC13764747-10.3390--ma19214552-xrd-patterns
   ```
3. **Install.** Python 3, then
   ```
   pip install -r requirements.txt
   ```
   The replay uses Python's standard-library `random` module (the Mersenne Twister, whose stream for an integer seed and whose `random.gauss` are stable across Python 3 versions) and NumPy.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Python random.seed(42); one random.gauss(0, 1) per row, files 4521 -> 4525 -> 4526 -> 4528
     4521_AlN: draws 0-5768, 5769 of 5769 rows reproduced in all three columns
     4525_AlN: draws 5769-11537, 5769 of 5769 rows reproduced in all three columns
     4526_AlN: draws 11538-17306, 5769 of 5769 rows reproduced in all three columns
     4528_AlN: draws 17307-23075, 5769 of 5769 rows reproduced in all three columns
     .txt intensity = floor(380 u):      23076 of 23076
     .ASC column 2  = round(u, 4):       23076 of 23076
     .ASC column 3  = round(u - 0.95 B, 4): 23076 of 23076
     rows whose printed text (2-theta and intensities, both files) is identical: 23076 of 23076
   69228 of 69228 published intensity values reproduced exactly
   ```
   Success is the last line `69228 of 69228 ...` and exit status 0. It writes `compare.csv`, with the published value, the exact generated value and their difference for every intensity.
5. **Check it by hand, without this repository's code.** Paste this into a Python session. The first rows of `4521_AlN` lie at 2θ ≈ 5°, where the peaks add nothing, so only the background and the noise are needed:
   ```python
   import random, math
   random.seed(42)
   B, S = 413.0887363, 0.643158688   # background and noise SD; at 2-theta = 5 deg the peaks add 0
   for row in range(1, 5):
       u = B + S * random.gauss(0, 1)
       print(row, round(u, 4), round(u - 0.95 * B, 4), math.floor(380 * u))
   ```
   It prints:
   ```
   1 412.9961 20.5618 156938
   2 412.9775 20.5432 156931
   3 413.0171 20.5828 156946
   4 413.5402 21.1059 157145
   ```
   Each line gives the row, then `.ASC` column 2, `.ASC` column 3 and the `.txt` intensity. These are the first four rows of `4521_AlN.ASC` (`412.9961 20.5618`, `412.9775 20.5432`, `413.0171 20.5828`, `413.5402 21.1059`) and of `4521_AlN.txt` (`156938`, `156931`, `156946`, `157145`).

## Dataset

The paper studies Ni–AlN composite coatings electrodeposited at four ultrasonic power densities (UPD 0, 15, 25 and 35 W/cm²). Section 3.2 says: "X-ray diffraction (XRD) was performed on the Ni–AlN composite coatings prepared on the coupled bionic surface at different UPD levels. XRD measurements were carried out on a Bruker D8 Advance diffractometer (Cu Kα radiation, λ = 0.15418 nm) in Bragg–Brentano θ–2θ geometry." It continues: "Raw data were processed with linear background subtraction and Kα2 stripping. No smoothing was applied to the presented patterns." Figure 16's caption is "XRD patterns of Ni–AlN composite coatings prepared at different UPD levels: (a) 0 W/cm2; (b) 15 W/cm2; (c) 25 W/cm2; (d) 35 W/cm2."

The Data Availability Statement says: "The data that support the findings of this study are available from the corresponding author upon reasonable request. Raw XRD data files are included as Supporting Information." The supporting information is the zip file described above. The only simulation in the paper is the finite element model of contact stress, wear and temperature ("All finite element simulations were performed using ANSYS Workbench 2021 R2", Section 2.3), which does not cover XRD.

## Finding

The program below writes all eight supplementary files. `replay.py` confirms that every intensity, and the printed text of every row, equals the published file (line endings aside, and apart from the `.txt` header line, which the published files print as `?`).

```python
import math
import random

# Constants (intensity in the units of the .ASC files)
B = 413.0887363      # flat background
H = 2092.556232      # height of the Ni (111) peak
S = 0.643158688      # standard deviation of the added noise

# Peaks: name, 2-theta centre, FWHM and height (relative to Ni (111)) in file 4521
PEAKS = [("AlN (100)", 33.20, 1.125, 0.015),
         ("AlN (002)", 36.02, 1.0, 0.03),
         ("AlN (101)", 37.92, 1.125, 0.012),
         ("Ni (111)", 44.51, 0.35, 1.0),
         ("Ni (200)", 51.85, 0.38, 0.45),
         ("AlN (110)", 59.32, 1.375, 0.006),
         ("Ni (220)", 76.37, 0.45, 0.22)]

# The four files. Only the AlN peaks change from file to file:
# file, factor on AlN widths, factor on AlN heights, factor on the AlN (002) height
FILES = [("4521_AlN", 1.0, 1.0, 1.0),
         ("4525_AlN", 0.8, 1.4, 1.61),
         ("4526_AlN", 0.64, 1.8, 2.43),
         ("4528_AlN", 0.52, 2.2, 3.41)]

random.seed(42)                      # one seed; the draws run on from file to file
for name, width_factor, height_factor, height_factor_002 in FILES:
    txt = open(name + ".txt", "w")
    asc = open(name + ".ASC", "w")
    txt.write("2theta intensity\n")
    for i in range(5769):            # 2-theta from 5.00636514 in steps of 0.013 deg
        x = 5.00636514 + 0.013 * i
        peaks = 0.0
        for peak, centre, fwhm, height in PEAKS:
            if peak.startswith("AlN"):
                fwhm = fwhm * width_factor
                if peak == "AlN (002)":
                    height = height * height_factor_002
                else:
                    height = height * height_factor
            sigma = fwhm / 2.355     # Gaussian peak shape
            peaks += height * math.exp(-0.5 * ((x - centre) / sigma) ** 2)
        u = B + H * peaks + S * random.gauss(0, 1)    # one normal draw per row
        # .ASC: 2-theta, intensity, intensity minus 95% of the background
        asc.write(f"{x:.8f}  {u:.4f}  {u - 0.95 * B:.4f}\n")
        # .txt: 2-theta to 4 decimals, 380 x intensity cut to an integer
        txt.write(f"{x:.4f}   {math.floor(380 * u)}\n")
    txt.close()
    asc.close()
```

- **Background and noise.** Each row is u = B + H × (sum of the peaks) + S × z, where z is the next `random.gauss(0, 1)` draw. The `.ASC` intensity is u to 4 decimals; the `.ASC` third column is u − 0.95 × B to 4 decimals; the `.txt` intensity is 380 × u cut down to an integer. In `.txt` counts the constants are 380 × B = 156,973.72, 380 × H = 795,171.37 and 380 × S = 244.40.
- **Peaks.** Seven Gaussians: Ni (111), (200) and (220) at 44.51°, 51.85° and 76.37°, and AlN (100), (002), (101) and (110) at 33.20°, 36.02°, 37.92° and 59.32°. The Ni peak positions, widths and heights are the same in all four files. From one file to the next only the AlN peaks change: their widths are multiplied by 0.8, 0.64 and 0.52, their heights by 1.4, 1.8 and 2.2, and the AlN (002) height by 1.61, 2.43 and 3.41.
- **Stream positions.** One seed for the whole set: `4521` uses draws 0–5,768, `4525` 5,769–11,537, `4526` 11,538–17,306 and `4528` 17,307–23,075.
- **Derived columns.** The `.txt` intensity and `.ASC` column 3 are computed from the unrounded u, not from the printed `.ASC` value (observation 2).
- The paper does not say that these patterns were simulated.

To run and check it, see "How to reproduce".

## Published vs generated values

The first two rows, the Ni (111) apex row and the last row of each file (from `compare.csv`; generated values shown as printed). Every other row is in `compare.csv`.

<table>
<tr><th rowspan="2">file</th><th rowspan="2">row</th><th rowspan="2">draw</th><th rowspan="2">2θ (ASC)</th><th colspan="2">.txt intensity</th><th colspan="2">.ASC column 2</th><th colspan="2">.ASC column 3</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>4521_AlN</td><td>1</td><td>0</td><td>5.00636514</td><td>156938</td><td>156938</td><td>412.9961</td><td>412.9961</td><td>20.5618</td><td>20.5618</td></tr>
<tr><td>4521_AlN</td><td>2</td><td>1</td><td>5.01936514</td><td>156931</td><td>156931</td><td>412.9775</td><td>412.9775</td><td>20.5432</td><td>20.5432</td></tr>
<tr><td>4521_AlN</td><td>3040</td><td>3039</td><td>44.51336514</td><td>952030</td><td>952030</td><td>2505.3447</td><td>2505.3447</td><td>2112.9104</td><td>2112.9104</td></tr>
<tr><td>4521_AlN</td><td>5769</td><td>5768</td><td>79.99036514</td><td>156748</td><td>156748</td><td>412.4953</td><td>412.4953</td><td>20.0610</td><td>20.0610</td></tr>
<tr><td>4525_AlN</td><td>1</td><td>5769</td><td>5.00636514</td><td>157227</td><td>157227</td><td>413.7569</td><td>413.7569</td><td>21.3226</td><td>21.3226</td></tr>
<tr><td>4525_AlN</td><td>2</td><td>5770</td><td>5.01936514</td><td>156872</td><td>156872</td><td>412.8236</td><td>412.8236</td><td>20.3893</td><td>20.3893</td></tr>
<tr><td>4525_AlN</td><td>3040</td><td>8808</td><td>44.51336514</td><td>952280</td><td>952280</td><td>2506.0022</td><td>2506.0022</td><td>2113.5679</td><td>2113.5679</td></tr>
<tr><td>4525_AlN</td><td>5769</td><td>11537</td><td>79.99036514</td><td>156960</td><td>156960</td><td>413.0531</td><td>413.0531</td><td>20.6188</td><td>20.6188</td></tr>
<tr><td>4526_AlN</td><td>1</td><td>11538</td><td>5.00636514</td><td>156772</td><td>156772</td><td>412.5599</td><td>412.5599</td><td>20.1256</td><td>20.1256</td></tr>
<tr><td>4526_AlN</td><td>2</td><td>11539</td><td>5.01936514</td><td>156659</td><td>156659</td><td>412.2621</td><td>412.2621</td><td>19.8278</td><td>19.8278</td></tr>
<tr><td>4526_AlN</td><td>3040</td><td>14577</td><td>44.51336514</td><td>951827</td><td>951827</td><td>2504.8082</td><td>2504.8082</td><td>2112.3739</td><td>2112.3739</td></tr>
<tr><td>4526_AlN</td><td>5769</td><td>17306</td><td>79.99036514</td><td>157139</td><td>157139</td><td>413.5252</td><td>413.5252</td><td>21.0909</td><td>21.0909</td></tr>
<tr><td>4528_AlN</td><td>1</td><td>17307</td><td>5.00636514</td><td>157243</td><td>157243</td><td>413.7979</td><td>413.7979</td><td>21.3636</td><td>21.3636</td></tr>
<tr><td>4528_AlN</td><td>2</td><td>17308</td><td>5.01936514</td><td>157026</td><td>157026</td><td>413.2264</td><td>413.2264</td><td>20.7921</td><td>20.7921</td></tr>
<tr><td>4528_AlN</td><td>3040</td><td>20346</td><td>44.51336514</td><td>951933</td><td>951933</td><td>2505.0874</td><td>2505.0874</td><td>2112.6531</td><td>2112.6531</td></tr>
<tr><td>4528_AlN</td><td>5769</td><td>23075</td><td>79.99036514</td><td>156954</td><td>156954</td><td>413.0394</td><td>413.0394</td><td>20.6051</td><td>20.6051</td></tr>
</table>

## Figure 16 compared with the supplementary XRD files

Figure 16 is a raster image in the article PDF. Its y axis ("Diffraction Intensity (a.u.)") has no tick values, so `make_overlays.py` compares two quantities that do not depend on the y scale. The first is the 2θ of each peak apex, using the x-axis calibration from the labelled ticks 30 and 70. The second is each peak's height above the trace's flat baseline, divided by the Ni (111) height of the same trace. One pixel is about 0.0035 of the Ni (111) height.

| panel | file | peaks compared | largest 2θ difference (°) | largest height-ratio difference | Ni (111) height (px) |
|---|---|---|---|---|---|
| (a) | 4521_AlN.txt | 7 | 0.061 | 0.0029 | 285 |
| (b) | 4525_AlN.txt | 7 | 0.029 | 0.0030 | 284 |
| (c) | 4526_AlN.txt | 7 | 0.035 | 0.0043 | 284 |
| (d) | 4528_AlN.txt | 7 | 0.040 | 0.0081 | 285 |

- **(a)–(d), Ni peaks.** All four traces have the Ni (111) peak at the same height (284–285 px), and in all four the Ni (200) and (220) peaks are 0.449–0.453 and 0.217–0.228 of it. In the files the ratios are 0.450 and 0.220 in every file, and the Ni peaks are the same from file to file (observations 4–5).
- **(a)–(d), AlN peaks.** The AlN peaks grow from (a) to (d) in both the figure and the files, in the file order 4521, 4525, 4526, 4528. The AlN (002) ratio is 0.028, 0.049, 0.070 and 0.109 in the figure, and 0.030, 0.049, 0.0735 and 0.102 in the files. The largest position differences (up to 0.061°) are on the low, broad AlN peaks, where the apex of a noisy file is not well defined.
- The figure therefore plots the same four patterns as the files, in the file-number order. The caption assigns them to 0, 15, 25 and 35 W/cm².

## Figure overlays

Left: Figure 16 as published. Right: the four `.txt` files replotted over the same 2θ range, in the same order and colours (the figure has no y scale to overlay on).

![Fig. 16: published, and with the supplementary XRD file values replotted beside it](overlays/figure_16_overlay.png)

Fig. 16 of Zhang et al. 2026 (CC BY 4.0), with the supplementary XRD file values replotted beside it.

## Supporting observations (`python checks.py`)

1. **Scan grid.** The files run from 5.00636514° to 79.99036514° in 5,769 steps of 0.013°. Section 3.2 states "a scan range of 20–90° 2θ, a step size of 0.02°".
2. **One series in three columns.** `.ASC` column 2 minus column 3 is 392.4342–392.4343 in every row, and the `.txt` intensity / `.ASC` column 2 is 379.998–380.000. floor(380 × printed `.ASC` value) gives the `.txt` value in 22,858 of 23,076 rows. All 23,076 follow from the unrounded value.
3. **Background spread.** In the flat regions the `.txt` background has mean 156,965–156,976 and SD 243.1–247.7 in all four files. The square root of the mean is 396.2.
4. **The Ni peaks are the same in all four files apart from the noise.** Over the Ni peak windows, the row-by-row difference between two files has SD 331–356 counts for all six pairs, the same as in the background (339–352). Independent counting noise would give about 1,330 at the top of Ni (111) and 560 in the background.
5. **Peak positions and widths.** In all four files the Ni apexes are at 44.513°, 51.845–51.858° and 76.363°, with FWHM 0.350°, 0.380° and 0.448–0.451°. Section 3.2 gives "2θ = 44.38–44.51°, 52.13–52.25°, and 76.65–76.80°" for the Ni peaks, and "approximately 2θ = 33.2°, 36.0°, 37.9°, and 59.8°" for AlN. The files' AlN (110) apex is at 59.29–59.32°.
6. **Scherrer sizes.** With the paper's K = 0.89 and λ = 0.15418 nm, the files' Ni (111) FWHM gives 24.3 nm in all four files before instrumental correction. The reported sizes of 78.6, 51.4, 32.5 and 51.3 nm need corrected widths of 0.108°, 0.165°, 0.261° and 0.166°. Because the four files have the same Ni (111) width, one instrumental correction cannot produce four different sizes.
7. **d-spacing.** The AlN (002) centre at 36.02° gives d = 0.2493 nm, in line with the reported "0.249 nm".
8. **Hall–Petch fit.** Refitting the reported grain sizes and hardness values gives HV = 96 + 4051 d^−1/2 (R² = 0.950). The paper reports "H = 285 + 2840·d (−1/2) (R 2 = 0.96)".
9. **Figure 16.** 28 peaks compared; positions agree within 0.061° and height ratios within 0.008 (see the section above).

## Not explained

- **The constants.** B = 413.0887363, H = 2092.556232 and S = 0.643158688 are given to the digits needed to reproduce every value. They are not round in either unit. They may come from rescaling a pattern made with round constants, but we did not find such a scaling.
- **The factor 380 and the 0.95 × B offset.** The `.txt` intensity is 380 × u and `.ASC` column 3 is u − 0.95 × B. We do not know what either step stands for.
- **The `.txt` header line.** It is the single character `?`, which may be a header whose characters were lost.
- **The AlN powder pattern.** Section 3.2 says AlN peak positions "were verified by comparison with the XRD pattern of the as-received AlN powder (see Supporting Information)". The supplementary zip holds only the four coating patterns.
- **Kα2.** The Methods state "Kα2 stripping". The files described as raw data contain single Gaussian peaks with no Kα2 component.
- **The screen's replay kit** (section "Generator details" below) reproduced 3 of 12,908 values. It fitted each block of the `.txt` columns separately with a loose tolerance, and its background constants (157,005–157,022) lie about 38 counts above the files' background (observation 3). The full model above reproduces every value.

## Open checks

- Whether the authors hold the original diffractometer files (Bruker `.raw` or `.brml`) for these four coatings and for the AlN powder.
- How the reported Ni peak ranges, Scherrer grain sizes and the Hall–Petch fit were obtained, given that the Ni peaks are the same in all four files.
- A Europe PMC search (which includes preprints) for earlier work by these authors on Ni–AlN coatings found only this article. We did not search other sources.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-21).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match. It does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- `random.gauss` makes normal draws in pairs and caches the second one, so one call per row uses each draw in turn; the screen's name for this stream is `python_random:normal:even`.
- The 2θ grid is 5.00636514 + 0.013 × i (the `.ASC` values). The `.txt` 2θ is the same value printed to 4 decimals. The Gaussian width is σ = FWHM / 2.355, a rounded form of 2√(2 ln 2) = 2.35482.
- The `.txt` files were the only files the screen received; `4528_AlN.txt` and the four `.ASC` files are in the same zip file and were added here.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | , column '156938' | `random.seed(42)`, then 2053 × `random.gauss(157011.53688452544, 244.39999887665803)` | — | 0–2052 | 0 of 2052 |
| F1B2 | , column '156938' | `random.seed(42)`, then 5432 × `random.gauss(157011.60635871196, 244.40054205750073)` | — | 4307–5431 | 0 of 1124 |
| F1B3 | , column '156938' | `random.seed(42)`, then 3553 × `random.gauss(157009.96195420495, 244.40187118112334)` | — | 3088–3552 | 0 of 463 |
| F1B4 | , column '156938' | `random.seed(42)`, then 4051 × `random.gauss(157013.9480841371, 244.38564408450702)` | — | 3655–4050 | 0 of 395 |
| F1B5 | , column '156938' | `random.seed(42)`, then 2990 × `random.gauss(157014.5255687668, 244.4092555742937)` | — | 2645–2989 | 2 of 344 |
| F1B6 | , column '156938' | `random.seed(42)`, then 5769 × `random.gauss(157004.83059463106, 244.19442346779118)` | — | 5548–5768 | 0 of 220 |
| F2B1 | , column '157227' | `random.seed(42)`, then 7842 × `random.gauss(157010.1698427526, 244.40145207954333)` | — | 5769–7841 | 0 of 2072 |
| F2B2 | , column '157227' | `random.seed(42)`, then 11201 × `random.gauss(157012.47558317104, 244.40630978437764)` | — | 10054–11200 | 0 of 1146 |
| F2B3 | , column '157227' | `random.seed(42)`, then 9322 × `random.gauss(157009.82650950985, 244.3984886127589)` | — | 8857–9321 | 0 of 464 |
| F2B4 | , column '157227' | `random.seed(42)`, then 9841 × `random.gauss(157012.49486169135, 244.3387297935944)` | — | 9424–9840 | 0 of 416 |
| F2B5 | , column '157227' | `random.seed(42)`, then 8759 × `random.gauss(157012.592464759, 244.39785848036115)` | — | 8395–8758 | 0 of 363 |
| F2B6 | , column '157227' | `random.seed(42)`, then 11538 × `random.gauss(157004.97807572258, 244.40150348428665)` | — | 11317–11537 | 0 of 219 |
| F3B1 | , column '156772' | `random.seed(42)`, then 13629 × `random.gauss(157012.29259330803, 244.40033905969)` | — | 11538–13628 | 0 of 2090 |
| F3B2 | , column '156772' | `random.seed(42)`, then 15091 × `random.gauss(157009.70249706443, 244.39366831909484)` | — | 14626–15090 | 0 of 464 |
| F3B3 | , column '156772' | `random.seed(42)`, then 15629 × `random.gauss(157012.63648502884, 244.3892489400524)` | — | 15193–15628 | 0 of 435 |
| F3B4 | , column '156772' | `random.seed(42)`, then 14528 × `random.gauss(157012.27615856534, 244.40735903920358)` | — | 14147–14527 | 0 of 380 |
| F3B5 | , column '156772' | `random.seed(42)`, then 16000 × `random.gauss(157012.33128039888, 244.38142987120355)` | — | 15804–15999 | 0 of 195 |
| F3B6 | , column '156772' | `random.seed(42)`, then 13850 × `random.gauss(157022.38566406624, 244.3950332775132)` | — | 13784–13849 | 1 of 66 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this file |
| `xrd_patterns.csv` | the eight supplementary files, transcribed (one row per 2θ step per file) |
| `transcribe.py` | writes `xrd_patterns.csv` from the unpacked zip file under `sources/` |
| `replay.py` | regenerates every intensity, compares it with `xrd_patterns.csv`, writes `compare.csv` |
| `compare.csv` | published, generated and difference for the three intensity columns of every row |
| `checks.py` | generator-free observations 1–9 |
| `make_overlays.py` | reads Figure 16 from the article PDF, writes `figure_comparison.csv` and `overlays/figure_16_overlay.png` |
| `fetch_sources.py` | downloads the published PDF that the figure scripts read into `sources/` (public PMC Open Access copy, SHA-256 checked); the scripts call it themselves |
| `figure_comparison.csv` | peak positions and height ratios, figure vs files |
| `overlays/figure_16_overlay.png` | Figure 16 as published, next to the four files replotted |
| `readme_table.py` | prints the two tables in this README from `compare.csv` and `figure_comparison.csv` |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py   # first downloads what it reads into sources/ (fetch_sources.py)
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "Basic Scientific Research Project of Higher Education Institutions in Heilongjiang Province (145509111); Funded Project of Natural Science Foundation of Heilongjiang Province (PL2026E090); CRRC Original Cultivation Project (2025CYY007)."
