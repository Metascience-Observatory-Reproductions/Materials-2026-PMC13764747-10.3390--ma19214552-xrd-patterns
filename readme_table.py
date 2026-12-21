"""Print the README's published-vs-generated table from compare.csv: the first two rows, the
Ni (111) apex row (2-theta 44.513) and the last row of each file."""
import csv
import math
from pathlib import Path

rows = list(csv.DictReader(open(Path(__file__).resolve().parent / "compare.csv")))
pick = []
for f in ["4521_AlN", "4525_AlN", "4526_AlN", "4528_AlN"]:
    rs = [r for r in rows if r["file"] == f]
    pick += [rs[0], rs[1], next(r for r in rs if r["asc_2theta"] == "44.51336514"), rs[-1]]
print("<table>")
print('<tr><th rowspan="2">file</th><th rowspan="2">row</th><th rowspan="2">draw</th><th rowspan="2">2θ (ASC)</th>'
      '<th colspan="2">.txt intensity</th><th colspan="2">.ASC column 2</th><th colspan="2">.ASC column 3</th></tr>')
print("<tr>" + "<th>published</th><th>generated</th>" * 3 + "</tr>")
for r in pick:
    g1 = math.floor(float(r["txt_intensity_generated"]))
    g2 = f"{float(r['asc_intensity_generated']):.4f}"
    g3 = f"{float(r['asc_column3_generated']):.4f}"
    print(f"<tr><td>{r['file']}</td><td>{r['row']}</td><td>{r['draw']}</td><td>{r['asc_2theta']}</td>"
          f"<td>{r['txt_intensity_published']}</td><td>{g1}</td><td>{r['asc_intensity_published']}</td><td>{g2}</td>"
          f"<td>{r['asc_column3_published']}</td><td>{g3}</td></tr>")
print("</table>")

# per-panel summary of the Figure 16 comparison (figure_comparison.csv, from make_overlays.py)
fc = list(csv.DictReader(open(Path(__file__).resolve().parent / "figure_comparison.csv")))
print()
print("| panel | file | peaks compared | largest 2θ difference (°) | largest height-ratio difference | Ni (111) height (px) |")
print("|---|---|---|---|---|---|")
for p in "abcd":
    rs = [r for r in fc if r["panel"] == p]
    dpos = max(abs(float(r["figure_2theta"]) - float(r["file_2theta"])) for r in rs)
    drat = max(abs(float(r["figure_ratio"]) - float(r["file_ratio"])) for r in rs)
    ni = next(r for r in rs if r["peak"] == "Ni (111)")["figure_height_px"]
    print(f"| ({p}) | {rs[0]['file']}.txt | {len(rs)} | {dpos:.3f} | {drat:.4f} | {ni} |")
