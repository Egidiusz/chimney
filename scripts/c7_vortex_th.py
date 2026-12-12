"""C7-R4b: vortex time history of the pipe and tower (case [tower]) with gap guides, a sensitivity study.

python scripts/c7_vortex_th.py cases/C7.toml [play_mm ...] [--seconds 60] [--vmin 6 --vmax 28 --dv 1] [--out f.json]

Model (Claude, 2026-12-12; not calibrated, no reference), after scripts/vortex_th.py (C1):
- M0 with the tower of the case and only the pipe base; the guides are not tied but act as gap springs between the
  pipe node and the tower node at each guide level: total (diametral) play p, pipe centred, stiffness k_link_x and
  k_link_y of the case (C7-R4a), contact damping 5 % of critical on 0.3 t, Coulomb friction mu 0.3 on the faces
  pressed by the other direction (regularised). Modal basis of the coupled model up to 150 Hz; structural damping
  delta_s of the case on every flexible mode (pipe and tower alike).
- Wind uniform over the pipe height at v (the speed at the top): mean drag 0.5 rho v^2 cf b in x (cf 1.4 in the rib
  zone, 0.7 elsewhere); harmonic lift 0.5 rho v^2 b c_lat sin(2 pi fs t) in y, fs = St v / b, c_lat as vortex_th.py,
  fully correlated over the pipe (conservative), or over --corr diameters below the top. Self-excitation as
  vortex_th.py (Ka,max Kv, aL 0.4, active within 15 % of the dominant frequency). No rib credit. No wind on the tower.
- Results per speed over the last 15 s: top amplitude, relative guide displacements, guide force ranges, impacts per
  second, and the pipe bending stress ranges at the girth welds (z 11.99, 23.99 m; category 71) and the flange A
  bolts (category 50, 4 dM / (n d_bc As)), from the curvature of the modal rotations. Fatigue: Rayleigh mean speed
  with v0 = 0.2 vm(top), 50 years, cycles at the dominant frequency, EN 1993-1-9 curve with gamma_Mf 1.25 (D18).
"""
import argparse
import dataclasses
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from vortex_th import AL, MU, NU_AIR, RHO, ST, c_lat, ka_max, sn_damage  # noqa: E402

from chimney import beam, wind  # noqa: E402
from chimney.case import load  # noqa: E402

FMAX = 150.0
AS = {"M27": 459.0}


def build(case, fmax=FMAX):
    raw = dict(case.raw)
    raw["tower"] = dict(raw["tower"], links=[])
    c = dataclasses.replace(case, raw=raw, supports=tuple(s for s in case.supports if not s.name.startswith("GUIDE")))
    m = beam.build(c)
    free = np.setdiff1d(np.arange(m.K.shape[0]), m.fixed)
    K = m.K[np.ix_(free, free)]
    M = m.M[np.ix_(free, free)] * 1e-3  # tonne
    Li = np.linalg.inv(np.linalg.cholesky(M))
    w2, y = np.linalg.eigh(Li @ K @ Li.T)
    w2 = np.clip(w2, 0.0, None)
    keep = np.sqrt(w2) / (2 * math.pi) < fmax
    phi = np.zeros((m.K.shape[0], keep.sum()))
    phi[free] = (Li.T @ y)[:, keep]
    return m, phi, w2[keep]


