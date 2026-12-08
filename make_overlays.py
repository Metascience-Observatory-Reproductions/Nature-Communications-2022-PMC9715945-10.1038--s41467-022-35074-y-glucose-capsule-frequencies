"""Compare the curves drawn in Fig. 4b-d of the article PDF with the source-data workbook.

Fig. 4 is vector graphics: each frequency trace is one PDF path whose vertices are the plotted
points. This script
  1. reads those vertices from page 6 of the article PDF (sources/10.1038--s41467-022-35074-y.pdf),
  2. converts them to minutes and kHz with the figure's own tick marks (time axis, right-hand
     "Freq. (kHz)" axis),
  3. compares them with the frequency columns of the source data (the transcribed CSV), and
  4. draws the overlays in overlays/ and writes figure_comparison.csv (one row per plotted point).

Two comparisons:
  - Matching: each plotted point is paired with a spreadsheet row, in order, by dynamic
    programming on the value (rows may be skipped: the plotting program drops some points).
    A point "equals" a row when they differ by at most TOL kHz (about 0.05 pt on the page).
  - Segments (Fig. 4b): runs of plotted points whose point-to-point steps equal those of a run of
    consecutive spreadsheet rows (24-point windows, RMS of the step differences < 0.05 kHz).
    For each run: the row shift (spreadsheet row - plotted point number) and the level offset.

Needs PyMuPDF, NumPy and matplotlib. The PDF is not redistributed: put it in sources/.
"""
import csv
from pathlib import Path

import fitz
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
NAME = "Nature-Communications-2022-PMC9715945-10.1038--s41467-022-35074-y-glucose-capsule-frequencies"
PDF = HERE / "sources" / "10.1038--s41467-022-35074-y.pdf"
OUT = HERE / "overlays"
PAGE = 6
TOL = 0.05     # kHz
ZOOM = 5       # render scale, pixels per pt
CREDIT = "Fig. 4 of De la Paz et al. 2022 (CC BY 4.0), with the source-data values drawn on top."

# Axis calibration from the tick marks on page 6 (PDF points; y grows downwards).
# x: (x of the 0 tick, x of the last labelled tick, its value in s)
# y: (y of one kHz tick, its value, y of another, its value) on the right-hand Freq. (kHz) axis
# igl: the same for the left-hand IGL (mM) axis
PANELS = {
    "4b-i":   dict(col=("Fig. 4b", "A", "B", 3), x=(103.14, 220.31, 7200), y=(292.39, 80, 248.73, 120),
                   igl=(292.97, 5, 249.30, 25), box=(104, 218.5, 240, 305), crop=(60, 225, 545, 380)),
    "4b-ii":  dict(col=("Fig. 4b", "C", "D", 3), x=(248.30, 364.90, 7200), y=(292.97, 80, 249.30, 120),
                   igl=(293.43, 5, 249.77, 25), box=(250, 362, 240, 305), crop=(60, 225, 545, 380)),
    "4b-iii": dict(col=("Fig. 4b", "E", "F", 3), x=(391.05, 507.87, 7200), y=(292.62, 80, 249.07, 120),
                   igl=(293.08, 5, 249.42, 25), box=(393, 503, 240, 305), crop=(60, 225, 545, 380)),
    "4c":     dict(col=("Fig. 4c", "A", "B", 2), x=(112.24, 268.70, 18000), y=(454.37, 70, 403.80, 100),
                   igl=(448.61, 0, 406.91, 12), box=(110, 268, 395, 460), crop=(60, 380, 300, 540)),
    "4d":     dict(col=("Fig. 4d", "A", "B", 2), x=(362.36, 512.02, 21600), y=(448.15, 80, 401.03, 120),
                   igl=(454.37, 0, 411.63, 16), box=(360, 505, 395, 460), crop=(310, 380, 548, 540)),
}


def lin(p0, v0, p1, v1):
    return lambda p: v0 + (np.asarray(p, float) - p0) * (v1 - v0) / (p1 - p0)


