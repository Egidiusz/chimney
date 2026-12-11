"""Vortex time-history on the M0 beam with gap guides (four guides per level), a sensitivity study.

python scripts/vortex_th.py cases/C1.toml [play_mm ...] [--seconds 60] [--out runs/C1-VTH.json]

Model (Claude, 2026-12-09; not calibrated, no reference):
- M0 with only the fixed support B-B; modal basis of that model up to 150 Hz (the two rigid rotations about
  B-B included), structural damping delta_s from the case on the flexible modes.
- Guides (default, four per level): at every guide level a gap spring in x and in y (the tangential faces of a pair of guides), total
  play p, pipe centred, pair stiffness 2 k_lug (k_lug from the M3 pad run), contact damping 5 % of critical
  on 0.3 t; --kx, --ky set other stiffnesses (two guides per level: x radial, y tangential). Coulomb friction mu on the faces pressed by the other direction (regularised).
- Wind uniform over the height at v (the speed at the top: conservative below): mean along-wind force
  0.5 rho v^2 cf b per length in x; harmonic cross-wind lift 0.5 rho v^2 b c_lat sin(2 pi fs t) in y,
  fs = St v / b, c_lat,0 from EN 1991-1-4 table E.2 / figure E.2 (as read: 0.7 up to Re 3e5, 0.2 at 5e5 to
  1e6, log-linear between), fully correlated over the height (conservative), or with --corr over that many
  diameters below the top (E.1.5.2.3: 6 b at small amplitude).
- Self-excitation: negative aerodynamic damping 2 Ka rho b^2 w (1 - (y / (aL b))^2) dy/dt per length
  (Vickery-Basu form behind E.1.5.3, Ka = Ka,max Kv from table E.9 ANB and (E.27 ANB)), active while fs is
  within +-15 % of the dominant response frequency (eps0 0.15, E.1.5.3 (7)).
- Fatigue: Rayleigh distribution of the mean speed with v0 = 0.2 vm(top) (E.10, note 2), 50 years; lug root
  nominal bending stress range with half the pair force per lug; EN 1993-1-9 S-N curve for a detail category
  taken as 36 (load-carrying fillet weld), gamma_Mf 1.25 (NBN EN 1993-1-9 ANB table 3.1 ANB, highest value, D18);
  Miner sum.
"""
import argparse
import dataclasses
import json
import math

import numpy as np

from chimney import beam, wind
from chimney.case import load

RHO, NU_AIR, ST, AL = 1.25, 15e-6, 0.18, 0.4
K_LUG = 6700.0       # N/mm per lug, tangential, M3 with pad 10x300x400 and 15 mm lug (R5b, elastic part)
MU = 0.3
FMAX = 150.0


def c_lat(re):
    pts = [(3e5, 0.7), (5e5, 0.2), (1e6, 0.2), (3e6, 0.3)]
    if re <= pts[0][0]:
        return pts[0][1]
    for (r0, c0), (r1, c1) in zip(pts, pts[1:]):
        if re <= r1:
            return c0 + (c1 - c0) * math.log(re / r0) / math.log(r1 / r0)
    return pts[-1][1]


def ka_max(re):
    pts = [(1e5, 2.0), (5e5, 0.5), (1e6, 1.0)]
    if re <= pts[0][0]:
        return 2.0
    for (r0, k0), (r1, k1) in zip(pts, pts[1:]):
        if re <= r1:
            return k0 + (k1 - k0) * math.log(re / r0) / math.log(r1 / r0)
    return 1.0


GAMMA_MF = 1.25  # D18: NBN EN 1993-1-9 ANB table 3.1 ANB, safe life, not damage-tolerant, poor access


def sn_damage(ranges, cycles, cat=36.0, gamma_mf=GAMMA_MF):
    """Miner sum on the EN 1993-1-9 (7.1) curve: m 3 to 5e6, m 5 to 1e8, cut-off."""
    d = 0.0
    sc = cat / gamma_mf
    sd, sl = 0.737 * sc, 0.405 * sc
    for s, n in zip(ranges, cycles):
        if s <= sl or n <= 0:
            continue
        N = 2e6 * (sc / s) ** 3 if s >= sd else 5e6 * (sd / s) ** 5
        d += n / N
    return d


def build(case, k_rot=0.0, fmax=None):
    """Modal basis with B-B only. k_rot (N mm/rad): optional rotational spring at B-B, a number or (about x, about
    y) (B-B is pinned in M0)."""
    bare = beam.build(dataclasses.replace(case, supports=tuple(s for s in case.supports if s.name == "SUPPORT_B")))
    if k_rot:
        kb = 6 * int(np.argmin(abs(bare.z - [s for s in case.supports if s.name == "SUPPORT_B"][0].z)))
        kx, ky = (k_rot, k_rot) if np.isscalar(k_rot) else k_rot
        bare.K[kb + 3, kb + 3] += kx
        bare.K[kb + 4, kb + 4] += ky
    free = np.setdiff1d(np.arange(bare.K.shape[0]), bare.fixed)
    K = bare.K[np.ix_(free, free)]
    M = bare.M[np.ix_(free, free)] * 1e-3  # tonne, so that N/mm and mm/s^2 agree
    Li = np.linalg.inv(np.linalg.cholesky(M))
    w2, y = np.linalg.eigh(Li @ K @ Li.T)
    w2 = np.clip(w2, 0.0, None)
    keep = np.sqrt(w2) / (2 * math.pi) < (fmax or FMAX)
    phi = np.zeros((bare.K.shape[0], keep.sum()))
    phi[free] = (Li.T @ y)[:, keep]
    return bare, phi, w2[keep]


