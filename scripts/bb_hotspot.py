"""Hot-spot stresses at the brackets of the support B-B (C1 K10), and their fatigue damage under the vortex bursts.

python scripts/bb_hotspot.py RUN_DIR [--series /tmp/series/krot-*.npz ...] [--cat 90]

RUN_DIR holds the sig_<case>.npz files of chimney.bottom.ranges(..., fine=4, dump=(HX1, HY1, MX1, MY1, ...)): surface
stresses (SUP and INF) in the local shell axes at the element nodes of the bracket groups. Local axes (VECTEUR):
pipe and pad x = axial z, y = circumferential; gusset x = vertical, y = horizontal radial; base plate x = global
x (radial for the brackets at theta 0 and 180), y = tangential.

Hot spots, stress perpendicular to the weld or along the free edge, nodal values averaged within the group:
- type a (weld toe on the plate surface), coarse read-out at 0.5 t and 1.5 t: s_hs = 1.5 s(0.5t) - 0.5 s(1.5t);
- type b (weld end on a plate edge or along a surface line from a weld end), fixed points 4, 8, 12 mm:
  s_hs = 3 s(4) - 3 s(8) + s(12).
(IIW recommendations for the read-out; EN 1993-1-9 6.5 and annex B for the hot-spot method.) Hot spots:
  PAD_TOP / PAD_BOT  pad (pipe + pad shell) beyond the gusset end, axial stress, type b;
  PAD_ROOT           pad beside the gusset root, circumferential stress, type a (t 8), every row along the root;
  GUS_ROOT           gusset at the pad, radial stress, type a (t 10), along the fan lines of the gusset mesh;
  GUS_EDGE           gusset free bottom edge at the plate end r = r0, radial stress, type b;
  PLATE_ROOT         base plate beside the gusset, tangential stress, type a (t 12);
  PLATE_EDGE         base plate inner edge r = r0 beside the gusset, tangential stress, type b;
  PIPE_TOP / PIPE_BOT / PIPE_SIDE  pipe outside the pad edge, stress perpendicular to the edge, type a (t 8);
  closed bracket (proposal A, --closed): GUS_EDGE and PLATE_EDGE are welded and dropped; PLATE_PAD plate at the
  plate-to-pad weld, radial stress, type a (t 12); PAD_ABOVE_PLATE / PAD_BELOW_PLATE pad at that weld, axial
  stress, type a (t 8).
The pad is the combined shell sqrt(8^2 + 8^2) of M2: its bending stress equals that of each plate, its membrane
stress is above that of each plate (conservative).

Loads: the vortex time-history gives the support forces (beam on support: -Hx, -Hy; with rotational springs
+Mx, +My), sampled every 2 ms (scripts/bb_vortex.py --series). The hot-spot stress history is the sum of the unit
cases HX1, HY1 (1 kN at B-B, no moment at B-B) and MX1, MY1 (1 kNm), counted by rainflow, scaled to 50 years per
speed (Rayleigh, E.10 note 2) and summed on the EN 1993-1-9 (7.1) curve, gamma_Mf 1.25 (D18), category --cat
(90: load-carrying fillet welds, table B.1; assumed for every hot spot).
Not calibrated: hot-spot read-out on a 4 mm DKT mesh without weld modelling; no reference result.
"""
import argparse
import glob
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import bb_vortex as BV  # noqa: E402
import vortex_th as VT  # noqa: E402
from chimney import wind  # noqa: E402
from chimney.case import load  # noqa: E402

UNITS = ("HX1", "HY1", "MX1", "MY1")


def nodal(arr):
    """Average element-node values per node: arr (6, n) x, y, z, sxx, syy, sxy -> (xyz (m, 3), s (m, 3))."""
    key = np.round(arr[:3].T, 2)
    uniq, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.ravel()
    s = np.zeros((len(uniq), 3))
    cnt = np.bincount(inv, minlength=len(uniq))
    for c in range(3):
        s[:, c] = np.bincount(inv, weights=arr[3 + c], minlength=len(uniq)) / cnt
    return uniq, s


def profile(xyz, s, p0, d, dists, tol=0.6):
    """Values of s (m,) at distances dists from p0 along the unit vector d, by linear interpolation between the
    nodes within tol of the line; None if the line is not covered."""
    r = xyz - p0
    along = r @ d
    lat = np.linalg.norm(r - np.outer(along, d), axis=1)
    sel = (lat < tol) & (along > -0.5) & (along < max(dists) + 6)
    if sel.sum() < 3:
        return None
    a, v = along[sel], s[sel]
    o = np.argsort(a)
    a, v = a[o], v[o]
    if a[-1] < max(dists) - 0.5:
        return None
    return np.interp(dists, a, v)


def type_a(vals):
    return 1.5 * vals[0] - 0.5 * vals[1]


def type_b(vals):
    return 3 * vals[0] - 3 * vals[1] + vals[2]