def simulate(case, plays, speeds, seconds=60.0, record=15.0, corr=None):
    m, phi, w2 = build(case)
    tw = case.raw["tower"]
    kx, ky = tw.get("k_link_x", tw.get("k_link", 1e4)), tw.get("k_link_y", tw.get("k_link", 1e4))
    z = m.z
    n = len(z)
    zt = z[z <= tw["z_top"] + 1e-6]
    if tw.get("z_base", 0.0) < zt[0] - 1e-6:
        zt = np.concatenate(([tw["z_base"]], zt))
    P = phi.reshape(-1, 6, phi.shape[1])  # (all nodes, dof, modes)
    ux, uy = P[:n, 0], P[:n, 1]
    guides = [s for s in case.supports if s.name.startswith("GUIDE")]
    gp = [int(np.argmin(abs(z - s.z))) for s in guides]
    gt = [n + int(np.argmin(abs(zt - s.z))) for s in guides]
    gx, gy = P[gp, 0] - P[gt, 0], P[gp, 1] - P[gt, 1]  # relative pipe - tower, (levels, modes)
    seg = case.segments[0]
    ei, wel = case.material.e * seg.inertia, seg.inertia / (seg.d_outer / 2)
    # bending moment per mode at the stations from the curvature of the rotations (N mm per unit q)
    fl = {f["name"]: f for f in case.raw.get("flange", ())}
    st_z = {"GW 11.99": 11988.0, "GW 23.99": 23991.0, "FLANGE_A": fl["FLANGE_A"]["z"]}

    def moment_rows(zz):
        k = int(np.argmin(abs(z - zz)))
        a, b = max(k - 1, 0), min(k + 1, n - 1)
        dz = z[b] - z[a]
        return ei * (P[b, 4] - P[a, 4]) / dz, ei * (P[b, 3] - P[a, 3]) / dz  # My (x-z), Mx (y-z)

    mrows = {k: moment_rows(v) for k, v in st_z.items()}
    trib = np.zeros(n)
    trib[:-1] += np.diff(z) / 2
    trib[1:] += np.diff(z) / 2
    trib_m = trib / 1000.0
    b = np.array([case.cladding_diameter(v) for v in z]) / 1000.0
    ribs = case.raw.get("ribs")
    cf = np.where((z >= ribs["z_bottom"]) & (z <= ribs["z_top"]), 1.4, 0.7) if ribs else np.full(n, 0.7)
    site = wind.Site(case.raw["site"]["vb0"], case.raw["site"]["terrain"])
    zeta = np.where(np.sqrt(w2) > 2 * math.pi * 0.5, case.raw["basis"]["delta_s"] / (2 * math.pi), 0.0)
    w = np.sqrt(w2)
    cx, cy = (2 * 0.05 * math.sqrt(k * 0.3) for k in (kx, ky))
    wmax = math.sqrt(w2.max() + max(kx, ky) * 2 * np.max(np.sum(gx**2 + gy**2, axis=1)))
    dt = 0.5 / wmax
    steps = int(seconds / dt)
    top = n - 1
    v = np.asarray(speeds, dtype=float)[:, None]
    nv = len(speeds)
    zg = case.raw["site"].get("z_ground", 0.0)
    results = []
    for p in plays:
        h = p / 2.0
        q = np.zeros((nv, len(w2)))
        qd = np.zeros_like(q)
        re = v[:, 0] * b.max() / NU_AIR
        clat = np.array([c_lat(r) for r in re])[:, None]
        iv = site.iv((z[-1] - zg) / 1000.0)
        ka = np.array([ka_max(r) for r in re])[:, None] * max(0.25, 1 - 3 * iv)
        fs = ST * v[:, 0] / b.max()
        fdom = fs.copy()
        F_mean = 0.5 * RHO * v**2 * cf * b * trib_m
        F_lift = 0.5 * RHO * v**2 * b * clat * trib_m
        if corr is not None:
            F_lift = F_lift * (z >= z[-1] - corr * b.max() * 1000.0)
        rec_start = steps - int(record / dt)
        ng = len(gp)
        stats = {"ytop": np.zeros(nv), "rel": np.zeros((nv, ng)), "Fx_max": np.zeros((nv, ng)),
                 "Fx_min": np.zeros((nv, ng)), "Fy_max": np.zeros((nv, ng)), "Fy_min": np.zeros((nv, ng)),
                 "impacts": np.zeros((nv, ng))}
        mmax = {k: np.full((nv, 2), -np.inf) for k in st_z}
        mmin = {k: np.full((nv, 2), np.inf) for k in st_z}
        in_contact = np.zeros((nv, ng), dtype=bool)
        last_sign = np.ones(nv)
        window_cross, window_t = np.zeros(nv), 0.0
        for i in range(steps):
            t = i * dt
            ramp = min(1.0, t / 3.0)
            x_g, y_g = q @ gx.T, q @ gy.T
            vx_g, vy_g = qd @ gx.T, qd @ gy.T
            fx = np.where(x_g > h, -kx * (x_g - h) - cx * vx_g, np.where(x_g < -h, -kx * (x_g + h) - cx * vx_g, 0.0))
            fy = np.where(y_g > h, -ky * (y_g - h) - cy * vy_g, np.where(y_g < -h, -ky * (y_g + h) - cy * vy_g, 0.0))
            fx = np.where(np.abs(x_g) > h, np.where(np.sign(fx) == -np.sign(x_g), fx, 0.0), 0.0)
            fy = np.where(np.abs(y_g) > h, np.where(np.sign(fy) == -np.sign(y_g), fy, 0.0), 0.0)
            ffy = -MU * np.abs(fx) * np.tanh(vy_g / 0.5)
            ffx = -MU * np.abs(fy) * np.tanh(vx_g / 0.5)
            yn = qd @ uy.T * 1e-3
            yp = q @ uy.T * 1e-3
            lock = (np.abs(fs / np.maximum(fdom, 0.05) - 1.0) < 0.15)[:, None]
            f_aero = lock * 2 * ka * RHO * b**2 * (2 * math.pi * fs[:, None]) * (1 - (yp / (AL * b)) ** 2) * yn * trib_m
            gen = (ramp * F_mean) @ ux + (ramp * F_lift * np.sin(2 * math.pi * fs[:, None] * t) + f_aero) @ uy \
                + (fx + ffx) @ gx + (fy + ffy) @ gy
            acc = gen - 2 * zeta * w * qd - w2 * q
            qd = qd + dt * acc
            q = q + dt * qd
            yt = q @ uy[top]
            s = np.sign(yt)
            window_cross += (s != last_sign) & (s != 0)
            last_sign = np.where(s != 0, s, last_sign)
            window_t += dt
            if window_t >= 2.0:
                fdom = np.where(window_cross > 2, window_cross / (2 * window_t), fdom)
                window_cross[:] = 0
                window_t = 0.0
            if i >= rec_start:
                stats["ytop"] = np.maximum(stats["ytop"], np.abs(yt))
                stats["rel"] = np.maximum(stats["rel"], np.hypot(x_g, y_g))
                for kk, a_ in (("Fx", fx), ("Fy", fy)):
                    stats[kk + "_max"] = np.maximum(stats[kk + "_max"], a_)
                    stats[kk + "_min"] = np.minimum(stats[kk + "_min"], a_)
                stats["impacts"] += ((fx != 0) | (fy != 0)) & ~in_contact
                for k_, (rmy, rmx) in mrows.items():
                    cur = np.stack([q @ rmy, q @ rmx], axis=1)
                    mmax[k_] = np.maximum(mmax[k_], cur)
                    mmin[k_] = np.minimum(mmin[k_], cur)
            in_contact = (fx != 0) | (fy != 0)
        for j in range(nv):
            dm = {k_: float(np.max(mmax[k_][j] - mmin[k_][j])) for k_ in st_z}
            results.append({"play": p, "v": float(v[j, 0]), "fs": float(fs[j]), "fdom": float(fdom[j]),
                            "ytop": float(stats["ytop"][j]), "rel": stats["rel"][j].tolist(),
                            "Fx_range": (stats["Fx_max"][j] - stats["Fx_min"][j]).tolist(),
                            "Fy_range": (stats["Fy_max"][j] - stats["Fy_min"][j]).tolist(),
                            "impacts_per_s": (stats["impacts"][j] / record).tolist(),
                            "dsig_gw_11": dm["GW 11.99"] / wel, "dsig_gw_24": dm["GW 23.99"] / wel,
                            "dsig_bolt_A": 4 * dm["FLANGE_A"] / (fl["FLANGE_A"]["bolts"] * fl["FLANGE_A"]["bolt_circle"])
                            / AS[fl["FLANGE_A"]["size"]]})
    return results, dt, np.sqrt(w2[:6]) / (2 * math.pi)


