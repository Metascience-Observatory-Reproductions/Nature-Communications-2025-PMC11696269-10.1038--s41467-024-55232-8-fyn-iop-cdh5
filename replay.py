"""Regenerate source-data values of PMC11696269 from R's set.seed(42); runif(...), with NumPy only.

Paper: "FYN regulates aqueous humor outflow and IOP through the phosphorylation of VE-CADHERIN",
Nature Communications 2025, 16:51. https://doi.org/10.1038/s41467-024-55232-8
Source data: 41467_2024_55232_MOESM4_ESM.xlsx (transcribed in age_iop.csv and py685_cdh5.csv).

The stream is R's default generator, set.seed(42) then runif(). R scrambles the seed before
loading the Mersenne Twister, so the script reproduces that scrambling (R's RNG.c, Randomize())
and then reads raw 32-bit outputs from NumPy's MT19937 and scales them by 2^-32 (R's MT_genrand).
`u[k]` below is the k-th runif() draw, counting from 0 (R's `runif(n)[k + 1]`).

Recipe (stream positions are positions in u):
  IOP-B6 (sheet AGE IOP, E2:E70, 69 values)  = round(11.79 + 4.17 * u[p], 2)
        rows E2:E43  -> p = 5470 ... 5511
        rows E44:E56 -> p = 5526 ... 5538
        rows E57:E70 -> p = 5512 ... 5525
  16mmHg (sheet pY685CDH5 -CDH5, A2:A97)     = round(35 + 11 * u[p], 5), p = 5497 ... 5592
  25mmHg (B2:B97)                            = round( 5 + 10 * u[p], 6), p = 5593 ... 5688
  45mmHg (C2:C97)                            = round( 1 +  3 * u[p], 6), p = 5689 ... 5784

Draws 5497 ... 5538 (42 of them) feed both an IOP-B6 value and a 16mmHg value.

Run:  python replay.py   (needs only numpy; writes compare.csv; exits non-zero on any mismatch)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SEED = 42


def r_runif(seed, n):
    """The first n values of R's set.seed(seed); runif(n), as floats."""
    s = seed & 0xFFFFFFFF
    for _ in range(50):                                   # R: initial scrambling of the seed
        s = (69069 * s + 1) & 0xFFFFFFFF
    i_seed = []
    for _ in range(625):                                  # R: 625 words, the first one is overwritten
        s = (69069 * s + 1) & 0xFFFFFFFF
        i_seed.append(s)
    key = np.array(i_seed[1:], dtype=np.uint32)           # 624 state words
    bg = np.random.MT19937()
    bg.state = {"bit_generator": "MT19937", "state": {"key": key, "pos": 624}}   # R: dummy[0] = 624
    raw = bg.random_raw(n).astype(np.float64)
    u = raw * 2.3283064365386963e-10                      # R: MT_genrand() = genrand * 2^-32
    return np.clip(u, 0.5 * 2.328306437080797e-10, 1 - 0.5 * 2.328306437080797e-10)   # R: fixup()


u = r_runif(SEED, 5785)


def b6_position(sheet_row):
    if 2 <= sheet_row <= 43:
        return 5470 + sheet_row - 2
    if 44 <= sheet_row <= 56:
        return 5526 + sheet_row - 44
    if 57 <= sheet_row <= 70:
        return 5512 + sheet_row - 57
    return None


PY685 = [("16mmHg", 35.0, 11.0, 5497, 5), ("25mmHg", 5.0, 10.0, 5593, 6), ("45mmHg", 1.0, 3.0, 5689, 6)]

out = []
tally = {}


def compare(block, sheet, cell, column, pos, a, b, decimals, published_text):
    g = a + b * float(u[pos])
    pub = float(published_text)
    ok = float(f"{g:.{decimals}f}") == pub
    d = pub - g
    out.append({"sheet": sheet, "cell": cell, "column": column, "stream_position": pos,
                "published": published_text, "generated": repr(g),
                "diff": "0" if d == 0 else f"{d:.2e}"})
    k = tally.setdefault(block, [0, 0])
    k[0] += ok
    k[1] += 1


with open(HERE / "age_iop.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        row = int(r["sheet_row"])
        pos = b6_position(row)
        if pos is not None:
            compare("IOP-B6 rows E2:E70 (2 decimals)", "AGE IOP", f"E{row}", "IOP-B6", pos, 11.79, 4.17, 2, r["IOP-B6"])

with open(HERE / "py685_cdh5.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
for col, a, b, start, dec in PY685:
    for i, r in enumerate(rows):
        row = int(r["sheet_row"])
        letter = "ABC"[[c[0] for c in PY685].index(col)]
        compare(f"{col} (pY685CDH5 -CDH5)", "pY685CDH5 -CDH5", f"{letter}{row}", col, start + i, a, b, dec, r[col])

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

ok = n = 0
for block, (k_ok, k_n) in tally.items():
    print(f"{block}: {k_ok} of {k_n} cells reproduced")
    ok += k_ok
    n += k_n
print(f"\n{ok} of {n} cells reproduced")
sys.exit(0 if ok == n else 1)