def hotspots(case, run_dir):
    """Hot-spot stress per unit case: {name: {unit: value}} for every hot spot location, surface and bracket."""
    B = case.raw["bottom"]
    br = B["bracket"]
    seg = case.segments[0]
    R = (seg.d_outer - seg.t) / 2.0
    zp, hg, yg = br["z_plate"], br["h_gusset"], br["y_gusset"]
    r0, r1 = br["r_plate"]
    rs = math.sqrt(R ** 2 - yg ** 2)
    pad = br["pad"]
    closed = br.get("closed", False)
    dpt = math.asin(pad["chord"] / 2 / R)
    data = {u: np.load(Path(run_dir) / f"sig_{u}.npz") for u in UNITS}
    out = {}

    def add(name, unit, v):
        if v is not None:
            out.setdefault(name, {})[unit] = float(v)

    for u in UNITS:
        D = data[u]
        for lev in ("SUP", "INF"):
            pad_arr = np.concatenate([D[f"{g}_{lev}"] for g in ("PAD", "SUPB_W1", "SUPB_W2")], axis=1)
            P = nodal(pad_arr)
            E = nodal(D[f"PAD_EDGE_{lev}"])
            G = nodal(D[f"GUSSET_{lev}"])
            L = nodal(D[f"PLATE_{lev}"])
            for k, tb in enumerate(br["thetas"]):
                er = np.array([math.cos(math.radians(tb)), math.sin(math.radians(tb)), 0.0])
                et = np.array([-er[1], er[0], 0.0])
                ez = np.array([0.0, 0.0, 1.0])
                for sg in (-1, 1):
                    tag = f"B{k + 1}{'+' if sg > 0 else '-'} {lev}"
                    root = rs * er + sg * yg * et
                    # pad beyond the gusset ends (type b, axial)
                    add(f"PAD_TOP {tag}", u, (lambda v: v if v is None else type_b(v))(
                        profile(P[0], P[1][:, 0], root + (zp + hg) * ez, ez, [4, 8, 12])))
                    add(f"PAD_BOT {tag}", u, (lambda v: v if v is None else type_b(v))(
                        profile(P[0], P[1][:, 0], root + zp * ez, -ez, [4, 8, 12])))
                    # pad beside the gusset root, both sides (type a, circumferential), every node row
                    zr = np.unique(np.round(P[0][(np.abs((P[0] - root) @ et) < 0.6) &
                                                 (P[0][:, 2] > zp + 1) & (P[0][:, 2] < zp + hg - 1), 2], 2))
                    for zz in zr:
                        for side in (-1, 1):
                            v = profile(P[0], P[1][:, 1], root + zz * ez, side * et, [4, 12], tol=0.8)
                            if v is not None:
                                add(f"PAD_ROOT {tag} z{zz:.0f} s{side:+d}", u, type_a(v))
                    # gusset at the pad (type a, radial), along the fan lines from the root rows
                    gz = np.unique(np.round(G[0][np.linalg.norm(G[0][:, :2] - root[:2], axis=1) < 0.6, 2], 2))
                    for zz in gz:
                        if zz < zp + 1 or zz > zp + hg - 1:
                            continue
                        p0 = root + zz * ez
                        tip = r1 * er + sg * yg * et + zp * ez
                        d = tip - p0
                        d /= np.linalg.norm(d)
                        cosa = abs(d @ er)  # radial component: perpendicular distance to the root = along x cos a
                        v = profile(G[0], G[1][:, 1], p0, d, [5 / cosa, 15 / cosa], tol=0.8)
                        if v is not None:
                            add(f"GUS_ROOT {tag} z{zz:.0f}", u, type_a(v))
                    # gusset free bottom edge at the plate end (type b, radial, towards the shell); closed bracket: welded
                    if not closed:
                        add(f"GUS_EDGE {tag}", u, (lambda v: v if v is None else type_b(v))(
                            profile(G[0], G[1][:, 1], r0 * er + sg * yg * et + zp * ez, -er, [4, 8, 12])))
                    # plate beside the gusset (type a, tangential) along r, and plate inner edge (type b)
                    rr = np.unique(np.round(L[0][np.abs((L[0] - sg * yg * et) @ et) < 0.6] @ er, 2))
                    for r in rr:
                        if r < (rs if closed else r0) + 1 or r > r1 - 1:
                            continue
                        for side in (-1, 1):
                            v = profile(L[0], L[1][:, 1], r * er + sg * yg * et + zp * ez, side * et, [6, 18], tol=0.8)
                            if v is not None:
                                add(f"PLATE_ROOT {tag} r{r:.0f} s{side:+d}", u, type_a(v))
                    for side in (-1, 1) if not closed else ():
                        add(f"PLATE_EDGE {tag} s{side:+d}", u, (lambda v: v if v is None else type_b(v))(
                            profile(L[0], L[1][:, 1], r0 * er + sg * yg * et + zp * ez, side * et, [4, 8, 12])))
                if closed:
                    # plate at the plate-to-pad weld (type a, t 12, radial stress = local x) and pad above and below the
                    # plate line (type a, t 8, axial stress), every 4 mm across the plate width
                    for t in np.arange(-130.0, 130.1, 5.0):
                        rin = math.sqrt(R ** 2 - t ** 2)
                        p0 = rin * er + t * et + zp * ez
                        v = profile(L[0], L[1][:, 0], p0, er, [6, 18], tol=1.5)
                        if v is not None:
                            add(f"PLATE_PAD B{k + 1} {lev} t{t:+.0f}", u, type_a(v))
                        for sgz, nm in ((1, "PAD_ABOVE_PLATE"), (-1, "PAD_BELOW_PLATE")):
                            v = profile(P[0], P[1][:, 0], p0, sgz * ez, [4, 12], tol=1.5)
                            if v is not None:
                                add(f"{nm} B{k + 1} {lev} t{t:+.0f}", u, type_a(v))
                # pipe outside the pad edge (type a): top and bottom edges along the pad width, sides along its height
                c = R * er
                for zz, sgz, nm in ((pad["z0"] + pad["length"], 1, "PIPE_TOP"), (pad["z0"], -1, "PIPE_BOT")):
                    for th in np.linspace(-dpt, dpt, 15):
                        p0 = R * (math.cos(th) * er + math.sin(th) * et) + zz * ez
                        v = profile(E[0], E[1][:, 0], p0, sgz * ez, [4, 12], tol=1.2)
                        if v is not None:
                            add(f"{nm} B{k + 1} {lev} t{math.degrees(th):+.0f}", u, type_a(v))
                for side in (-1, 1):
                    for zz in np.linspace(pad["z0"] + 10, pad["z0"] + pad["length"] - 10, 15):
                        th = side * dpt
                        p0 = R * (math.cos(th) * er + math.sin(th) * et) + zz * ez
                        tang = side * (-math.sin(th) * er + math.cos(th) * et)
                        v = profile(E[0], E[1][:, 1], p0, tang, [4, 12], tol=1.2)
                        if v is not None:
                            add(f"PIPE_SIDE B{k + 1}{'+' if side > 0 else '-'} {lev} z{zz:.0f}", u, type_a(v))
    return {k: v for k, v in out.items() if len(v) == len(UNITS)}


