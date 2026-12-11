"""Vortex time-history with a narrow-band random lift calibrated against EN 1991-1-4 Annex E method 2 (ANB).

python scripts/vortex_rand.py cases/C1.toml calibrate
python scripts/vortex_rand.py cases/C1.toml run LAYOUT PLAY [--alpha A] [--seconds S] [--out F]
    LAYOUT: two-T (two guides per level, vortex across the tangential faces), two-R (across the radial
    direction), four (four guides per level, tangential faces both ways)

Model (Claude, 2026-12-09; sensitivity, calibrated on one linear case only):
- M0 modal basis with B-B only (scripts/vortex_th.py build), structural damping delta_s, guides as gap springs
  per level and direction, friction 0.3 on faces pressed by the other direction, contact damping 5 %.
- Lift per length 0.5 rho v^2 b alpha s(t), s(t) a unit-rms narrow-band Gaussian process around fs = St v / b
  (relative bandwidth 0.2, 80 random-phase components), the same over the full height. alpha absorbs the
  lift coefficient and its correlation: it is set so that the linear case "guides 1 and 2 rigid, guide 3 open"
  (2.49 Hz, vcrit 12.6 m/s) gives the method 2 standard deviation at the top, sigma_y = y_max / kp = 29.9 mm
  (E.13 to E.17, table E.9 ANB, Ka = Ka,max Kv). With --off-lock the calibrated lift acts only while fs is
  within 15 % of the response frequency; elsewhere the lift is c_lat / sqrt 2 (table E.2) over 6 b
  (E.1.5.2.3), applied as an equivalent fully correlated lift sqrt(6 b / H).
- With --corr-e5 the lift (calibration and runs alike) acts only over the correlation length of table E.5
  (6 b below y/b 0.1, 4.8 b + 12 y up to 12 b) below the top, y = sqrt 2 times the running sigma at the top.
- Negative aerodynamic damping 2 Ka rho b^2 w (1 - (sigma_top / (aL b))^2) dy/dt per length (Vickery-Basu, the
  model behind E.14), sigma_top a running value (5 s), active while fs is within 15 % of the response frequency.
- Fatigue: every contact event is one cycle of its peak force; Rayleigh mean-speed distribution (E.10 note 2,
  v0 = 0.2 vm(top)), 50 years; lug root nominal bending with half the pair force per lug, category 36,
  gamma_Mf 1.25 (D18) (tangential layouts only).
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import vortex_th as VT  # noqa: E402
from chimney import wind  # noqa: E402
from chimney.case import load  # noqa: E402

RHO, ST, AL, BW = 1.25, 0.18, 0.4, 0.2
K_RAD, K_TAN, K_TAN_PAD = 23600.0, 3520.0, 6700.0  # N/mm per lug, from M3 (R5b)
CAL = {False: "runs/C1-VR-calibration.json", True: "runs/C1-VR-calibration-e5.json"}


def lift_signal(fs, seed, n=80):
    rng = np.random.default_rng(seed)
    f = fs * (1 + BW * np.linspace(-3, 3, n))
    f = f[f > 0]
    w = np.exp(-0.5 * ((f / fs - 1) / BW) ** 2)
    a = np.sqrt(w / w.sum() * 2.0)  # unit rms
    ph = rng.uniform(0, 2 * math.pi, len(f))
    return f, a, ph


def simulate(case, speeds, levels, alpha, seconds=300.0, skip=60.0, seed=1, off_lock=False, corr_e5=False,
             bb_dt=0.0, k_rot=0.0, fmax=None):
    """levels: per guide level (kx, ky, gap) or None for an open level. bb_dt > 0: also return, per speed,
    the lateral reactions in x and y at the support B-B (N, K phi q at its lateral dofs; B-B is pinned in M0), sampled
    about every bb_dt seconds after skip, as rows[j]["m_bb"] (n, 4): Hx, Hy in N and, with a rotational spring at B-B, Mx, My in N mm."""
    bare, phi, w2 = VT.build(case, k_rot, fmax)
    z = bare.z
    if bb_dt:
        sb = [s for s in case.supports if s.name == "SUPPORT_B"][0]
        kb = int(np.argmin(abs(z - sb.z)))
        kr = (k_rot, k_rot) if np.isscalar(k_rot) else k_rot
        Rb = np.vstack([bare.K[[6 * kb, 6 * kb + 1]] @ phi,  # Hx, Hy: reactions at the fixed lateral dofs (N)
                        kr[0] * phi[6 * kb + 3], kr[1] * phi[6 * kb + 4]])  # Mx, My in the rotational springs (N mm)  # (2, modes)
        mbb = []
    nn = len(z)
    ux, uy = phi[0::6], phi[1::6]
    trib = np.zeros(nn)
    dz = np.diff(z)
    trib[:-1] += dz / 2
    trib[1:] += dz / 2
    L = trib / 1000.0
    b = np.array([case.cladding_diameter(v) for v in z]) / 1000.0
    guides = [s for s in case.supports if s.name.startswith("GUIDE")]
    act = [i for i, lv in enumerate(levels) if lv is not None]
    gk = [int(np.argmin(abs(z - guides[i].z))) for i in act]
    gx, gy = ux[gk], uy[gk]
    kx = np.array([levels[i][0] for i in act])
    ky = np.array([levels[i][1] for i in act])
    h = np.array([levels[i][2] / 2.0 for i in act])
    cx, cy = 2 * 0.05 * np.sqrt(kx * 0.3), 2 * 0.05 * np.sqrt(ky * 0.3)
    site = wind.Site(case.raw["site"]["vb0"], case.raw["site"]["terrain"])
    ds = case.raw["basis"]["delta_s"]
    w = np.sqrt(w2)
    zeta = np.where(w > 2 * math.pi * 0.5, ds / (2 * math.pi), 0.0)
    cf = json.load(open("runs/C1-R4.json"))["cf"]
    kmax = max(kx.max(), ky.max()) if len(act) else 0.0
    wmax = math.sqrt(w2.max() + 2 * kmax * (np.max(np.sum(gx ** 2 + gy ** 2, axis=1)) if len(act) else 0))
    dt = 0.5 / wmax
    steps = int(seconds / dt)
    nb = max(1, round(bb_dt / dt)) if bb_dt else 1
    v = np.asarray(speeds, float)
    nv = len(v)
    bmax = b.max()
    fs = ST * v / bmax
    re = v * bmax / 15e-6
    iv = site.iv(z[-1] / 1000.0)
    ka = np.array([VT.ka_max(r) for r in re]) * max(0.25, 1 - 3 * iv)
    sig = [lift_signal(f, seed + j) for j, f in enumerate(fs)]
    nk = max(len(s[0]) for s in sig)
    Fk = np.zeros((nv, nk)); Ak = np.zeros((nv, nk)); Pk = np.zeros((nv, nk))
    for j, (f, a, p) in enumerate(sig):
        Fk[j, :len(f)], Ak[j, :len(f)], Pk[j, :len(f)] = f, a, p
    F_mean = 0.5 * RHO * v[:, None] ** 2 * cf * b * L
    F_lift = 0.5 * RHO * v[:, None] ** 2 * b * alpha * L
    # off lock-in: rms lift c_lat / sqrt 2 (table E.2) over a correlation length 6 b (E.1.5.2.3), as an
    # equivalent fully correlated lift sqrt(6 b / H)
    H = (z[-1] - z[0]) / 1000.0
    a_off = np.array([VT.c_lat(r) for r in re]) / math.sqrt(2) * math.sqrt(6 * bmax / H)
    F_off = 0.5 * RHO * v[:, None] ** 2 * b * a_off[:, None] * L
    q = np.zeros((nv, len(w2))); qd = np.zeros_like(q)
    s2 = np.zeros(nv)
    fdom = fs.copy(); last = np.ones(nv); cross = np.zeros(nv); wt = 0.0
    top = nn - 1
    acc_y2, n_rec = np.zeros(nv), 0
    ymax_g = np.zeros((nv, len(act))); ymax_top = np.zeros(nv)
    peak = np.zeros((nv, len(act)))
    events = [[[] for _ in act] for _ in range(nv)]
    tau = 5.0
    for i in range(steps):
        t = i * dt
        ramp = min(1.0, t / 5.0)
        s = np.sum(Ak * np.cos(2 * math.pi * Fk * t + Pk), axis=1)
        if len(act):
            xg, yg = q @ gx.T, q @ gy.T
            vxg, vyg = qd @ gx.T, qd @ gy.T
            fx = np.where(xg > h, -kx * (xg - h) - cx * vxg, np.where(xg < -h, -kx * (xg + h) - cx * vxg, 0.0))
            fy = np.where(yg > h, -ky * (yg - h) - cy * vyg, np.where(yg < -h, -ky * (yg + h) - cy * vyg, 0.0))
            fx = np.where(np.sign(fx) == -np.sign(xg), fx, 0.0)
            fy = np.where(np.sign(fy) == -np.sign(yg), fy, 0.0)
            ffy = -VT.MU * np.abs(fx) * np.tanh(vyg / 0.5)
            ffx = -VT.MU * np.abs(fy) * np.tanh(vxg / 0.5)
            gen_c = (fx + ffx) @ gx + (fy + ffy) @ gy
        else:
            gen_c = 0.0
        yd = qd @ uy.T * 1e-3
        lock = (np.abs(fs / np.maximum(fdom, 0.05) - 1) < 0.15)[:, None]
        fac = np.clip(1 - s2 / (AL * bmax * 1000) ** 2, -1, 1)[:, None]
        f_aero = lock * 2 * ka[:, None] * RHO * b ** 2 * (2 * math.pi * fs[:, None]) * fac * yd * L
        Fl = np.where(lock, F_lift, F_off) if off_lock else F_lift
        if corr_e5:
            # correlation length from table E.5 on the running amplitude sqrt(2) sigma at the top, taken below
            # the top (the point of largest deflection)
            yb = np.sqrt(2 * s2) / (bmax * 1000)
            Lc = np.where(yb < 0.1, 6.0, np.where(yb > 0.6, 12.0, 4.8 + 12 * yb)) * bmax * 1000
            Fl = Fl * (z[None, :] >= z[-1] - Lc[:, None])
        gen = ramp * F_mean @ ux + (ramp * Fl * s[:, None] + f_aero) @ uy + gen_c
        qd = qd + dt * (gen - 2 * zeta * w * qd - w2 * q)
        q = q + dt * qd
        yt = q @ uy[top]
        s2 += dt / tau * (yt ** 2 - s2)
        sg = np.sign(yt)
        cross += (sg != last) & (sg != 0)
        last = np.where(sg != 0, sg, last)
        wt += dt
        if wt >= 4.0:
            fdom = np.where(cross > 2, cross / (2 * wt), fdom)
            cross[:] = 0
            wt = 0.0
        if t >= skip:
            if bb_dt and i % nb == 0:
                mbb.append(q @ Rb.T)  # (nv, 2)
            acc_y2 += yt ** 2
            n_rec += 1
            ymax_top = np.maximum(ymax_top, np.abs(yt))
            if len(act):
                ymax_g = np.maximum(ymax_g, np.abs(yg))
                a = np.abs(fy)
                ending = (a == 0) & (peak > 0)
                for j, l in zip(*np.nonzero(ending)):
                    events[j][l].append(float(peak[j, l]))
                peak = np.where(a > 0, np.maximum(peak, a), 0.0)
    rec = seconds - skip
    out = []
    for j in range(nv):
        out.append({"v": float(v[j]), "fs": float(fs[j]), "fdom": float(fdom[j]),
                    "sigma_top": float(math.sqrt(acc_y2[j] / max(n_rec, 1))), "ymax_top": float(ymax_top[j]),
                    "ymax_g": ymax_g[j].tolist(), "events_per_s": [len(e) / rec for e in events[j]],
                    "peak_max": [max(e) if e else 0.0 for e in events[j]],
                    "peaks": [e for e in events[j]]})
    if bb_dt:
        mb = np.array(mbb)  # (n, nv, 2)
        for j in range(nv):
            out[j]["m_bb"] = mb[:, j, :]
    return out, dt, rec


def fatigue(case, rows, rec, years=50.0, lug_t=15.0, lug_l=255.0, arm=152.5):
    site = wind.Site(case.raw["site"]["vb0"], case.raw["site"]["terrain"])
    sig = 0.2 * site.vm(case.z_top / 1000.0) / math.sqrt(2)
    T = 3.2e7 * years
    vs = [r["v"] for r in rows]
    dv = np.gradient(vs) if len(vs) > 1 else [1.0]
    dmg, worst = 0.0, 0.0
    for r, d in zip(rows, dv):
        frac = r["v"] / sig ** 2 * math.exp(-r["v"] ** 2 / (2 * sig ** 2)) * d
        scale = T * frac / rec
        for lev in r["peaks"]:
            for pk in lev:
                ds_ = pk / 2 * arm / (lug_l * lug_t ** 2 / 6)
                worst = max(worst, ds_)
                dmg += VT.sn_damage([ds_], [scale])
    return dmg, worst


def layout(name, play):
    if name == "two-T":
        lv = (2 * K_RAD, 2 * K_TAN, play)
    elif name == "two-R":
        lv = (2 * K_TAN, 2 * K_RAD, play)
    elif name == "four":
        lv = (2 * K_TAN_PAD, 2 * K_TAN_PAD, play)
    else:
        raise ValueError(name)
    return [lv, lv, lv]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("case")
    ap.add_argument("mode", choices=["calibrate", "run"])
    ap.add_argument("layout", nargs="?")
    ap.add_argument("play", nargs="?", type=float)
    ap.add_argument("--alpha", type=float)
    ap.add_argument("--seconds", type=float, default=300.0)
    ap.add_argument("--off-lock", action="store_true", help="calibrated lift only at lock-in, code lift elsewhere")
    ap.add_argument("--corr-e5", action="store_true", help="lift over the table E.5 correlation length")
    ap.add_argument("--out")
    a = ap.parse_args()
    case = load(a.case)
    import vortex_free as VF
    site = wind.Site(case.raw["site"]["vb0"], case.raw["site"]["terrain"])
    ref = VF.amplitude(case, ("GUIDE_1", "GUIDE_2"), site)
    target = ref["y_max_mm"] / ref["kp"]
    if a.mode == "calibrate":
        alpha = a.alpha or 0.1
        lv = [(1e5, 1e5, 0.0), (1e5, 1e5, 0.0), None]
        for it in range(3):
            r, dt, rec = simulate(case, [ref["vcrit"]], lv, alpha, a.seconds, corr_e5=a.corr_e5)
            s = r[0]["sigma_top"]
            print(f"alpha {alpha:.5f}: sigma_top {s:.2f} mm (target {target:.2f}), fdom {r[0]['fdom']:.2f} Hz")
            if abs(s / target - 1) < 0.03:
                break
            alpha *= target / s
        Path("runs").mkdir(exist_ok=True)
        json.dump({"alpha": alpha, "sigma": s, "target": target, "vcrit": ref["vcrit"], "corr_e5": a.corr_e5},
                  open(CAL[a.corr_e5], "w"), indent=1)
        return
    alpha = a.alpha or json.load(open(CAL[a.corr_e5]))["alpha"]
    speeds = np.arange(5.0, 20.01, 1.0)
    rows, dt, rec = simulate(case, speeds, layout(a.layout, a.play), alpha, a.seconds, off_lock=a.off_lock,
                             corr_e5=a.corr_e5)
    dmg, worst = fatigue(case, rows, rec)
    print(f"{a.layout} play {a.play} mm, alpha {alpha:.4f}, dt {dt * 1e3:.3f} ms")
    print("  v    fs   fdom  sig_top ymax_top  ymax_g1 g2 g3      events/s g1 g2 g3      peak pair force kN g1 g2 g3")
    for r in rows:
        print(f"{r['v']:4.0f} {r['fs']:5.2f} {r['fdom']:5.2f} {r['sigma_top']:7.2f} {r['ymax_top']:7.2f}   "
              + " ".join(f"{y:5.2f}" for y in r["ymax_g"]) + "   " + " ".join(f"{e:5.2f}" for e in r["events_per_s"])
              + "   " + " ".join(f"{p / 1e3:6.2f}" for p in r["peak_max"]))
    if a.layout != "two-R":
        print(f"lug root: largest stress range {worst:.1f} MPa, Miner sum over 50 years {dmg:.3g}")
    if a.out:
        for r in rows:
            r.pop("peaks")
        json.dump({"layout": a.layout, "play": a.play, "alpha": alpha, "rows": rows, "damage": dmg,
                   "worst_stress_range": worst}, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
