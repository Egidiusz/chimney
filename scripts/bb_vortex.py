"""Lateral force ranges at the support B-B from the vortex time-history (C1 K10 at B-B).

python scripts/bb_vortex.py cases/C1.toml SEED [--mu 0.15] [--out F]

Same model and settings as scripts/vortex_seeds.py (near-lock-in variant, table E.5 correlation, two guides per
level, 5 mm play, pad and 20 mm lug 21, D17). The lateral reactions at B-B (pinned in M0) are sampled every
few steps after the start-up, counted by rainflow per direction and scaled to 50 years with the Rayleigh
distribution of the mean speed (E.10 note 2, as vortex_seeds.damage). The output keeps the ranges in kN with
their 50-year cycle numbers (and, with --krot, the moment ranges in kNm), so that the damage at any B-B detail follows from a stress per kN (M2 runs HX1, HY1).
Not calibrated beyond the single linear case of vortex_rand.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import vortex_rand as VR  # noqa: E402
import vortex_seeds as VS  # noqa: E402
import vortex_th as VT  # noqa: E402
from chimney import wind  # noqa: E402
from chimney.case import load  # noqa: E402


def rainflow(x):
    """Full and half cycles (range, count) of a series by the three-point rainflow method (ASTM E1049)."""
    x = np.asarray(x, float)
    if len(x) < 3:
        return []
    d = np.diff(x)
    keep = np.r_[True, d[1:] * d[:-1] < 0, True]
    rev = x[keep]
    stack, out = [], []
    for p in rev:
        stack.append(p)
        while len(stack) >= 3:
            r1, r2 = abs(stack[-2] - stack[-3]), abs(stack[-1] - stack[-2])
            if r2 < r1:
                break
            if len(stack) == 3:
                out.append((r1, 0.5))
                stack.pop(0)
            else:
                out.append((r1, 1.0))
                last = stack.pop()
                stack.pop()
                stack.pop()
                stack.append(last)
    out += [(abs(b - a), 0.5) for a, b in zip(stack[:-1], stack[1:])]
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("case")
    ap.add_argument("seed", type=int)
    ap.add_argument("--seconds", type=float, default=300.0)
    ap.add_argument("--mu", type=float, default=0.15)
    ap.add_argument("--krot", type=float, nargs=2, default=[0.0, 0.0],
                    help="rotational springs at B-B about x and y, kNm/rad (0 0: pinned)")
    ap.add_argument("--fmax", type=float, default=None, help="highest mode kept, Hz (default vortex_th.FMAX)")
    ap.add_argument("--kscale", type=float, default=1.0, help="factor on the guide contact stiffnesses")
    ap.add_argument("--series", help="npz file for the sampled Hx, Hy, Mx, My at B-B per speed (float32)")
    ap.add_argument("--out")
    a = ap.parse_args()
    VT.MU = a.mu
    case = load(a.case)
    alpha = json.load(open(VR.CAL[True]))["alpha"]
    lv = (2 * VR.K_RAD * a.kscale, 2 * VS.K_TAN_PAD20 * a.kscale, 5.0)
    rows, dt, rec = VR.simulate(case, np.arange(5.0, 20.01, 1.0), [lv, lv, lv], alpha, a.seconds,
                                seed=a.seed * 100, off_lock=True, corr_e5=True, bb_dt=0.002,
                                k_rot=(a.krot[0] * 1e6, a.krot[1] * 1e6), fmax=a.fmax)
    if a.series:
        np.savez_compressed(a.series, v=np.array([r["v"] for r in rows]), dt_sample=0.002,
                            **{f"v{int(r['v'])}": r["m_bb"].astype(np.float32) for r in rows})
    site = wind.Site(case.raw["site"]["vb0"], case.raw["site"]["terrain"])
    sig = 0.2 * site.vm(case.z_top / 1000.0) / math.sqrt(2)
    Ty = 3.2e7 * 50.0
    dv = np.gradient([r["v"] for r in rows])
    out = []
    for r, d in zip(rows, dv):
        scale = Ty * r["v"] / sig ** 2 * math.exp(-r["v"] ** 2 / (2 * sig ** 2)) * d / rec
        m = r["m_bb"] / np.array([1e3, 1e3, 1e6, 1e6])  # kN, kNm
        row = {"v": r["v"], "scale": scale, "max_abs": np.abs(m).max(axis=0).tolist()}
        for c, name in enumerate(("x", "y", "mx", "my")):
            cyc = rainflow(m[:, c])
            rng = np.array([c_[0] for c_ in cyc])
            cnt = np.array([c_[1] for c_ in cyc])
            big = rng > 0.01
            row[name] = {"ranges": rng[big].round(4).tolist(), "counts": cnt[big].tolist()}
        out.append(row)
    top = max(max(r["max_abs"][:2]) for r in out)
    mtop = max(max(r["max_abs"][2:]) for r in out)
    print(f"mu {a.mu} seed {a.seed}: dt {dt:.2e} s; largest |H| at B-B {top:.2f} kN; largest range " +
          f"{max(max(r['x']['ranges'] + r['y']['ranges'] + [0]) for r in out):.2f} kN; largest |M| {mtop:.2f} kNm")
    if a.out:
        json.dump({"seed": a.seed, "mu": a.mu, "krot": a.krot, "fmax": a.fmax, "kscale": a.kscale, "rows": out},
                  open(a.out, "w"))
