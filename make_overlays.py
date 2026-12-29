"""Compare Figure 16 of the article with the four supplementary XRD files.

Figure 16 is a raster image in the article PDF (sources/10.3390--ma19214552.pdf, page 19). Its
y axis is 'Diffraction Intensity (a.u.)' with no tick values, so the figure can only be compared
on scale-free quantities:
  - the 2-theta of each peak apex, using the x-axis calibration from the labelled ticks 30 and 70;
  - each peak's height above the trace's own flat baseline divided by the Ni (111) height of the
    same trace (a ratio, independent of the unknown y scale).
The same two quantities are computed from xrd_patterns.csv. Writes figure_comparison.csv and
overlays/figure_16_overlay.png (left: the figure as published; right: the four files replotted
with the same x range, order and colours).
"""
import csv
from pathlib import Path

import fitz  # PyMuPDF
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--ma19214552.pdf"
PAGE = 18                     # 0-based: page 19 holds Figure 16

# x-axis calibration, measured on the embedded image (2601 x 2078 px): the tick marks under the
# axis labelled "30" and "70" are centred at these pixel columns.
TICK30_PX, TICK70_PX = 182.5, 2060.5
# the four traces: colour in the image, and a pixel row on the flat part of each baseline
TRACES = [("a", "4521_AlN", (228, 6, 6), 522),
          ("b", "4525_AlN", (128, 23, 129), 928),
          ("c", "4526_AlN", (12, 12, 159), 1335),
          ("d", "4528_AlN", (3, 3, 3), 1743)]
PEAKS = [("AlN (100)", 32.6, 33.8), ("AlN (002)", 35.6, 36.5), ("AlN (101)", 37.5, 38.4),
         ("Ni (111)", 44.0, 45.0), ("Ni (200)", 51.3, 52.4), ("AlN (110)", 58.5, 60.2),
         ("Ni (220)", 75.8, 77.0)]
FLAT = (62.0, 74.0)           # baseline region used for both the figure and the files


def px(t):
    return TICK30_PX + (t - 30) * (TICK70_PX - TICK30_PX) / 40


def deg(p):
    return 30 + (p - TICK30_PX) * 40 / (TICK70_PX - TICK30_PX)


def load_image():
    doc = fitz.open(PDF)
    xref = doc[PAGE].get_images()[0][0]
    pix = fitz.Pixmap(doc, xref)
    if pix.n != 3:
        pix = fitz.Pixmap(fitz.csRGB, pix)
    return np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3).astype(float)


def trace_top(im, colour, base_row):
    """Per pixel column: top edge of the lowest run of the trace's colour above its baseline
    (the lowest run, so the marker triangles drawn above trace (a) are ignored)."""
    match = np.sqrt(((im - np.array(colour)) ** 2).sum(2)) < 90
    top = np.full(im.shape[1], np.nan)
    for c in range(int(px(30)) + 6, int(px(80)) - 4):
        ys = np.where(match[base_row - 400:base_row + 8, c])[0] + base_row - 400
        if len(ys) == 0:
            continue
        runs = np.split(ys, np.where(np.diff(ys) > 1)[0] + 1)
        top[c] = runs[-1][0]
    return top


def figure_peaks(im):
    out = {}
    for panel, f, colour, base_row in TRACES:
        top = trace_top(im, colour, base_row)
        flat = top[int(px(FLAT[0])):int(px(FLAT[1]))]
        base = np.nanmedian(flat)
        res = {}
        for name, lo, hi in PEAKS:
            cols = np.arange(int(px(lo)), int(px(hi)))
            t = top[cols]
            best = np.nanmin(t)
            res[name] = (deg(cols[t == best].mean()), base - best)
        out[panel] = res
    return out


def file_peaks(rows):
    out = {}
    for panel, f, _, _ in TRACES:
        x = np.array([float(r["asc_2theta"]) for r in rows if r["file"] == f])
        y = np.array([float(r["txt_intensity"]) for r in rows if r["file"] == f])
        base = np.median(y[(x >= FLAT[0]) & (x <= FLAT[1])])
        res = {}
        for name, lo, hi in PEAKS:
            m = (x >= lo) & (x <= hi)
            j = np.argmax(y[m])
            res[name] = (x[m][j], y[m][j] - base)
        out[panel] = (x, y, base, res)
    return out


def main():
    im = load_image()
    rows = list(csv.DictReader(open(HERE / "xrd_patterns.csv")))
    fig_p = figure_peaks(im)
    file_p = file_peaks(rows)

    table = []
    for panel, f, _, _ in TRACES:
        fni = fig_p[panel]["Ni (111)"][1]
        dni = file_p[panel][3]["Ni (111)"][1]
        for name, _, _ in PEAKS:
            table.append({"panel": panel, "file": f, "peak": name,
                          "figure_2theta": f"{fig_p[panel][name][0]:.3f}",
                          "file_2theta": f"{file_p[panel][3][name][0]:.3f}",
                          "figure_height_px": f"{fig_p[panel][name][1]:.0f}",
                          "figure_ratio": f"{fig_p[panel][name][1] / fni:.4f}",
                          "file_ratio": f"{file_p[panel][3][name][1] / dni:.4f}",
                          "ratio_per_pixel": f"{1 / fni:.4f}"})
    with open(HERE / "figure_comparison.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(table[0]))
        w.writeheader()
        w.writerows(table)
    dpos = max(abs(float(r["figure_2theta"]) - float(r["file_2theta"])) for r in table)
    drat = max(abs(float(r["figure_ratio"]) - float(r["file_ratio"])) for r in table)
    print(f"{len(table)} peaks: largest 2-theta difference {dpos:.3f} deg, "
          f"largest height-ratio difference {drat:.4f} (1 px = {table[0]['ratio_per_pixel']})")

    # ---- the image: published figure | replot from the files
    H, W, _ = im.shape
    fig, axes = plt.subplots(1, 2, figsize=(16, 6.6), gridspec_kw={"width_ratios": [W / H, 1.25]})
    axes[0].imshow(im.astype(np.uint8))
    axes[0].set_axis_off()
    axes[0].set_title("Figure 16 as published", fontsize=11)
    ax = axes[1]
    offset = 1.15e6
    for k, (panel, f, colour, _) in enumerate(TRACES):
        x, y, base, _ = file_p[panel]
        m = (x >= 30) & (x <= 80)
        ax.plot(x[m], y[m] - base + (3 - k) * offset, color=np.array(colour) / 255, lw=0.9)
        ax.text(64.0, (3 - k) * offset + 0.35e6, f"({panel}) {f}.txt", color=np.array(colour) / 255,
                fontsize=10, fontweight="bold")
    ax.set_xlim(30, 80)
    ax.set_xlabel("2θ (°)")
    ax.set_ylabel(".txt intensity − background (traces offset by 1.15 million)")
    ax.set_yticks([])
    ax.set_title(f"Replotted from 4521/4525/4526/4528_AlN.txt (all values reproduced by replay.py)\n"
                 f"{len(table)} of {len(table)} peaks: apex within {dpos:.3f}° and height ratio "
                 f"within {drat:.3f} of the published traces", fontsize=10)
    fig.suptitle("Fig. 16: the supplementary XRD files and the published patterns", fontsize=12)
    fig.tight_layout()
    (HERE / "overlays").mkdir(exist_ok=True)
    fig.savefig(HERE / "overlays" / "figure_16_overlay.png", dpi=110)
    print("wrote overlays/figure_16_overlay.png and figure_comparison.csv")


if __name__ == "__main__":
    main()