def simulate(case, plays, speeds, seconds=60.0, record=15.0, corr=None, kx=2 * K_LUG, ky=2 * K_LUG):
    bare, phi, w2 = build(case)
    z = bare.z
    n_nodes = len(z)
    ux, uy = phi[0::6], phi[1::6]  # (nodes, modes)
    trib = np.zeros(n_nodes)
    dz = np.diff(z)
    trib[:-1] += dz / 2
    trib[1:] += dz / 2
    trib_m = trib / 1000.0
    b = np.array([case.cladding_diameter(v) for v in z]) / 1000.0
    guides = [s for s in case.supports if s.name.startswith("GUIDE")]
    gk = [int(np.argmin(abs(z - s.z))) for s in guides]
    gx, gy = ux[gk], uy[gk]  # (levels, modes)
    site = wind.Site(case.raw["site"]["vb0"], case.raw["site"]["terrain"])
    ds = case.raw["basis"]["delta_s"]
    zeta = np.where(np.sqrt(w2) > 2 * math.pi * 0.5, ds / (2 * math.pi), 0.0)
    w = np.sqrt(w2)
    r4 = json.load(open("runs/C1-R4.json"))
    cf = r4["cf"]
    kc = max(kx, ky)
    cx, cy = (2 * 0.05 * math.sqrt(k * 0.3) for k in (kx, ky))
    wmax = math.sqrt(w2.max() + kc * 2 * np.max(np.sum(gx ** 2 + gy ** 2, axis=1)))
    dt = 0.5 / wmax
    steps = int(seconds / dt)
    top = n_nodes - 1
    v = np.asarray(speeds, dtype=float)[:, None]          # (nv, 1)
    nv = len(speeds)
    results = []
    for p in plays:
        h = p / 2.0
        q = np.zeros((nv, len(w2)))
        qd = np.zeros_like(q)
        re = v[:, 0] * b.max() / NU_AIR
        clat = np.array([c_lat(r) for r in re])[:, None]
        iv = site.iv(z[-1] / 1000.0)
        ka = np.array([ka_max(r) for r in re])[:, None] * max(0.25, 1 - 3 * iv)
        fs = ST * v[:, 0] / b.max()
        fdom = fs.copy()
        F_mean = 0.5 * RHO * v ** 2 * cf * b * trib_m            # (nv, nodes) N
        F_lift = 0.5 * RHO * v ** 2 * b * clat * trib_m
        if corr is not None:  # lift only over a correlation length corr * b below the top (E.1.5.2.3: 6 b)
            F_lift = F_lift * (z >= z[-1] - corr * b.max() * 1000.0)
        rec_start = steps - int(record / dt)
        ytop_hist, cross_count, last_sign = [], np.zeros(nv), np.sign(np.ones(nv))
        stats = {"ytop": np.zeros(nv), "yg": np.zeros((nv, len(gk))), "Fy_max": np.zeros((nv, len(gk))),
                 "Fy_min": np.zeros((nv, len(gk))), "impacts": np.zeros((nv, len(gk)))}
        in_contact = np.zeros((nv, len(gk)), dtype=bool)
        window_cross, window_t = np.zeros(nv), 0.0
        for i in range(steps):
            t = i * dt
            ramp = min(1.0, t / 3.0)
            x_g, y_g = q @ gx.T, q @ gy.T          # (nv, levels) mm
            vx_g, vy_g = qd @ gx.T, qd @ gy.T
            # gap contacts
            fx = np.where(x_g > h, -kx * (x_g - h) - cx * vx_g, np.where(x_g < -h, -kx * (x_g + h) - cx * vx_g, 0.0))
            fy = np.where(y_g > h, -ky * (y_g - h) - cy * vy_g, np.where(y_g < -h, -ky * (y_g + h) - cy * vy_g, 0.0))
            fx = np.where(np.abs(x_g) > h, np.where(np.sign(fx) == -np.sign(x_g), fx, 0.0), 0.0)
            fy = np.where(np.abs(y_g) > h, np.where(np.sign(fy) == -np.sign(y_g), fy, 0.0), 0.0)
            ffy = -MU * np.abs(fx) * np.tanh(vy_g / 0.5)
            ffx = -MU * np.abs(fy) * np.tanh(vx_g / 0.5)
            # wind on all nodes
            yn = qd @ uy.T * 1e-3                    # m/s (nv, nodes)
            yp = q @ uy.T * 1e-3                     # m
            lock = (np.abs(fs / np.maximum(fdom, 0.05) - 1.0) < 0.15)[:, None]
            f_aero = lock * 2 * ka * RHO * b ** 2 * (2 * math.pi * fs[:, None]) * (1 - (yp / (AL * b)) ** 2) * yn * trib_m
            fxn = ramp * F_mean
            fyn = ramp * F_lift * np.sin(2 * math.pi * fs[:, None] * t) + f_aero
            gen = fxn @ ux + fyn @ uy + (fx + ffx) @ gx + (fy + ffy) @ gy
            acc = gen - 2 * zeta * w * qd - w2 * q
            qd = qd + dt * acc
            q = q + dt * qd
            # dominant frequency from zero crossings of the top y, refreshed every 2 s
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
                stats["yg"] = np.maximum(stats["yg"], np.abs(y_g))
                stats["Fy_max"] = np.maximum(stats["Fy_max"], fy)
                stats["Fy_min"] = np.minimum(stats["Fy_min"], fy)
                new = (fy != 0) & ~in_contact
                stats["impacts"] += new
            in_contact = fy != 0
        for j in range(nv):
            results.append({"play": p, "v": float(v[j, 0]), "fs": float(fs[j]), "fdom": float(fdom[j]),
                            "ytop": float(stats["ytop"][j]), "yg": stats["yg"][j].tolist(),
                            "Fy_range": (stats["Fy_max"][j] - stats["Fy_min"][j]).tolist(),
                            "impacts_per_s": (stats["impacts"][j] / record).tolist()})
    return results, dt


