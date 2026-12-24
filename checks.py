"""Consistency checks on the published XRD files that need no random-number generator.

Reads xrd_patterns.csv (the four supplementary patterns as printed) and, for observation 9,
figure_comparison.csv (written by make_overlays.py). Prints numbered observations.
"""
import csv
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FILES = ["4521_AlN", "4525_AlN", "4526_AlN", "4528_AlN"]
LAMBDA_NM = 0.15418     # "Cu Kα radiation, λ = 0.15418 nm" (Section 3.2)
K_SCHERRER = 0.89       # "K = 0.89" (Section 3.2)

rows = list(csv.DictReader(open(HERE / "xrd_patterns.csv")))
D = {}
for f in FILES:
    rs = [r for r in rows if r["file"] == f]
    D[f] = {c: np.array([float(r[c]) for r in rs]) for c in
            ("txt_2theta", "txt_intensity", "asc_2theta", "asc_intensity", "asc_column3")}
x = D[FILES[0]]["asc_2theta"]
n = 0


def obs(text):
    global n
    n += 1
    print(f"\n{n}. {text}")


def window(lo, hi):
    return (x >= lo) & (x <= hi)


# 1. the 2-theta grid
i = np.arange(len(x))
grid_err = max(np.abs(D[f]["asc_2theta"] - (5.00636514 + 0.013 * i)).max() for f in FILES)
txt_err = max(np.abs(D[f]["txt_2theta"] - np.round(D[f]["asc_2theta"], 4)).max() for f in FILES)
obs("Scan grid. All four files share one 2-theta grid: ASC 2-theta = 5.00636514 + 0.013 i "
    f"(largest deviation {grid_err:.1e}), and the .txt 2-theta is that value rounded to 4 decimals "
    f"(largest deviation {txt_err:.1e}). The grid runs from {x[0]:.8f} to {x[-1]:.8f} deg in "
    f"{len(x)} steps of 0.013 deg. Section 3.2 states 'a scan range of 20–90° 2θ, a step size of 0.02°'.")

# 2. how the three intensity columns relate
d3 = np.concatenate([D[f]["asc_intensity"] - D[f]["asc_column3"] for f in FILES])
ratio = np.concatenate([D[f]["txt_intensity"] / D[f]["asc_intensity"] for f in FILES])
fl = np.concatenate([np.floor(380 * D[f]["asc_intensity"]) == D[f]["txt_intensity"] for f in FILES])
obs("The three intensity columns are one series. ASC column 2 minus ASC column 3 is "
    f"{d3.min():.4f} to {d3.max():.4f} in every row; .txt intensity / ASC column 2 is "
    f"{ratio.min():.5f} to {ratio.max():.5f}; floor(380 x printed ASC column 2) equals the .txt "
    f"value in {fl.sum()} of {fl.size} rows (the rest differ by 1, where the 4-decimal ASC value "
    "lies on the other side of an integer; replay.py reproduces all of them from the unrounded value).")

# 3. background level and spread
bg = window(5, 27) | window(63, 74)
lines = []
for f in FILES:
    y = D[f]["txt_intensity"][bg]
    lines.append(f"{f}: mean {y.mean():.1f}, SD {y.std(ddof=1):.1f}, sqrt(mean) {math.sqrt(y.mean()):.1f}")
obs("Background (2-theta 5–27 and 63–74 deg, .txt counts). " + "; ".join(lines) +
    ". The spread is the same in all four files and smaller than the square root of the counts.")

# 4. Ni peaks identical across files
ni = window(43.8, 45.2) | window(51.2, 52.5) | window(75.7, 77.1)
top = window(44.40, 44.62)
diffs = []
for a, b in ((0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)):
    ya, yb = D[FILES[a]]["txt_intensity"], D[FILES[b]]["txt_intensity"]
    diffs.append(((ya - yb)[ni].std(ddof=1), (ya - yb)[top].std(ddof=1), (ya - yb)[bg].std(ddof=1)))
diffs = np.array(diffs)
peak_top = np.mean([D[f]["txt_intensity"][top].mean() for f in FILES])
obs("The Ni peaks are the same in all four files apart from the noise. Over the three Ni peak windows (43.8–45.2, "
    "51.2–52.5, 75.7–77.1 deg) the row-by-row difference between two files has SD "
    f"{diffs[:, 0].min():.0f}–{diffs[:, 0].max():.0f} counts for the six pairs; at the Ni (111) top "
    f"(44.40–44.62 deg, about {peak_top:,.0f} counts) {diffs[:, 1].min():.0f}–{diffs[:, 1].max():.0f}; "
    f"in the background {diffs[:, 2].min():.0f}–{diffs[:, 2].max():.0f}. Independent counting noise "
    f"would give about sqrt(2 x {peak_top:,.0f}) = {math.sqrt(2 * peak_top):.0f} at the peak top "
    f"and sqrt(2 x 157,000) = {math.sqrt(2 * 157000):.0f} in the background.")