def published():
    vals = {}
    with open(HERE / f"{NAME}.csv", newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            vals[(r["sheet"], r["column"], int(r["row"]))] = float(r["published"])
    out = {}
    for name, P in PANELS.items():
        sheet, tc, fc, first = P["col"]
        rows = sorted(r for (s, c, r) in vals if s == sheet and c == fc and r >= first)
        rows = [r for r in rows if (sheet, tc, r) in vals]
        out[name] = (np.array(rows), np.array([vals[(sheet, tc, r)] for r in rows]),
                     np.array([vals[(sheet, fc, r)] for r in rows]))
    return out


def curves(page):
    """Black stroked paths of 40+ segments (the traces), as vertex arrays."""
    out = []
    for d in page.get_drawings():
        if len(d["items"]) < 40 or d.get("color") != (0.0, 0.0, 0.0) or d.get("fill") is not None:
            continue
        v = [(it[1].x, it[1].y) for it in d["items"]] + [(d["items"][-1][-1].x, d["items"][-1][-1].y)]
        out.append((d["rect"], np.array(v)))
    return out


def check_ticks(page):
    """Every calibration coordinate is the position of a drawn tick line (within 0.02 pt)."""
    hs, vs = [], []
    for d in page.get_drawings():
        for it in d["items"]:
            if it[0] == "l":
                a, b = it[1], it[2]
                if abs(a.y - b.y) < 1e-3 and abs(a.x - b.x) < 4:
                    hs.append(a.y)
                if abs(a.x - b.x) < 1e-3 and abs(a.y - b.y) < 4:
                    vs.append(a.x)
    hs, vs = np.array(hs), np.array(vs)
    for name, P in PANELS.items():
        for xv in P["x"][:2]:
            assert np.min(abs(vs - xv)) < 0.02, (name, "x tick", xv)
        for yv in (P["y"][0], P["y"][2], P["igl"][0], P["igl"][2]):
            assert np.min(abs(hs - yv)) < 0.02, (name, "y tick", yv)


def dp_match(y, f):
    """Monotone pairing of plotted values y with spreadsheet values f (rows may be skipped)."""
    n, m = len(y), len(f)
    D = np.abs(y[0] - f)
    back = np.zeros((n, m), np.int32)
    idx = np.arange(m)
    for k in range(1, n):
        pm = np.minimum.accumulate(D)
        arg = np.maximum.accumulate(np.where(D == pm, idx, 0))
        prev = np.concatenate([[np.inf], pm[:-1]])
        back[k] = np.concatenate([[0], arg[:-1]])
        D = np.abs(y[k] - f) + prev
    j = int(np.argmin(D))
    path = [j]
    for k in range(n - 1, 0, -1):
        j = back[k, j]
        path.append(j)
    return np.array(path[::-1])


def segments(y, f, W=24, rms=0.05, min_len=48):
    """Runs of plotted points whose steps equal the steps of consecutive spreadsheet rows."""
    dy, df = np.diff(y), np.diff(f)
    wins = []
    for k in range(0, len(dy) - W + 1, W // 2):
        a = dy[k:k + W]
        if a.std() < 0.02:
            continue
        e = np.array([np.sqrt(np.mean((a - df[j:j + W]) ** 2)) for j in range(len(df) - W + 1)])
        j = int(np.argmin(e))
        if e[j] < rms:
            wins.append((k, k + W, j - k))
    runs = []
    for k0, k1, lag in wins:
        if runs and runs[-1][2] == lag and k0 <= runs[-1][1]:
            runs[-1][1] = k1
        else:
            runs.append([k0, k1, lag])
    out = []
    for k0, k1, lag in runs:
        if k1 - k0 < min_len:
            continue
        k = np.arange(k0, min(k1 + 1, len(y), len(f) - lag))
        d = y[k] - f[k + lag]
        off = float(np.median(d))
        out.append(dict(k0=int(k[0]), k1=int(k[-1]), lag=int(lag), offset=off,
                        exact=int(np.sum(abs(d - off) <= TOL)), n=len(k)))
    return out


def main():
    OUT.mkdir(exist_ok=True)
    page = fitz.open(PDF)[PAGE - 1]
    check_ticks(page)
    pub = published()
    cv = curves(page)
    R, rows_out = {}, []
    for name, P in PANELS.items():
        x0, x1, y0, y1 = P["box"]
        vs = [v for r, v in cv if r.x0 >= x0 and r.x1 <= x1 and r.y0 >= y0 and r.y1 <= y1]
        v = np.vstack(vs)
        v = v[np.concatenate([[True], np.any(np.diff(v, axis=0) != 0, axis=1)])]   # drop repeated vertices
        X = lin(P["x"][0], 0, P["x"][1], P["x"][2])
        Y = lin(*P["y"])
        G = lin(*P["igl"])
        tt, ff = X(v[:, 0]), Y(v[:, 1])
        srow, t, f = pub[name]
        seg = segments(ff, f) if name.startswith("4b") else []
        if seg:                                  # Fig. 4b: the first plateau sets the level
            off = seg[0]["offset"]
            p = dp_match(ff - off, f)
        else:                                    # common level offset of the matched points
            p = dp_match(ff, f)
            for _ in range(3):
                off = np.median((ff - f[p])[abs(ff - f[p] - np.median(ff - f[p])) < 0.1])
                p = dp_match(ff - off, f)
        diff = ff - off - f[p]
        eq = abs(diff) <= TOL
        R[name] = dict(v=v, tt=tt, ff=ff, igl=G(v[:, 1]), srow=srow, t=t, f=f, p=p, off=off, eq=eq, seg=seg,
                       X=X, Y=Y)
        for k in range(len(v)):
            rows_out.append([name, k, f"{v[k, 0]:.3f}", f"{v[k, 1]:.3f}", f"{tt[k] / 60:.3f}", f"{ff[k]:.3f}",
                             srow[p[k]], f"{t[p[k]] / 60:.3f}", f"{f[p[k]]:.5f}", f"{diff[k]:+.3f}"])
        print(f"{name}: {len(v)} plotted points, {len(f)} spreadsheet rows; "
              f"{eq.sum()} points ({eq.mean():.0%}) equal a spreadsheet value within {TOL} kHz "
              f"(in row order, common offset {off:+.2f} kHz); first point at {tt[0] / 60:.2f} min, "
              f"first 200 points {(tt[200] - tt[0]) / 200:.2f} s apart on average")
        for s in seg:
            k0, k1, lag = s["k0"], s["k1"], s["lag"]
            print(f"    points {k0}-{k1} = sheet rows {srow[k0 + lag]}-{srow[k1 + lag]} "
                  f"(shift {lag:+d} rows, level {s['offset'] - off:+.2f} kHz vs first plateau, {s['exact']}/{s['n']} within {TOL}); "
                  f"figure {tt[k0] / 60:.1f}-{tt[k1] / 60:.1f} min, sheet {t[k0 + lag] / 60:.1f}-{t[k1 + lag] / 60:.1f} min")
    with open(HERE / "figure_comparison.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["panel", "point", "pdf_x", "pdf_y", "figure_min", "figure_kHz", "sheet_row", "sheet_min",
                    "sheet_kHz", "diff_kHz"])
        w.writerows(rows_out)

    # 1. overlays: the published panels, then the same panels with the spreadsheet drawn on top
    for fig_id, names in (("4b", ["4b-i", "4b-ii", "4b-iii"]), ("4c", ["4c"]), ("4d", ["4d"])):
        cx0, cy0, cx1, cy1 = PANELS[names[0]]["crop"]
        pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=fitz.Rect(cx0, cy0, cx1, cy1))
        img = np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]
        w_in = 13 if fig_id == "4b" else 8.5
        fig, axs = plt.subplots(2, 1, figsize=(w_in, w_in * 2 * (cy1 - cy0) / (cx1 - cx0) + 0.8))
        for ax, over in zip(axs, (False, True)):
            ax.imshow(img, extent=(cx0, cx1, cy1, cy0))
            ax.set_xlim(cx0, cx1)
            ax.set_ylim(cy1, cy0)
            ax.axis("off")
            if over:
                for n in names:
                    P = PANELS[n]
                    xs = lin(0, P["x"][0], P["x"][2], P["x"][1])(R[n]["t"])
                    ys = lin(P["y"][1], P["y"][0], P["y"][3], P["y"][2])(R[n]["f"])
                    ax.plot(xs, ys, color="blue", lw=0.35, alpha=0.8)
        axs[0].set_title(f"Fig. {fig_id} as published", fontsize=10)
        axs[1].set_title(f"Fig. {fig_id} with the source-data frequency columns drawn in blue "
                         "(figure's own time and Freq. (kHz) ticks)", fontsize=10)
        fig.tight_layout()
        fig.savefig(OUT / f"figure_{fig_id}_overlay.png", dpi=110)
        plt.close(fig)

    # 2. Fig. 4b by point number: plotted points in drawing order vs spreadsheet rows
    fig, axs = plt.subplots(2, 3, figsize=(15, 8))
    for i, n in enumerate(["4b-i", "4b-ii", "4b-iii"]):
        r = R[n]
        ax = axs[0, i]
        ax.plot(np.arange(len(r["f"])), r["f"], color="red", lw=0.5, label="source data, by row")
        ax.plot(np.arange(len(r["ff"])), r["ff"] - r["off"], color="black", lw=0.5,
                label="published curve, by plotted point")
        last = r["seg"][-1]
        ax.axvspan(last["k0"], last["k1"], color="0.85", zorder=0)
        ax.set_title(f"Fig. {n}: {len(r['ff'])} plotted points, {len(r['f'])} rows", fontsize=10)
        ax.set_xlabel("point number / row number")
        ax.set_ylabel("Freq. (kHz)")
        ax.legend(fontsize=8, loc="lower right")
        ax = axs[1, i]
        k = np.arange(last["k0"] + 40, last["k0"] + 100)
        ax.plot(k, r["ff"][k] - r["off"], "ko", ms=3, label="published points")
        ax.plot(k, r["f"][k + last["lag"]], "r-", lw=0.8,
                label=f"source rows {r['srow'][k[0] + last['lag']]}-{r['srow'][k[-1] + last['lag']]}")
        if abs(last["offset"] - r["off"]) > 0.1:
            ax.plot(k, r["f"][k + last["lag"]] + last["offset"] - r["off"], "b--", lw=0.8,
                    label=f"source rows {last['offset'] - r['off']:+.2f} kHz")
        ax.set_title(f"final plateau, 60 points: shift {last['lag']:+d} rows, "
                     f"level {last['offset'] - r['off']:+.2f} kHz", fontsize=10)
        ax.set_xlabel("plotted point number")
        ax.set_ylabel("Freq. (kHz)")
        ax.legend(fontsize=8)
    fig.suptitle("Fig. 4b: published curves (black) and source data (red) by point number; "
                 "grey band = final plateau, top row", fontsize=11)
    fig.tight_layout()
    fig.savefig(OUT / "figure_4b_points.png", dpi=100)
    plt.close(fig)

    # 3. Fig. 4c and 4d: published value minus the paired spreadsheet value, for every plotted point
    fig, axs = plt.subplots(2, 1, figsize=(11, 6))
    for ax, n in zip(axs, ["4c", "4d"]):
        r = R[n]
        d = r["ff"] - r["off"] - r["f"][r["p"]]
        ax.plot(r["tt"] / 60, d, "k.", ms=1.5)
        ax.axhspan(-TOL, TOL, color="0.85", zorder=0)
        ax.set_ylim(-0.5, 0.5)
        ax.set_ylabel("published - source (kHz)")
        ax.set_title(f"Fig. {n}: {r['eq'].sum()} of {len(d)} plotted points equal a source-data value "
                     f"within {TOL} kHz (grey band)", fontsize=10)
    axs[1].set_xlabel("time on the figure's axis (min)")
    fig.tight_layout()
    fig.savefig(OUT / "figure_4cd_residuals.png", dpi=100)
    plt.close(fig)


if __name__ == "__main__":
    main()