def fatigue(case, results, years=50.0, lug_t=15.0, lug_l=255.0, arm=152.5):
    site = wind.Site(case.raw["site"]["vb0"], case.raw["site"]["terrain"])
    v0 = 0.2 * site.vm(case.z_top / 1000.0)
    sig = v0 / math.sqrt(2)
    T = 3.2e7 * years
    out = {}
    for p in sorted({r["play"] for r in results}):
        rows = sorted([r for r in results if r["play"] == p], key=lambda r: r["v"])
        vs = [r["v"] for r in rows]
        dv = np.gradient(vs)
        dmg = 0.0
        worst = 0.0
        for r, d in zip(rows, dv):
            pdf = r["v"] / sig ** 2 * math.exp(-r["v"] ** 2 / (2 * sig ** 2))
            n = T * pdf * d * max(r["fdom"], r["fs"])
            dF = max(r["Fy_range"]) / 2.0          # per lug, half the pair
            ds = dF * arm / (lug_l * lug_t ** 2 / 6)
            worst = max(worst, ds)
            dmg += sn_damage([ds], [n])
        out[p] = {"damage": dmg, "max_stress_range": worst, "v0": v0}
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("case")
    ap.add_argument("plays", nargs="*", type=float, default=[0.5, 1.0, 2.0])
    ap.add_argument("--seconds", type=float, default=60.0)
    ap.add_argument("--vmin", type=float, default=5.0)
    ap.add_argument("--vmax", type=float, default=20.0)
    ap.add_argument("--dv", type=float, default=1.0)
    ap.add_argument("--corr", type=float, help="correlation length in diameters (default: full height)")
    ap.add_argument("--kx", type=float, default=2 * K_LUG, help="N/mm, guide stiffness per level along the wind")
    ap.add_argument("--ky", type=float, default=2 * K_LUG, help="N/mm, guide stiffness per level across the wind")
    ap.add_argument("--out")
    a = ap.parse_args()
    case = load(a.case)
    speeds = np.arange(a.vmin, a.vmax + 1e-9, a.dv)
    res, dt = simulate(case, a.plays, speeds, a.seconds, corr=a.corr, kx=a.kx, ky=a.ky)
    fat = fatigue(case, res)
    print(f"dt {dt * 1e3:.3f} ms")
    print("play  v    fs   fdom  y_top  y_g1  y_g2  y_g3   dFy_g1 dFy_g2 dFy_g3 (kN, pair)  impacts/s g3")
    for r in res:
        print(f"{r['play']:4.1f} {r['v']:4.0f} {r['fs']:5.2f} {r['fdom']:5.2f} {r['ytop']:6.2f} "
              + " ".join(f"{y:5.2f}" for y in r["yg"]) + "  "
              + " ".join(f"{f / 1e3:6.2f}" for f in r["Fy_range"]) + f"  {r['impacts_per_s'][2]:5.1f}")
    for p, f in fat.items():
        print(f"play {p}: lug stress range max {f['max_stress_range']:.1f} MPa, Miner damage {f['damage']:.3g}"
              f" (v0 {f['v0']:.1f} m/s)")
    if a.out:
        json.dump({"dt": dt, "results": res, "fatigue": {str(k): v for k, v in fat.items()}}, open(a.out, "w"), indent=1)
