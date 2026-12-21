"""Regenerate the four supplementary XRD patterns of Zhang et al. 2026 (Materials 19, 4552) and
compare every intensity with the published files.

Model (one program, Python's standard `random` module, seed 42, one random.gauss draw per row,
files in the order 4521, 4525, 4526, 4528):

    u = B + H * sum_j r_j * exp(-0.5 * ((x - c_j) / (w_j / 2.355))**2) + S * z
    ASC column 2  = round(u, 4)
    ASC column 3  = round(u - 0.95 * B, 4)
    .txt column 2 = floor(380 * u)

x is the ASC file's 2-theta (5.00636514 + 0.013 * i). Reads xrd_patterns.csv (the published
values), writes compare.csv and exits non-zero unless every intensity is reproduced exactly at its
printed precision.
"""
import csv
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

B = 413.0887363        # flat background (ASC units)
H = 2092.556232        # height of the Ni (111) peak (ASC units)
S = 0.643158688        # standard deviation of the added normal noise (ASC units)
TXT_FACTOR = 380       # .txt intensity = floor(380 * u)
NET_FRACTION = 0.95    # ASC column 3 = u - 0.95 * B

FILES = ["4521_AlN", "4525_AlN", "4526_AlN", "4528_AlN"]
N_ROWS = 5769
X0, STEP = 5.00636514, 0.013

# peak: (name, 2-theta centre, FWHM in file 4521, height relative to Ni (111) in file 4521)
PEAKS = [("AlN (100)", 33.20, 1.125, 0.015),
         ("AlN (002)", 36.02, 1.0, 0.03),
         ("AlN (101)", 37.92, 1.125, 0.012),
         ("Ni (111)", 44.51, 0.35, 1.0),
         ("Ni (200)", 51.85, 0.38, 0.45),
         ("AlN (110)", 59.32, 1.375, 0.006),
         ("Ni (220)", 76.37, 0.45, 0.22)]
# per file: factor on the AlN widths, on the AlN heights, and on the AlN (002) height
WIDTH_FACTOR = [1.0, 0.8, 0.64, 0.52]
HEIGHT_FACTOR = [1.0, 1.4, 1.8, 2.2]
HEIGHT_FACTOR_002 = [1.0, 1.61, 2.43, 3.41]


def peak_sum(x, k):
    total = 0.0
    for name, centre, fwhm, height in PEAKS:
        if name.startswith("AlN"):
            fwhm = fwhm * WIDTH_FACTOR[k]
            height = height * (HEIGHT_FACTOR_002[k] if name == "AlN (002)" else HEIGHT_FACTOR[k])
        total += height * math.exp(-0.5 * ((x - centre) / (fwhm / 2.355)) ** 2)
    return total


def generate():
    random.seed(42)
    out = {}
    for k, f in enumerate(FILES):
        for i in range(N_ROWS):
            x = X0 + STEP * i
            u = B + H * peak_sum(x, k) + S * random.gauss(0, 1)
            out[(f, i + 1)] = (k * N_ROWS + i, x, TXT_FACTOR * u, u, u - NET_FRACTION * B)
    return out


def diff(p, g):
    d = p - g
    return "0" if d == 0 else f"{d:.2e}"


def main():
    gen = generate()
    rows = list(csv.DictReader(open(HERE / "xrd_patterns.csv")))
    cols = [("txt_intensity", "floor"), ("asc_intensity", 4), ("asc_column3", 4)]
    ok = {c: 0 for c, _ in cols}
    per_file = {f: 0 for f in FILES}
    same_text = 0
    out = []
    for r in rows:
        draw, x, *values = gen[(r["file"], int(r["row"]))]
        # the printed text of every column, written the way the files print it
        text = (f"{x:.4f}", str(math.floor(values[0])), f"{x:.8f}", f"{values[1]:.4f}", f"{values[2]:.4f}")
        same_text += text == (r["txt_2theta"], r["txt_intensity"], r["asc_2theta"],
                              r["asc_intensity"], r["asc_column3"])
        rec = {"file": r["file"], "row": r["row"], "draw": draw, "asc_2theta": r["asc_2theta"]}
        row_ok = True
        for (c, rule), g in zip(cols, values):
            p = float(r[c])
            shown = math.floor(g) if rule == "floor" else round(g, rule)
            hit = shown == p
            ok[c] += hit
            row_ok &= hit
            rec[f"{c}_published"] = r[c]
            rec[f"{c}_generated"] = repr(g)
            rec[f"{c}_diff"] = diff(p, g)
        per_file[r["file"]] += row_ok
        out.append(rec)
    with open(HERE / "compare.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)

    n = len(rows)
    print("Python random.seed(42); one random.gauss(0, 1) per row, files 4521 -> 4525 -> 4526 -> 4528")
    for k, f in enumerate(FILES):
        print(f"  {f}: draws {k * N_ROWS}-{(k + 1) * N_ROWS - 1}, {per_file[f]} of {N_ROWS} rows reproduced in all three columns")
    print(f"  .txt intensity = floor(380 u):      {ok['txt_intensity']} of {n}")
    print(f"  .ASC column 2  = round(u, 4):       {ok['asc_intensity']} of {n}")
    print(f"  .ASC column 3  = round(u - 0.95 B, 4): {ok['asc_column3']} of {n}")
    print(f"  rows whose printed text (2-theta and intensities, both files) is identical: {same_text} of {n}")
    total, got = 3 * n, sum(ok.values())
    print(f"{got} of {total} published intensity values reproduced exactly")
    sys.exit(0 if got == total and same_text == n else 1)


if __name__ == "__main__":
    main()