def damage(coef, series_files, case, cat):
    """Miner sum per hot spot, summed over speeds, per series file (seed)."""
    site = wind.Site(case.raw["site"]["vb0"], case.raw["site"]["terrain"])
    sig = 0.2 * site.vm(case.z_top / 1000.0) / math.sqrt(2)
    Ty = 3.2e7 * 50.0
    names = list(coef)
    C = np.array([[coef[n][u] for u in UNITS] for n in names])  # (hs, 4) MPa per kN or kNm
    res = {}
    for f in series_files:
        S = np.load(f)
        vs = S["v"]
        dv = np.gradient(vs)
        rec = None
        tot = np.zeros(len(names))
        for v, d in zip(vs, dv):
            m = S[f"v{int(v)}"].astype(float)  # (n, 4) N, N, N mm, N mm (support reactions / spring moments)
            if rec is None:
                rec = len(m) * 0.002
            load_ = np.column_stack([-m[:, 0] / 1e3, -m[:, 1] / 1e3, m[:, 2] / 1e6, m[:, 3] / 1e6])
            if np.ptp(load_, axis=0).max() < 0.5:  # quiet speed: below 0.5 kN or kNm of range, no damage
                continue
            scale = Ty * v / sig ** 2 * math.exp(-v ** 2 / (2 * sig ** 2)) * d / rec
            hs = load_ @ C.T  # (n, hs)
            for i in range(len(names)):
                cyc = BV.rainflow(hs[:, i])
                if cyc:
                    tot[i] += VT.sn_damage([c[0] for c in cyc], [c[1] * scale for c in cyc], cat=cat)
        res[Path(f).name] = tot
    return names, res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--series", nargs="*", default=[])
    ap.add_argument("--cat", type=float, default=90.0)
    ap.add_argument("--closed", action="store_true", help="proposal A: base plate extended to the pad and welded")
    ap.add_argument("--out", default="runs/C1-BB-hotspot.json")
    a = ap.parse_args()
    case = load("cases/C1.toml")
    if a.closed:
        case.raw["bottom"]["bracket"]["closed"] = True
    coef = hotspots(case, a.run_dir)
    fam = {}
    for n, c in coef.items():
        f = n.split()[0]
        g = max(abs(c[u]) for u in UNITS)
        if g > fam.get(f, (0, ""))[0]:
            fam[f] = (g, n)
    print(f"{len(coef)} hot spots; largest stress per unit load (MPa per kN or kNm) by family:")
    for f, (g, n) in sorted(fam.items(), key=lambda x: -x[1][0]):
        print(f"  {f:11s} {g:7.2f}  {n}  " + ", ".join(f"{u} {coef[n][u]:+.2f}" for u in UNITS))
    files = [f for p in a.series for f in sorted(glob.glob(p))]
    summary = {"coef": coef}
    if files:
        names, res = damage(coef, files, case, a.cat)
        summary["damage"] = {k: dict(zip(names, v.tolist())) for k, v in res.items()}
        for k, v in res.items():
            i = int(np.argmax(v))
            print(f"  {k}: largest Miner {v[i]:.3g} at {names[i]} (category {a.cat:g}, gamma_Mf {VT.GAMMA_MF})")
    json.dump(summary, open(a.out, "w"), indent=1)
