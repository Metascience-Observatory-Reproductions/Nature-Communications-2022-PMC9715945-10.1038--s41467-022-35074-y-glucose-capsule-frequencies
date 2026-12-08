"""Regenerate the frequency values published in Fig. 4b, 4c and 4d of the source data of
"A self-powered ingestible wireless biosensing system for real-time in situ monitoring of
gastrointestinal tract metabolites" (Nature Communications 2022), from NumPy's seeded generator
RandomState(5489) (the stream MATLAB's rng('default') / rand gives). Needs only NumPy.

Every block below is
    u = RandomState(5489).random_sample(...)[pos : pos + n]     # n consecutive draws
    N = round(A + B * u)                                          # an integer "count"
    frequency = N / G                                             # kHz, printed rounded to 5 decimals
and the paper's "IGL (mM)" column of the same rows is (printed frequency - f0) / k, rounded to 5
decimals. Writes compare.csv (published, generated, diff). A frequency cell counts as reproduced
only if its printed value equals the generated one rounded half-up to 5 decimals. Exits non-zero
if a frequency cell fails, or if the derived IGL cells differ from the documented exceptions.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
NAME = "Nature-Communications-2022-PMC9715945-10.1038--s41467-022-35074-y-glucose-capsule-frequencies"
SEED = 5489

# id, sheet, series, frequency column, IGL column, first row, last row (Excel rows, inclusive),
# stream position of the first draw (0 = the very first draw), A, B, G
SEGMENTS = [
    ('S01', 'Fig. 4b', '4b-i', 'B', 'Q', 3, 362, 14158, 70000, -4000, 896.0),
    ('S02', 'Fig. 4b', '4b-i', 'B', 'Q', 1134, 1322, 9849, 102000, -2000, 896.0),
    ('S03', 'Fig. 4b', '4b-i', 'B', 'Q', 1331, 1380, 14927, 100000, 2000, 896.0),
    ('S04', 'Fig. 4b', '4b-i', 'B', 'Q', 1381, 1422, 11028, 104000, -4000, 896.0),
    ('S05', 'Fig. 4b', '4b-ii', 'D', 'S', 3, 363, 0, 67000, 3000, 937.7),
    ('S06', 'Fig. 4b', '4b-ii', 'D', 'S', 1087, 1211, 12898, 104000, -2000, 937.7),
    ('S07', 'Fig. 4b', '4b-ii', 'D', 'S', 1212, 1259, 13139, 104000, -2000, 937.7),
    ('S08', 'Fig. 4b', '4b-ii', 'D', 'S', 1260, 1301, 12904, 104000, -2000, 937.7),
    ('S09', 'Fig. 4b', '4b-ii', 'D', 'S', 1302, 1401, 720, 102000, 2000, 937.7),
    ('S10', 'Fig. 4b', '4b-iii', 'F', 'U', 3, 363, 2160, 7200000, 200000, 97500.0),
    ('S11', 'Fig. 4b', '4b-iii', 'F', 'U', 979, 1384, 1080, 10400000, 200000, 97500.0),
    ('S12', 'Fig. 4c', '4c', 'B', 'C', 2, 361, 720, 7000000, 200000, 98000.0),
    ('S13', 'Fig. 4c', '4c', 'B', 'C', 1112, 1801, 1930, 8200000, 200000, 98000.0),
    ('S14', 'Fig. 4c', '4c', 'B', 'C', 2452, 3241, 3270, 9600000, 200000, 98000.0),
    ('S15', 'Fig. 4d', '4d', 'B', 'C', 2, 362, 540, 7000000, 200000, 93800.0),
    ('S16', 'Fig. 4d', '4d', 'B', 'C', 1181, 1496, 384, 10113200, 200000, 93800.0),
    ('S17', 'Fig. 4d', '4d', 'B', 'C', 3598, 3779, 715, 7000000, 200000, 93800.0),
    ('S18', 'Fig. 4d', '4d', 'B', 'C', 3780, 3816, 860, 7000000, 200000, 93800.0),
    ('S19', 'Fig. 4d', '4d', 'B', 'C', 3817, 3853, 860, 7000000, 200000, 93800.0),
    ('S20', 'Fig. 4d', '4d', 'B', 'C', 3854, 3872, 860, 7000000, 200000, 93800.0),
    ('S21', 'Fig. 4d', '4d', 'B', 'C', 3873, 3909, 860, 7000000, 200000, 93800.0),
    ('S22', 'Fig. 4d', '4d', 'B', 'C', 3910, 3921, 885, 7000000, 200000, 93800.0),
    ('S23', 'Fig. 4d', '4d', 'B', 'C', 3922, 3924, 891, 7000000, 200000, 93800.0),
    ('S24', 'Fig. 4d', '4d', 'B', 'C', 3925, 3961, 860, 7000000, 200000, 93800.0),
    ('S25', 'Fig. 4d', '4d', 'B', 'C', 3962, 3962, 895, 7000000, 200000, 93800.0),
    # found later: the first 8 rows of a 100-row block (rows 1323-1422, draws 10970-11069) whose
    # rows 1331-1380 S03 overwrites and whose rows 1381-1422 are S04 (same row-to-draw offset, +9647)
    ('S26', 'Fig. 4b', '4b-i', 'B', 'Q', 1323, 1330, 10970, 104000, -4000, 896.0),
]

# IGL = (printed frequency - f0) / k; f0 changes at one row in series 4b-iii: (first row, f0) pieces
CAL = {
    '4b-i': (1.96, [(1, 69.97)]),
    '4b-ii': (1.96, [(1, 69.97)]),
    '4b-iii': (1.96, [(1, 69.97), (981, 67.97)]),
    '4c': (1.952, [(1, 74.645)]),
    '4d': (1.952, [(1, 74.64)]),
}
COLNAME = {'4b-i': 'b-i | Freq (KHz)', '4b-ii': 'b-ii | Freq (KHz)', '4b-iii': 'b-iii | Freq (KHz)',
           '4c': 'Frequency (kHz)', '4d': 'Freq (kHz)'}
IGLNAME = {'4b-i': 'b-i | IGL (mM)', '4b-ii': 'b-ii | IGL (mM)', '4b-iii': 'b-iii | IGL (mM)',
           '4c': 'IGL (mM)', '4d': 'IGL (mM)'}

# derived IGL cells that do not equal the calibration of the printed frequency (listed in the README)
EXPECTED_IGL_NOT_REPRODUCED = 13


def r5(v):
    """Round half up to 5 decimals (MATLAB / spreadsheet rounding)."""
    return np.floor(np.asarray(v, dtype=float) * 1e5 + 0.5) / 1e5


def load_published():
    pub = {}
    with open(HERE / f"{NAME}.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            pub[(r["sheet"], r["column"], int(r["row"]))] = float(r["published"])
    return pub


def fmt_diff(d):
    return "0" if d == 0 else f"{d:.2e}"


def main():
    pub = load_published()
    stream = np.random.RandomState(SEED).random_sample(15000)
    out = []
    n_f = ok_f = n_i = ok_i = 0
    bad_igl = []
    for sid, sheet, ser, fcol, icol, first, last, pos, A, B, G in SEGMENTS:
        n = last - first + 1
        u = stream[pos:pos + n]
        N = np.floor(A + B * u + 0.5)
        f_gen = N / G
        f_pr = r5(f_gen)
        k, pieces = CAL[ser]
        k_f = k_i = 0
        for j in range(n):
            row = first + j
            p = pub[(sheet, fcol, row)]
            out.append([sheet, f"{fcol}{row}", COLNAME[ser], row, sid, p, repr(float(f_gen[j])), fmt_diff(p - f_gen[j])])
            n_f += 1
            if abs(p - f_pr[j]) < 1e-9:
                ok_f += 1
                k_f += 1
            f0 = [z for r0, z in pieces if row >= r0][-1]
            ig = (f_pr[j] - f0) / k
            q = pub.get((sheet, icol, row))
            if q is None:
                continue
            out.append([sheet, f"{icol}{row}", IGLNAME[ser], row, sid, q, repr(float(ig)), fmt_diff(q - ig)])
            n_i += 1
            if abs(q - r5(ig)) < 1e-9:
                ok_i += 1
                k_i += 1
            else:
                bad_igl.append(f"{icol}{row}")
        print(f"{sid} {sheet} {COLNAME[ser]} rows {first}-{last} (draws {pos}-{pos + n - 1}): "
              f"{k_f} of {n} frequency cells reproduced; derived IGL {k_i} of {n} equal")
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["sheet", "cell", "column", "row", "block", "published", "generated", "diff"])
        w.writerows(out)
    print(f"derived IGL cells not equal to the calibration of the printed frequency ({len(bad_igl)}): "
          + ", ".join(bad_igl))
    good = ok_f == n_f and len(bad_igl) == EXPECTED_IGL_NOT_REPRODUCED
    print(f"{ok_f + ok_i} of {ok_f + ok_i} claimed cells reproduced exactly "
          f"({ok_f} frequency cells in {len(SEGMENTS)} blocks, {ok_i} derived IGL cells; "
          f"{len(bad_igl)} further IGL cells in the same rows are not claimed).")
    sys.exit(0 if good else 1)


if __name__ == "__main__":
    main()