# 5. peak positions, heights and widths measured directly from each file
def fwhm(xx, yy, base):
    half = base + (yy.max() - base) / 2
    j = int(np.argmax(yy))
    l = j
    while yy[l] > half:
        l -= 1
    r = j
    while yy[r] > half:
        r += 1
    xl = xx[l] + (half - yy[l]) * (xx[l + 1] - xx[l]) / (yy[l + 1] - yy[l])
    xr = xx[r - 1] + (half - yy[r - 1]) * (xx[r] - xx[r - 1]) / (yy[r] - yy[r - 1])
    return xr - xl


PEAKS = [("Ni (111)", 43.8, 45.2), ("Ni (200)", 51.2, 52.5), ("Ni (220)", 75.7, 77.1),
         ("AlN (100)", 32.6, 33.6), ("AlN (002)", 35.6, 36.4), ("AlN (101)", 37.6, 38.2),
         ("AlN (110)", 58.5, 60.0)]
print(f"\n{n + 1}. Peak apex (2-theta of the highest row), apex height above background and FWHM, "
      "from the .txt files (background = median of the background rows; FWHM for the Ni peaks only, the AlN peaks overlap):")
n += 1
fw111 = {}
for name, lo, hi in PEAKS:
    parts = []
    for f in FILES:
        m = window(lo, hi)
        y = D[f]["txt_intensity"]
        base = np.median(y[bg])
        j = np.argmax(y[m])
        if name.startswith("Ni"):
            w = fwhm(x[m], y[m], base)
            if name == "Ni (111)":
                fw111[f] = w
            parts.append(f"{f[:4]} {D[f]['txt_2theta'][m][j]:.3f} / {y[m][j] - base:,.0f} / {w:.3f}")
        else:
            parts.append(f"{f[:4]} {D[f]['txt_2theta'][m][j]:.3f} / {y[m][j] - base:,.0f}")
    print(f"   {name}: " + "; ".join(parts))
print("   Section 3.2: Ni peaks at '2θ = 44.38–44.51°, 52.13–52.25°, and 76.65–76.80°'; AlN peaks at "
      "'approximately 2θ = 33.2°, 36.0°, 37.9°, and 59.8°'.")

# 6. Scherrer sizes
theta = math.radians(44.51 / 2)
sizes = {f: K_SCHERRER * LAMBDA_NM / (math.radians(w) * math.cos(theta)) for f, w in fw111.items()}
need = {d: math.degrees(K_SCHERRER * LAMBDA_NM / (d * math.cos(theta))) for d in (78.6, 51.4, 32.5, 51.3)}
obs("Ni (111) Scherrer size from the files' FWHM (no instrumental correction): " +
    ", ".join(f"{f[:4]} {sizes[f]:.1f} nm" for f in FILES) +
    ". The paper reports 78.6, 51.4, 32.5 and 51.3 nm at 0, 15, 25 and 35 W/cm2 (Section 3.2); "
    "with the paper's K and λ these need corrected FWHMs of " +
    ", ".join(f"{v:.3f}" for v in need.values()) +
    " deg. The four files have the same Ni (111) FWHM, so one instrumental correction cannot give "
    "four different sizes.")

# 7. d-spacing check
d002 = LAMBDA_NM / (2 * math.sin(math.radians(36.02 / 2)))
obs(f"AlN (002) at 36.02 deg gives d = λ/(2 sin θ) = {d002:.4f} nm; Section 3.2 reports "
    "'The measured lattice spacing of 0.249 nm for the (002) plane'.")

# 8. Hall–Petch fit from the paper's own numbers
d = np.array([78.6, 51.4, 32.5, 51.3])
hv = np.array([536, 657, 794, 697])
xs = d ** -0.5
slope, icpt = np.polyfit(xs, hv, 1)
pred = icpt + slope * xs
r2 = 1 - ((hv - pred) ** 2).sum() / ((hv - hv.mean()) ** 2).sum()
pred_paper = 285 + 2840 * xs
obs("Hall–Petch fit recomputed from the reported grain sizes (78.6, 51.4, 32.5, 51.3 nm) and "
    f"hardness (536, 657, 794, 697 HV): HV = {icpt:.0f} + {slope:.0f} d^-1/2, R2 = {r2:.3f}. The paper "
    "reports 'H = 285 + 2840·d (−1/2) (R 2 = 0.96)', which predicts " +
    ", ".join(f"{p:.0f}" for p in pred_paper) + " HV for the four grain sizes.")

# 9. figure 16
fc = HERE / "figure_comparison.csv"
if fc.exists():
    fr = list(csv.DictReader(open(fc)))
    dpos = max(abs(float(r["figure_2theta"]) - float(r["file_2theta"])) for r in fr)
    drat = max(abs(float(r["figure_ratio"]) - float(r["file_ratio"])) for r in fr)
    obs(f"Figure 16 (from make_overlays.py, figure_comparison.csv): {len(fr)} peaks in four traces. "
        f"Peak apexes read off the figure lie within {dpos:.3f} deg of the files' apexes, and peak "
        f"heights relative to Ni (111) in the same trace within {drat:.3f} (one pixel is about "
        f"{float(fr[0]['ratio_per_pixel']):.4f}).")
    for r in fr:
        print(f"   ({r['panel']}) {r['file']} {r['peak']}: 2-theta figure {r['figure_2theta']} / file "
              f"{r['file_2theta']}; height / Ni (111) figure {r['figure_ratio']} / file {r['file_ratio']}")