def fatigue(case, results, years=50.0):
    site = wind.Site(case.raw["site"]["vb0"], case.raw["site"]["terrain"])
    zg = case.raw["site"].get("z_ground", 0.0)
    v0 = 0.2 * site.vm((case.z_top - zg) / 1000.0)
    sig = v0 / math.sqrt(2)
    T = 3.2e7 * years
    out = {}
    for p in sorted({r["play"] for r in results}):
        rows = sorted([r for r in results if r["play"] == p], key=lambda r: r["v"])
        dv = np.gradient([r["v"] for r in rows])
        res = {}
        for key, cat in (("dsig_gw_11", 71.0), ("dsig_gw_24", 71.0), ("dsig_bolt_A", 50.0)):
            dmg, worst = 0.0, 0.0
            for r, d in zip(rows, dv):
                pdf = r["v"] / sig**2 * math.exp(-r["v"] ** 2 / (2 * sig**2))
                nn = T * pdf * d * max(r["fdom"], r["fs"])
                worst = max(worst, r[key])
                dmg += sn_damage([r[key]], [nn], cat=cat)
            res[key] = {"damage": dmg, "max_range": worst}
        out[p] = res
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("case")
    ap.add_argument("plays", nargs="*", type=float, default=[0.4, 2.0, 4.0])
    ap.add_argument("--seconds", type=float, default=60.0)
    ap.add_argument("--vmin", type=float, default=6.0)
    ap.add_argument("--vmax", type=float, default=28.0)
    ap.add_argument("--dv", type=float, default=1.0)
    ap.add_argument("--corr", type=float)
    ap.add_argument("--out")
    a = ap.parse_args()
    case = load(a.case)
    speeds = np.arange(a.vmin, a.vmax + 1e-9, a.dv)
    res, dt, f6 = simulate(case, a.plays, speeds, a.seconds, corr=a.corr)
    fat = fatigue(case, res)
    print(f"dt {dt * 1e3:.3f} ms; free (unguided) modes " + ", ".join(f"{f:.2f}" for f in f6) + " Hz")
    print("play  v    fs   fdom  y_top  rel_g1 rel_g2 rel_g3  dFx_g3 dFy_g3 (kN)  imp/s g3  dsig gw24 boltA (MPa)")
    for r in res:
        print(f"{r['play']:4.1f} {r['v']:4.0f} {r['fs']:5.2f} {r['fdom']:5.2f} {r['ytop']:6.2f} "
              + " ".join(f"{y:6.2f}" for y in r["rel"]) + f"  {r['Fx_range'][2] / 1e3:6.2f} {r['Fy_range'][2] / 1e3:6.2f}"
              + f"  {r['impacts_per_s'][2]:6.1f}  {r['dsig_gw_24']:6.1f} {r['dsig_bolt_A']:6.1f}")
    for p, f in fat.items():
        print(f"play {p}: " + ", ".join(f"{k} max {v['max_range']:.1f} MPa Miner {v['damage']:.3g}" for k, v in f.items()))
    if a.out:
        json.dump({"dt": dt, "results": res, "fatigue": {str(k): v for k, v in fat.items()}}, open(a.out, "w"), indent=1)
