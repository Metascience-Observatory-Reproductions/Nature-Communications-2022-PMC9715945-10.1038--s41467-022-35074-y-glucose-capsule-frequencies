"""How the generated blocks sit in the Fig. 4b-d frequency series. Needs NumPy (and matplotlib for
overlays/block_map.png). Reads the transcribed published values and the block table of replay.py.

1. Point-to-point noise inside the blocks and in the rows between them.
2. Each block edge: its time, and where the neighbouring curve meets the block's band [A/G, (A+B)/G].
3. Copy-pasted runs: stretches whose consecutive differences repeat another stretch exactly.
4. The typed ramp at the end of the Fig. 4d rise.
5. Which stream draws each block uses, sorted by draw (shared and adjacent windows).
6. S26 and S04: one 100-row block with S03 pasted over its middle.
"""
import csv
from collections import defaultdict
from pathlib import Path

import numpy as np

from replay import NAME, SEGMENTS

HERE = Path(__file__).resolve().parent
SERIES = {"4b-i": ("Fig. 4b", "A", "B", 3), "4b-ii": ("Fig. 4b", "C", "D", 3), "4b-iii": ("Fig. 4b", "E", "F", 3),
          "4c": ("Fig. 4c", "A", "B", 2), "4d": ("Fig. 4d", "A", "B", 2)}
DOSES = {"4b-i": "30", "4b-ii": "30", "4b-iii": "30", "4c": "30 and 150", "4d": "30 (glucose) and 120 (saline)"}

