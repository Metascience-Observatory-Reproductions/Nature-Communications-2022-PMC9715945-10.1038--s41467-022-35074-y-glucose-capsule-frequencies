"""Consistency checks that need no random-number generator. Run replay.py first: this reads
compare.csv (which blocks of cells replay.py reproduced) and the transcribed published values.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
NAME = "Nature-Communications-2022-PMC9715945-10.1038--s41467-022-35074-y-glucose-capsule-frequencies"
if not (HERE / "compare.csv").exists():
    sys.exit("run `python replay.py` first (it writes compare.csv)")

pub = {}
with open(HERE / f"{NAME}.csv", newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        pub[(r["sheet"], r["column"], int(r["row"]))] = float(r["published"])
cmp_rows = list(csv.DictReader(open(HERE / "compare.csv", newline="", encoding="utf-8")))

# series: sheet, time column, frequency column, IGL column, first data row, label
SERIES = {
    "4b-i": ("Fig. 4b", "A", "B", "Q", 3, "Fig. 4b b-i"),
    "4b-ii": ("Fig. 4b", "C", "D", "S", 3, "Fig. 4b b-ii"),
    "4b-iii": ("Fig. 4b", "E", "F", "U", 3, "Fig. 4b b-iii"),
    "4c": ("Fig. 4c", "A", "B", "C", 2, "Fig. 4c"),
    "4d": ("Fig. 4d", "A", "B", "C", 2, "Fig. 4d"),
}
SUPP = {"4b-i": "Supplementary Fig. 10", "4b-ii": "Supplementary Fig. 11", "4b-iii": "Supplementary Fig. 12",
        "4c": "Supplementary Fig. 13", "4d": "Supplementary Fig. 14"}
CAL = {"4b-i": (69.97, 1.96), "4b-ii": (69.97, 1.96), "4b-iii": (69.97, 1.96), "4c": (74.645, 1.952), "4d": (74.64, 1.952)}


def r5(v):
    return np.floor(np.asarray(v, dtype=float) * 1e5 + 0.5) / 1e5


def col(ser, which):
    sheet, tc, fc, ic, first, _ = SERIES[ser]
    c = {"t": tc, "f": fc, "i": ic}[which]
    rows = sorted(r for (s, cc, r) in pub if s == sheet and cc == c and r >= first)
    return np.array(rows), np.array([pub[(sheet, c, r)] for r in rows])


covered = defaultdict(set)
blocks = defaultdict(list)
for r in cmp_rows:
    if r["column"].endswith("Freq (KHz)") or r["column"].endswith("(kHz)"):
        for ser, (sheet, _, fc, _, _, _) in SERIES.items():
            if r["sheet"] == sheet and r["cell"].startswith(fc) and r["cell"][len(fc):].isdigit() and \
                    r["column"] == {"4b-i": "b-i | Freq (KHz)", "4b-ii": "b-ii | Freq (KHz)", "4b-iii": "b-iii | Freq (KHz)",
                                    "4c": "Frequency (kHz)", "4d": "Freq (kHz)"}[ser]:
                covered[ser].add(int(r["row"]))
                blocks[(ser, r["block"])].append(int(r["row"]))

print("1. Sampling interval and size of each series")
for ser, (sheet, tc, fc, ic, first, label) in SERIES.items():
    rows, t = col(ser, "t")
    _, f = col(ser, "f")
    print(f"   {label}: {len(f)} frequency values, time step {sorted(set(float(x) for x in np.diff(t)))} s, t = {t[0]:.0f} to {t[-1]:.0f} s")

print("2. IGL equals a straight-line calibration of the printed frequency, IGL = (f - f0) / k (rounded to 5 decimals)")
for ser in SERIES:
    rows, f = col(ser, "f")
    rows_i, g = col(ser, "i")
    m = dict(zip(rows_i, g))
    f0, k = CAL[ser]
    pred = r5((f - f0) / k)
    ok = np.array([abs(m[r] - p) < 1e-9 if r in m else False for r, p in zip(rows, pred)])
    near = np.array([abs(m[r] - p) < 1.1e-5 if r in m else False for r, p in zip(rows, pred)])
    print(f"   {SERIES[ser][5]}: f0 = {f0}, k = {k}: {int(ok.sum())} of {len(rows)} rows equal, {int(near.sum())} within 1e-5")
    if ser == "4b-iii":
        pred2 = r5((f - 67.97) / 1.96)
        ok2 = np.array([abs(m[r] - p) < 1e-9 for r, p in zip(rows, pred2)])
        print(f"      with f0 = 67.97 instead: {int(ok2.sum())} rows equal (rows {rows[ok2][0]}-{rows[ok2][-1]}); "
              f"f0 = 69.97 holds for rows {rows[ok][0]}-{rows[ok][-1]} only")

print("3. Frequency counter lattice: printed frequency x G is an integer count (4b-i G = 896, 4b-ii G = 937.7)")
for ser, G in (("4b-i", 896.0), ("4b-ii", 937.7)):
    _, f = col(ser, "f")
    dev = np.abs(f * G - np.round(f * G))
    print(f"   {SERIES[ser][5]}: {int((dev < 0.005 * 1.01).sum())} of {len(f)} values lie within 0.005 counts of an integer "
          f"(chance level for a continuous value: about {2 * 0.005 * 1.01 * 100:.0f}%)")

uncovered_cols = {}
print("4. Rows inside reproduced blocks and the rest of each series")
for ser, (sheet, tc, fc, ic, first, label) in SERIES.items():
    rows, f = col(ser, "f")
    _, t = col(ser, "t")
    tm = dict(zip(rows, t))
    cov = np.array([r in covered[ser] for r in rows])
    print(f"   {label}: {int(cov.sum())} of {len(rows)} frequency cells are in reproduced blocks")
    for (s, b), rr in sorted(blocks.items()):
        if s == ser:
            print(f"      block {b}: rows {min(rr)}-{max(rr)} ({len(rr)} cells), t = {tm[min(rr)] / 60:.1f}-{tm[max(rr)] / 60:.1f} min")
    i = 0
    unc = []
    while i < len(rows):
        if not cov[i]:
            j = i
            while j < len(rows) and not cov[j]:
                j += 1
            unc.append((i, j))
            i = j
        else:
            i += 1
    for a, b in unc:
        seg = f[a:b]
        if b - a >= 8:
            uncovered_cols[f"{ser}_rows{rows[a]}-{rows[b - 1]}"] = seg
        d = np.diff(seg)
        shape = "non-decreasing" if len(d) and (d >= 0).all() else ("non-increasing" if len(d) and (d <= 0).all() else "irregular")
        print(f"      not reproduced: rows {rows[a]}-{rows[b - 1]} ({b - a} cells, t = {tm[rows[a]] / 60:.1f}-{tm[rows[b - 1]] / 60:.1f} min), "
              f"{seg.min():.3f}-{seg.max():.3f} kHz, {shape}" + (f" (monotone steps {100 * np.mean(d >= 0):.0f}% up)" if len(d) and shape == "irregular" else ""))

print("5. Reproduced blocks look like uniform noise: sd against width/sqrt(12), lag-1 autocorrelation")
for (ser, b), rr in sorted(blocks.items()):
    sheet, tc, fc, ic, first, label = SERIES[ser]
    if len(rr) < 10:
        continue
    v = np.array([pub[(sheet, fc, r)] for r in sorted(rr)])
    sd_u = (v.max() - v.min()) / np.sqrt(12)
    ac = np.corrcoef(v[:-1], v[1:])[0, 1]
    print(f"   {b} {label}: n = {len(v)}, range {v.min():.3f}-{v.max():.3f}, sd {v.std():.3f} (uniform {sd_u:.3f}), lag-1 autocorrelation {ac:+.2f}")

(HERE / "screen").mkdir(exist_ok=True)
with open(HERE / "screen" / "uncovered_runs.csv", "w", newline="") as fh:    # input for `rngdetect screen`
    w = csv.writer(fh)
    w.writerow(list(uncovered_cols))
    for i in range(max(len(v) for v in uncovered_cols.values())):
        w.writerow([repr(float(v[i])) if i < len(v) else "" for v in uncovered_cols.values()])
print(f"   wrote screen/uncovered_runs.csv ({len(uncovered_cols)} runs of 8 or more cells that no block reproduces)")

print("6. Fig. 4d: the last rows repeat the same 37 values")
f4d = {r: pub[("Fig. 4d", "B", r)] for r in range(2, 3963)}
print(f"   rows 3817-3853 equal rows 3780-3816 cell for cell: {sum(f4d[r + 37] == f4d[r] for r in range(3780, 3817))} of 37")
print(f"   rows 3780-3962 take {len(set(f4d[r] for r in range(3780, 3963)))} distinct values in 183 rows")

print("7. Supplementary Figs. 10-14 repeat the Fig. 4 frequency columns")
for ser, sheet in SUPP.items():
    s0, tc, fc, ic, first, label = SERIES[ser]
    a = [pub[(s0, fc, r)] for r in sorted(r for (s, c, r) in pub if s == s0 and c == fc and r >= first)]
    b = [pub[(sheet, "B", r)] for r in sorted(r for (s, c, r) in pub if s == sheet and c == "B" and r >= 3)]
    print(f"   {sheet} column B vs {label}: {len(b)} values, identical: {a == b}")

print("8. Numbers the text gives, from the published values")
for ser in ("4c",):
    rows, g = col(ser, "i")
    gm = dict(zip(rows, g))
    for b, lab in (("S12", "baseline"), ("S13", "plateau after the 30 mM dose"), ("S14", "plateau after the 60 mM dose")):
        rr = blocks[(ser, b)]
        print(f"   Fig. 4c {lab} ({b}): mean IGL {np.mean([gm[r] for r in rr]):.2f} mM")
for ser in SERIES:
    _, g = col(ser, "i")
    print(f"   {SERIES[ser][5]}: {int((g < 0).sum())} of {len(g)} IGL values are negative (minimum {g.min():.2f} mM)")
for ser in ("4b-i", "4b-ii", "4b-iii"):
    rows, g = col(ser, "i")
    _, t = col(ser, "t")
    g = np.array(g)
    print(f"   {SERIES[ser][5]}: mean IGL t < 30 min {g[t < 1800].mean():.2f} mM; t >= 90 min {g[t >= 5400].mean():.2f} mM")

kit = HERE / "rngdetect_replay_kit" / "published_values.csv"
if kit.exists():
    import re
    tot = inn = 0
    cells = {(r["sheet"], r["cell"]) for r in cmp_rows}
    for r in csv.DictReader(open(kit, newline="", encoding="utf-8")):
        m = re.search(r"\[(Fig\. 4[bcd])\] (\w+)$", r["location"])
        if m:
            tot += 1
            inn += (m.group(1), m.group(2)) in cells
    print(f"9. The automatically generated kit (rngdetect_replay_kit/) lists {tot} cells of Fig. 4b-d; {inn} of them are inside the blocks of replay.py")

print("10. IGL computed from the unrounded generated frequency instead of the printed one")
IGLNAME = {"4b-i": "b-i | IGL (mM)", "4b-ii": "b-ii | IGL (mM)", "4b-iii": "b-iii | IGL (mM)", "4c": "IGL (mM)", "4d": "IGL (mM)"}
gen_f = {(r["sheet"], r["cell"]): float(r["generated"]) for r in cmp_rows if "IGL" not in r["column"]}
tot_n = tot_ok = 0
for ser, (sheet, tc, fc, ic, first, label) in SERIES.items():
    f0, k = CAL[ser]
    n = ok = 0
    for r in cmp_rows:
        if r["sheet"] == sheet and r["column"] == IGLNAME[ser]:
            f_un = gen_f[(sheet, fc + r["row"])]
            f0r = 67.97 if (ser == "4b-iii" and int(r["row"]) >= 981) else f0
            n += 1
            ok += abs(float(r["published"]) - r5((f_un - f0r) / k)) < 1e-9
    tot_n += n
    tot_ok += ok
    print(f"   {label}: {ok} of {n} IGL cells equal")
print(f"   all series: {tot_ok} of {tot_n} (with the printed, rounded frequency replay.py gets all but 13)")
print("11. IGL cells that are not the calibration of their row's printed frequency")
for ser in SERIES:
    rows, f = col(ser, "f")
    rows_i, g = col(ser, "i")
    m = dict(zip(rows_i, g))
    f0, k = CAL[ser]
    if ser == "4b-iii":
        pred = np.where(rows >= 981, r5((f - 67.97) / k), r5((f - f0) / k))
    else:
        pred = r5((f - f0) / k)
    bad = [(int(r), m[r], float(p)) for r, p in zip(rows, pred) if r in m and abs(m[r] - p) > 1e-9]
    if bad:
        print(f"   {SERIES[ser][5]}: {len(bad)} cells, e.g. " + "; ".join(f"row {r}: printed {a}, calibration {b:.5f}" for r, a, b in bad[:6]))
