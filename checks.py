"""Consistency checks that need no random-number generator. Run:  python checks.py

Reads age_iop.csv, py685_cdh5.csv (the published source data, transcribed) and compare.csv
(written by replay.py, for the stream positions only). Quoted numbers are from the paper's
figure legends or from the workbook's own 'pY685 Excel ANOVA' sheet.
"""
import csv
import statistics as st
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
age = list(csv.DictReader(open(HERE / "age_iop.csv", encoding="utf-8")))
py = list(csv.DictReader(open(HERE / "py685_cdh5.csv", encoding="utf-8")))
cmp_ = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
COLS = [("16mmHg", 35.0, 11.0, "40.4 +- 3.4"), ("25mmHg", 5.0, 10.0, "9.6 +- 2.6"), ("45mmHg", 1.0, 3.0, "2.6 +- 0.92")]
cols = {c: np.array([float(r[c]) for r in py]) for c, *_ in COLS}

print("1. pY685 (Fig. 4B): summaries against the legend")
for c, a, b, legend in COLS:
    x = cols[c]
    print(f"   {c}: n={len(x)} mean={x.mean():.2f} SD={x.std(ddof=1):.2f} min={x.min():.3f} max={x.max():.3f}"
          f"   (legend {legend}; uniform on [{a:g}, {a + b:g}] would give mean {a + b / 2:g}, SD {b / 12 ** 0.5:.2f})")
F, p = stats.f_oneway(*cols.values())
print(f"   one-way ANOVA on the 3 columns: F(2,285) = {F:.2f}, p = {p:.3g}"
      "   (legend: F = 6094.9, p = 1.4e-234; workbook 'pY685 Excel ANOVA': F = 6093.4369, p = 1.3968e-234)")

print("2. Every value lies inside the round-number interval [a, a + b]")
for c, a, b, _ in COLS:
    u = (cols[c] - a) / b
    ks = stats.kstest(u, "uniform")
    print(f"   {c}: [{a:g}, {a + b:g}], implied u in [{u.min():.4f}, {u.max():.4f}], "
          f"Kolmogorov-Smirnov test against uniform: D = {ks.statistic:.3f}, p = {ks.pvalue:.2f}")

print("3. IOP-B6 column (AGE IOP E2:E138): decimals and age groups")
b6 = [(int(r["sheet_row"]), r["IOP-B6"], r["AGE_2"]) for r in age]
dec = lambda s: len(s.split(".")[1]) if "." in s else 0
first = [x for x in b6 if x[0] <= 70]
rest = [x for x in b6 if x[0] > 70]
print(f"   rows 2-70: {len(first)} values, decimals {sorted({dec(s) for _, s, _ in first})}; "
      f"rows 71-138: {len(rest)} values, decimals {sorted({dec(s) for _, s, _ in rest})}")
for name, grp in (("rows 2-70", first), ("rows 71-138", rest)):
    ages = {}
    for _, _, a in grp:
        ages[a] = ages.get(a, 0) + 1
    print(f"   AGE_2 (days) in {name}: " + ", ".join(f"{k}: {v}" for k, v in sorted(ages.items(), key=lambda kv: float(kv[0]))))
last2 = max(int(x[0]) for x in first if x[2] == "210")
first210 = min(int(x[0]) for x in first if x[2] == "210")
n210_rest = sum(1 for x in rest if x[2] == "210")
print(f"   AGE_2 is non-decreasing down the sheet: {all(float(a[2]) <= float(b[2]) for a, b in zip(b6, b6[1:]))}; "
      f"the 2-decimal/5-decimal boundary (row 70/71) falls inside the AGE 210 group (rows {first210}-70 and the first {n210_rest} of rows 71-138)")

print("4. IOP summaries against the text (Results, 'FYN null mice have dysregulated AQH outflow and IOP')")
for label, key, stated in (("B6", "IOP-B6", "VAR = 1.6, MAD = 1.06"), ("Fyn", "IOP-Fyn", "VAR = 7, MAD = 1.86")):
    x = np.array([float(r[key]) for r in age])
    mad = np.median(np.abs(x - np.median(x)))
    print(f"   {label}: n={len(x)} mean={x.mean():.2f} SD={x.std(ddof=1):.2f} variance={x.var(ddof=1):.2f} "
          f"median absolute deviation={mad:.2f}   (text: {stated})")
xb = np.array([float(r["IOP-B6"]) for r in age])
xf = np.array([float(r["IOP-Fyn"]) for r in age])
lev = stats.levene(xb, xf, center="median")
print(f"   Levene's test (median-centred): F = {lev.statistic:.1f}, p = {lev.pvalue:.3g}   (text: F = 49.8, p = 1.63e-11)")
print("   the text's variances, MADs and Levene p-value agree with the whole 137-value columns, which include the 69 values of rows 2-70 (Levene F: 49.5 here, 49.8 in the text)")
x1 = np.array([float(s) for _, s, _ in first])
x2 = np.array([float(s) for _, s, _ in rest])
print(f"   B6 rows 2-70: mean {x1.mean():.2f}, SD {x1.std(ddof=1):.2f} (uniform [11.79, 15.96] would give SD {4.17 / 12 ** 0.5:.2f}); "
      f"rows 71-138: mean {x2.mean():.2f}, SD {x2.std(ddof=1):.2f}")
print("   Fig. 8A legend: 'N = 138 eyes. 35 female and 34 male mice' = 69 mice; the workbook has 137 values per genotype column.")

print("5. The same draws feed IOP-B6 and 16mmHg (needs no generator: invert the two linear maps)")
by_pos = {}
for r in cmp_:
    by_pos.setdefault(int(r["stream_position"]), {})[r["column"]] = float(r["published"])
pairs = [(v["IOP-B6"], v["16mmHg"]) for _, v in sorted(by_pos.items()) if "IOP-B6" in v and "16mmHg" in v]
ub = np.array([(a - 11.79) / 4.17 for a, _ in pairs])
u16 = np.array([(b - 35) / 11 for _, b in pairs])
r = np.corrcoef([a for a, _ in pairs], [b for _, b in pairs])[0, 1]
print(f"   {len(pairs)} pairs at stream positions {min(k for k, v in by_pos.items() if len(v) == 2)}-"
      f"{max(k for k, v in by_pos.items() if len(v) == 2)}: Pearson r between the published IOP-B6 and 16mmHg values = {r:.6f}; "
      f"max |u_B6 - u_16mmHg| = {np.abs(ub - u16).max():.4f} (rounding of IOP-B6 to 0.01 allows 0.0012)")
rows_b6 = {int(x["cell"][1:]): x for x in cmp_ if x["column"] == "IOP-B6"}
rows_16 = {int(x["cell"][1:]): x for x in cmp_ if x["column"] == "16mmHg"}
rr = np.corrcoef([float(rows_b6[i]["published"]) for i in range(2, 44)], [float(rows_16[i]["published"]) for i in range(2, 44)])[0, 1]
print(f"   for comparison, the same rows paired by sheet row (IOP-B6 E2:E43 with 16mmHg A2:A43): r = {rr:.3f}")