pub = {}
with open(HERE / f"{NAME}.csv", newline="", encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        pub[(r["sheet"], r["column"], int(r["row"]))] = float(r["published"])

S = {}            # series -> rows, t (s), f (kHz), block id per row ("" between blocks)
for ser, (sheet, tc, fc, first) in SERIES.items():
    rows = np.array(sorted(r for (s, c, r) in pub if s == sheet and c == fc and r >= first))
    lab = np.array([""] * len(rows), dtype=object)
    for sid, sh, se, _, _, a, b, *_ in SEGMENTS:
        if se == ser:
            lab[(rows >= a) & (rows <= b)] = sid
    S[ser] = (rows, np.array([pub[(sheet, tc, r)] for r in rows]), np.array([pub[(sheet, fc, r)] for r in rows]), lab)
SEG = {s[0]: s for s in SEGMENTS}

print("1. Point-to-point noise, sd(f[i+1] - f[i]) / sqrt(2), kHz")
for ser, (rows, t, f, lab) in S.items():
    d = np.diff(f)
    same = lab[1:] == lab[:-1]
    inb, out = same & (lab[1:] != ""), same & (lab[1:] == "")
    print(f"   {ser:6}: inside blocks {d[inb].std() / np.sqrt(2):.3f} ({inb.sum()} steps); "
          f"between blocks {d[out].std() / np.sqrt(2):.3f} ({out.sum()} steps)")

print("2. Block edges (doses in the text at t = 30 min, plus 150 min in Fig. 4c, 120 min in Fig. 4d)")
for ser, (rows, t, f, lab) in S.items():
    print(f"   {ser} (doses at t = {DOSES[ser]} min)")
    for i in range(1, len(rows)):
        if lab[i] == lab[i - 1]:
            continue
        a, b = lab[i - 1] or "curve", lab[i] or "curve"
        line = f"      row {rows[i]:5}, t = {t[i] / 60:6.2f} min: {a} -> {b}"
        if "curve" in (a, b):
            sid = b if a == "curve" else a
            A, B, G = SEG[sid][8:11]
            lo, hi = sorted((A / G, (A + B) / G))
            v = f[i - 1] if a == "curve" else f[i]
            edge, name = (lo, "bottom") if a == "curve" else (hi, "top")
            line += f"; curve {'ends' if a == 'curve' else 'starts'} at {v:.3f}, {v - edge:+.3f} kHz from the band's {name} ({edge:.3f})"
        print(line)

print("3. Copy-pasted runs: 5 or more cells whose 4 or more consecutive differences equal another run's exactly")
K = 4
for ser, (rows, t, f, lab) in S.items():
    n = np.round(f * 1e5).astype(np.int64)
    d = np.diff(n)
    where = defaultdict(list)
    for i in range(len(d) - K + 1):
        key = tuple(d[i:i + K])
        if any(key):
            where[key].append(i)
    pairs = defaultdict(set)                 # (lag) -> start indices of matching windows
    for idx in where.values():
        if 2 <= len(idx) <= 12:
            for x in idx:
                for y in idx:
                    if y > x:
                        pairs[y - x].add(x)
    runs = []
    for lag, st in pairs.items():
        st = sorted(st)
        a = p = st[0]
        for x in st[1:] + [None]:
            if x is not None and x == p + 1:
                p = x
                continue
            runs.append((p - a + K + 1, a, lag))
            if x is not None:
                a = p = x
    keep = []                               # longest first; list each copied (target) stretch once
    for ln, a, lag in sorted(runs, key=lambda z: (-z[0], z[1])):
        lo, hi = a + lag, a + lag + ln
        if ln >= 8 and not any(lo >= k_lo and hi <= k_hi for _, _, _, k_lo, k_hi in keep):
            keep.append((ln, a, lag, lo, hi))
    for ln, a, lag, lo, hi in sorted(keep, key=lambda z: z[3]):
        place = lambda j: lab[j] or "curve"
        print(f"   {ser:6} rows {rows[lo]}-{rows[hi - 1]} ({place(lo)}) repeat rows {rows[a]}-{rows[a + ln - 1]} ({place(a)}), "
              f"{ln} cells, shifted by {f[lo] - f[a]:+.5f} kHz")

print("4. Fig. 4d, end of the rise: steps of exactly 0.2 kHz")
rows, t, f, lab = S["4d"]
m = (rows >= 1158) & (rows <= 1182)
print("   rows 1158-1182: " + ", ".join(f"{x:g}" for x in f[m]))

print("5. Stream draws used by each block, sorted by first draw")
spans = sorted((s[7], s[7] + s[6] - s[5], s[0], s[2]) for s in SEGMENTS)
for a, b, sid, ser in spans:
    shared = [s2 for a2, b2, s2, _ in spans if s2 != sid and a <= b2 and a2 <= b]
    after = [s2 for a2, b2, s2, _ in spans if a == b2 + 1]
    note = (["shares draws with " + ", ".join(shared)] if shared else []) + [f"follows on from {x}" for x in after]
    print(f"   draws {a:5}-{b:5}  {sid} {ser:6}" + ("  (" + "; ".join(note) + ")" if note else ""))

print("6. S26, S03 and S04 in Fig. 4b b-i")
for sid in ("S26", "S03", "S04"):
    s = SEG[sid]
    print(f"   {sid}: rows {s[5]}-{s[6]}, draws {s[7]}-{s[7] + s[6] - s[5]}, A = {s[8]}, B = {s[9]}, draw - row = {s[7] - s[5]}")

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
except ImportError:
    raise SystemExit("matplotlib not installed: overlays/block_map.png not drawn")
fig, axs = plt.subplots(5, 1, figsize=(10, 15))
cmap = plt.get_cmap("tab10")
for ax, (ser, (rows, t, f, lab)) in zip(axs, S.items()):
    ids = [x for x in dict.fromkeys(lab) if x]
    for j, sid in enumerate(ids):
        m = lab == sid
        ax.plot(t[m] / 60, f[m], ".", ms=1.6, color=cmap(j % 10), label=sid)
    m = lab == ""
    ax.plot(t[m] / 60, f[m], ".", ms=1.6, color="black", label="not reproduced")
    ax.set_title(f"Fig. {ser}: generated blocks (colour) and the rows between them (black)", fontsize=10)
    ax.set_xlabel("t (min)")
    ax.set_ylabel("Freq. (kHz)")
    ax.legend(fontsize=7, ncol=5, markerscale=5, loc="best")
fig.tight_layout()
(HERE / "overlays").mkdir(exist_ok=True)
fig.savefig(HERE / "overlays" / "block_map.png", dpi=90)
print("   wrote overlays/block_map.png")
