"""Transcribe the supplementary XRD files into xrd_patterns.csv.

Reads the eight files of materials-19-04552-s001.zip (folder Ni-AlNXRD/), unpacked under
sources/supp/Ni-AlNXRD/ (sources/ is not part of the repository; download the zip from
https://www.mdpi.com/article/10.3390/ma19214552/s1 or the PMC Open Access copy). Each .txt file has a
one-line header ("?") and two columns (2-theta, intensity); each .ASC file has three columns
(2-theta, intensity, a second intensity column). The values are copied as printed.
"""
import csv
from pathlib import Path

SRC = Path(__file__).resolve().parent / "sources" / "supp" / "Ni-AlNXRD"
FILES = ["4521_AlN", "4525_AlN", "4526_AlN", "4528_AlN"]

with open(Path(__file__).resolve().parent / "xrd_patterns.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["file", "row", "txt_2theta", "txt_intensity", "asc_2theta", "asc_intensity", "asc_column3"])
    for f in FILES:
        txt = (SRC / f"{f}.txt").read_text().split("\n")[1:]
        txt = [line.split() for line in txt if line.strip()]
        asc = [line.split() for line in (SRC / f"{f}.ASC").read_text().split("\n") if line.strip()]
        assert len(txt) == len(asc) == 5769
        for i, (t, a) in enumerate(zip(txt, asc), start=1):
            w.writerow([f, i, t[0], t[1], a[0], a[1], a[2]])
print("wrote xrd_patterns.csv")
