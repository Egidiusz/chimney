"""R3 for a self-supporting stack (C2): static wind and self-weight on M0, vortex shedding, and the hand checks.

python scripts/selfsupporting.py cases/C2.toml [runs/C2-R3.json] [--no-delta-a]

--no-delta-a: cs cd with the structural damping only, as figure D.3 ANB was drawn (delta = 0.012); sensitivity.
The verdict is code-literal (D58). Sensitivity variants are reported beside it: calibrated amplitude, Rayleigh
amplitudes, wind directions (function vortex_variants), each without and with the ANB rib factor 3; --no-variants
leaves them out.

Wind (EN 1991-1-4 with NBN EN 1991-1-4 ANB:2010): qp from z above the terrain (case [site] z_ground); cf,0 of figure
7.28 on the outer diameter with psi_lambda = 1; cf = 1.4 in the rib zone (ANB E.1.6 (1)); cs cd by Annex B procedure 1
(ANB 6.3.1) with zs = z_base + 0.6 h above the terrain and the aerodynamic damping of (F.18).
Vortex shedding: method 2 (E.1.5.3) with the ANB changes (Ka = Ka,max Kv, table E.9 ANB with gamma_c = 2.24 for a
(z/h)^2 mode, kp of (E.17) ANB), me = m* / int(phi^2) (F.4), h the height of the stack; cycles (E.10) with eps0 0.15
(E.1.5.3 (7)) and v0 = 0.2 vm(h), N >= 1e4 (E.1.5.2.6 ANB). The rib reduction of ANB E.1.6 ("about 3 to 1") is reported
as a second variant, y_max / 3. Inertia load (2 pi n)^2 M phi y_max on M0 for the section moments.
Section and buckling: EN 1993-1-6:2007 stress design per course (chimney.shell), length = the part between flanges;
the hoop stress from the wind pressure is not included. Flanges and anchors: bolt force 4 M / (n d_bc) - N / n with
G favourable, no prying, not preloaded (D11), EN 1993-1-8 table 3.4. Fatigue: EN 1993-1-9 with gamma_Mf from the
case; categories as in DETAILS below.

Guided pipes (C7): the vortex amplitude is taken where the mode deflects most; h is the length between the lateral
supports around that point and gamma_c is 2.24 for a free end, 1.41 for a loop between supports (table E.9 ANB);
section and buckling are checked at the largest moment of each course (a guide for a guided pipe); case
girth_weld = [z, ...] adds butt welds without a thickness step to the fatigue list; lateral support reactions are
printed for the wind and the vortex inertia load.

Not calibrated: the vortex amplitude (method 2 has no reference example in the repository yet), the fatigue detail
categories (from memory of EN 1993-1-9 tables 8.1 to 8.4, to be checked) and the gust spectrum of B.3 (recalled).
"""
import json
import math
import sys

import numpy as np

from chimney import beam, loads, shell, vortex, wind
from chimney.case import load
from chimney.result import Check
from chimney.vortex import annex_g_2026, iu_annex_g

GAMMA_G, GAMMA_Q = 1.1, 1.4  # EN 1993-3-2 table A.2, class 2
K_ROUGH = 0.05  # mm, table 7.13 "bright steel"; pickled stainless sheet taken as such (assumption)
ST, NU_AIR = 0.18, 15e-6
AS = {"M24": 353.0, "M27": 459.0, "M30": 561.0, "M36": 817.0, "M42": 1121.0, "M48": 1473.0}  # mm2, tensile stress area (ISO 898-1)
FUB = {"A2-70": 700.0, "8.8": 800.0, "4.6": 400.0, "S235": 360.0}  # S235: threaded rod in S235JRG2 (fu 360)
# fatigue detail categories (EN 1993-1-9, recalled, to check against the tables; EN 1993-3-2 table C.1 points to them)
DETAILS = {
    "girth butt weld": 71.0,  # table 8.3, double-sided transverse butt weld, not ground, visual inspection only
    "gusset end on shell": 56.0,  # table 8.4 detail 1, longitudinal attachment 100 < L (150, 250 mm)
    "flange-shell fillet toe": 71.0,  # table 8.5 / 8.4, transverse attachment, t <= 25
    "shell-base plate T butt weld": 71.0,  # table 8.5 detail 1 (full penetration T-joint, toe), as drawn (K bevel)
    "bolt in tension": 50.0,  # table 8.1 detail 14, times ks = (30/d)^0.25 for d > 30
}


def n_resist(dsig, dsc, gamma_mf):
    """Cycles to failure for a constant range (EN 1993-1-9 (7.1) to (7.3)); infinite below the cut-off."""
    dsd, dsl = 0.737 * dsc, 0.405 * dsc
    s = dsig * gamma_mf
    if s >= dsd:
        return 2e6 * (dsc / s) ** 3
    if s >= dsl:
        return 5e6 * (dsd / s) ** 5
    return math.inf


def miner_blocks(blocks, dsc, gamma_mf):
    return sum(n / n_resist(ds, dsc, gamma_mf) for ds, n in blocks if ds > 0)


def gust_blocks(range_k, steps=40):
    """Along-wind gust ranges by EN 1991-1-4 B.3 (recalled): Delta S / S_k = 0.7 (log Ng)^2 - 17.4 log Ng + 100 (%),
    Ng up to 1e5 in 50 years; returned as (range, cycles) blocks."""
    out, prev = [], 0.0
    for k in range(1, steps + 1):
        lg = 5.0 * k / steps
        ng = 10 ** lg
        frac = (0.7 * lg**2 - 17.4 * lg + 100.0) / 100.0
        out.append((frac * range_k, ng - prev))
        prev = ng
    return out


def table_e9(re):
    pts = [(1e5, 0.02, 2.0), (5e5, 0.005, 0.5), (1e6, 0.01, 1.0)]
    if re <= pts[0][0]:
        return pts[0][1:]
    if re >= pts[-1][0]:
        return pts[-1][1:]
    for (r0, c0, k0), (r1, c1, k1) in zip(pts, pts[1:]):
        if r0 <= re <= r1:
            s = math.log(re / r0) / math.log(r1 / r0)
            return c0 + s * (c1 - c0), k0 + s * (k1 - k0)


DIRECTION_FACTOR = 0.7  # review assumption B: Miner factor for cycles spread over wind directions, prevailing wind
                        # (0.4 for uniform directions); reviews/vortex-conservatism-review.md, C2 log


def vortex_variants(vortex_rows, vortex_static, fatigue, course_node, parts, bolt_sets, case, mat, raw, G, node, checks):
    """Vortex sensitivity variants (D58: reported beside the code-literal verdict, never replacing it):

    code       EN 1991-1-4 approach 2 with the ANB, as above (the original verdict);
    cal        amplitude / max(1, lambda_k), the characteristic bias of approach 2 on 23 measured chimneys for the
               Scruton band of the mode (chimney.vortex.calibration_factor); same as code where lambda_k < 1;
    cal+A      cal, fatigue with Rayleigh amplitudes (rms y_max / kp) where kp > 2 (review assumption A);
    cal+A+B    cal+A, Miner x DIRECTION_FACTOR (review assumption B);
    char95     amplitude / lambda_k where lambda_k < 1 (the 95 % level taken literally: larger than code); warning;
    G2026      EN 1991-1-4:2026 Annex G (vortex.annex_g_2026, own vcrit, N and g_R), comparison only (D1);
    G2026+A+B  G2026 with the D56 fatigue relaxations A (Rayleigh where g_R > 2) and B;
    G2026 site Iu  G2026 with the site Iu also below vcrit 10 m/s (no low-turbulence case), the lower bound.

    Each without and with the ANB E.1.6 rib factor 3. Static checks per variant and credit: amplitude (0.10 b),
    section LS1 and buckling LS3 under 1.1 G + 1.4 V, bolt tension under 1.4 V with G favourable (flanges and
    anchors), and the design lateral support reactions 1.4 V. Not calibrated beyond chimney.vortex's 23 chimneys."""
    out = []
    lines = []
    for row in vortex_rows:
        if "y_max" not in row:
            continue
        cal = vortex.calibration_factor(row["Sc"])
        lk = cal["lambda_k"]
        vlist = [("code", 1.0, False, 1.0), ("cal", 1.0 / cal["credit"], False, 1.0),
                 ("cal+A", 1.0 / cal["credit"], True, 1.0), ("cal+A+B", 1.0 / cal["credit"], True, DIRECTION_FACTOR)]
        if lk is not None and lk < 1.0:
            vlist.append(("char95", 1.0 / lk, False, 1.0))
        g = row.get("G2026")
        if g and g["y_max"] > 0:
            vlist += [("G2026", g["y_max"] / row["y_max"], False, 1.0, g["N"], g["kp"]),
                      ("G2026+A+B", g["y_max"] / row["y_max"], True, DIRECTION_FACTOR, g["N"], g["kp"]),
                      ("G2026 site Iu", g["y_max_site_iu"] / row["y_max"], False, 1.0, g["N"], g["kp_site_iu"])]
        vlist = [v if len(v) == 6 else v + (row["N"], row["kp"]) for v in vlist]
        print(f"\nvortex sensitivity variants (D58; verdict = code), mode {row['mode']}: Sc {row['Sc']:.2f}, band {cal['band']}, lambda_k "
              f"{lk if lk is None else round(lk, 3)}, amplitude divisor {cal['credit']:.3f}, kp {row['kp']:.2f}"
              + (" (Rayleigh applies)" if row["kp"] > 2 else " (lock-in: Rayleigh not applied)"))
        for name, af, ray, dirf, n_cyc, kp_v in vlist:
            for credit in (1.0, 3.0):
                y = row["y_max"] * af / credit
                V = vortex_static(row, credit / af)
                res = {"mode": row["mode"], "variant": name, "ribs": credit == 3.0, "y_max": y,
                       "amplitude": y / row["limit"]}
                if ray and kp_v > 2:
                    blocks = lambda ds, N=n_cyc, kp=kp_v: vortex.rayleigh_blocks(ds, kp, N)
                else:
                    blocks = lambda ds, N=n_cyc: [(ds, N)]
                fat = fatigue(f"{name}", lambda zz, V=V: 2 * abs(V.My[node(zz)]), blocks)
                worst = max(fat, key=lambda c: c.utilisation)
                res["fatigue"] = worst.utilisation * dirf
                res["fatigue_where"] = f"{worst.name.split(': ', 1)[1]} {worst.where}"
                shell_det = [c for c in fat if "bolt" not in c.name]
                if shell_det:
                    ws = max(shell_det, key=lambda c: c.utilisation)
                    res["fatigue_shell"] = ws.utilisation * dirf
                    res["fatigue_shell_where"] = f"{ws.name.split(': ', 1)[1]} {ws.where}"
                bk, sec = None, None
                for s in case.segments:
                    k = course_node(s, GAMMA_G * G.My + GAMMA_Q * V.My)
                    length = min(p for p in parts if p > s.z_bottom + 1) - max(p for p in parts if p <= s.z_bottom + 1)
                    rr = shell.meridional_2007(mat.e, mat.fy, (s.d_outer - s.t) / 2, s.t, length,
                                               raw["basis"]["quality_class"])
                    n_ed = GAMMA_G * G.N[k] + GAMMA_Q * V.N[k]
                    m_ed = abs(GAMMA_G * G.My[k] + GAMMA_Q * V.My[k])
                    wel = s.inertia / (s.d_outer / 2)
                    c = shell.buckling_check(n_ed, m_ed, s.area, wel, rr, where=f"z {V.z[k] / 1000:.2f} t {s.t:g}")
                    c2 = shell.section_check(n_ed, m_ed, s.area, wel, mat.fy, where=f"z {V.z[k] / 1000:.2f} t {s.t:g}")
                    if bk is None or c.utilisation > bk.utilisation:
                        bk = c
                    if sec is None or c2.utilisation > sec.utilisation:
                        sec = c2
                res.update(buckling=bk.utilisation, buckling_where=bk.where, section=sec.utilisation)
                bolts = {}
                for bname, zz, nb, size, dbc, grade in bolt_sets:
                    k = node(zz)
                    ft = 4 * abs(GAMMA_Q * V.My[k]) / (nb * dbc) + 1.0 * G.N[k] / nb
                    bolts[bname] = max(ft, 0.0) / (0.9 * FUB[grade] * AS[size] / 1.25)
                res["bolts"] = bolts
                res["supports_kN"] = {sp.name: GAMMA_Q * abs(V.reactions[node(sp.z), 0]) / 1e3 for sp in case.supports
                                      if "lateral" in sp.restrains}
                out.append(res)
                b_txt = ", ".join(f"{k_} {v_:.2f}" for k_, v_ in bolts.items())
                s_txt = ", ".join(f"{k_} {v_:.0f}" for k_, v_ in res["supports_kN"].items())
                lines.append(f"  mode {row['mode']} {name:8s} {'ribs /3' if credit == 3 else 'no ribs'}: y {y:6.0f} mm "
                             f"amp {res['amplitude']:.2f} | fatigue {res['fatigue']:.3g} ({res['fatigue_where']}) | "
                             f"shell fatigue {res.get('fatigue_shell', 0):.3g} | buckling {bk.utilisation:.2f} "
                             f"({bk.where}) | section {sec.utilisation:.2f} | bolts {b_txt} | 1.4V supports kN {s_txt}")
        print("\n".join(lines[-2 * len(vlist):]))
    return out


def main(path, out=None, no_delta_a=False, variants=False):
    case = load(path)
    raw = case.raw
    zg = raw["site"].get("z_ground", 0.0)
    site = wind.Site(raw["site"]["vb0"], raw["site"]["terrain"])
    mat = case.material
    gmf = raw["basis"]["gamma_mf"]
    ds_struct = raw["basis"]["delta_s"]
    ribs = raw.get("ribs")
    model = beam.build(case)
    z = model.z
    H = case.z_top / 1000.0
    above = lambda zz: (zz - zg) / 1000.0  # m above the terrain
    in_ribs = (lambda zz: ribs["z_bottom"] <= zz <= ribs["z_top"]) if ribs else (lambda zz: False)
    bend = [m for m in beam.modes(model, 16) if m.kind == "x"]
    report = {"modes": [m.frequency for m in bend[:3]], "mass": model.total_mass}
    checks = []
    print(f"M0: mass {model.total_mass:.0f} kg, bending modes " + ", ".join(f"{m.frequency:.3f}" for m in bend[:3]) + " Hz")

    # --- wind actions
    b_top = case.segment_at(case.z_top).d_outer / 1000.0
    qp_top = site.qp(above(case.z_top))
    re = wind.reynolds(b_top, wind.peak_speed(qp_top))
    cf0 = wind.cf0_cylinder(re, K_ROUGH / (b_top * 1000))
    cf_rib = 1.4
    m1 = bend[0]
    phi1 = m1.ux / m1.ux[-1]
    int_phi2 = np.trapezoid(phi1**2, z)  # mm
    me1 = m1.modal_mass / m1.ux[-1] ** 2 / int_phi2 * 1000.0  # kg/m
    zs = above(0.0) + 0.6 * H
    delta_a = wind.aerodynamic_damping(cf0, b_top, site.vm(zs), m1.frequency, me1)
    if no_delta_a:
        delta_a = 0.0
    sf = wind.structural_factor(site, H, b_top, m1.frequency, ds_struct + delta_a, zs=zs)
    cscd = sf["cscd"]
    print(f"qp(top) {qp_top:.0f} Pa, Re {re:.3g}, cf0 {cf0:.3f}, rib zone cf {cf_rib}; me {me1:.0f} kg/m, delta_a "
          f"{delta_a:.4f}; cscd {cscd:.3f} (B2 {sf['B2']:.3f}, R2 {sf['R2']:.3f}, kp {sf['kp']:.2f}, zs {zs:.1f} m)")
    report.update(qp_top=qp_top, re=re, cf0=cf0, me1=me1, delta_a=delta_a, cscd=cscd)

    Wl = np.zeros((len(z), beam.NDOF))
    for i in range(len(z) - 1):
        mid = 0.5 * (z[i] + z[i + 1])
        b = case.segment_at(mid).d_outer / 1000.0
        cf = cf_rib if in_ribs(mid) else cf0
        f = cscd * cf * site.qp(above(z[i + 1])) * b * (z[i + 1] - z[i]) / 1000.0
        Wl[i, 0] += f / 2
        Wl[i + 1, 0] += f / 2
    G = beam.solve(model, loads.self_weight(case, model))
    W = beam.solve(model, Wl)
    report["base_wind_moment_k"] = float(W.My[0])
    print(f"characteristic: base moment W {abs(W.My[0]) / 1e6:.0f} kNm, shear {abs(W.Vx[0]) / 1e3:.1f} kN; "
          f"G {-G.N[0] / 1e3:.0f} kN; top deflection {W.u[-1, 0]:.0f} mm")
    sup_w = {sp.name: abs(W.reactions[int(np.argmin(abs(z - sp.z))), 0]) / 1e3 for sp in case.supports
             if "lateral" in sp.restrains}
    print("lateral reactions, characteristic wind, kN: " + ", ".join(f"{n_} {v_:.2f}" for n_, v_ in sup_w.items()))
    report["wind_reactions_k"] = sup_w
    checks.append(Check("top deflection, characteristic wind", W.u[-1, 0], case.z_top / 50, "mm", "top",
                        "EN 1993-3-2 7.2 (1), h/50"))

    # --- vortex shedding, method 2
    vortex = []
    lateral = sorted(s.z for s in case.supports if "lateral" in s.restrains)
    for k, m in enumerate(bend[:raw.get("vortex", {}).get("modes", 2)]):  # case [vortex] modes: how many bending modes
        # amplitude at the largest deflection; for a guided pipe (C7) that may be a loop between guides, whose
        # length is h (ANB: the length on which the excitation acts) and whose shape sets gamma_c (table E.9 ANB)
        kmax = int(np.argmax(abs(m.ux)))
        ref = m.ux[kmax]
        phi = m.ux / ref
        me = m.modal_mass / ref ** 2 / np.trapezoid(phi**2, z) * 1000.0
        # a guide tied to a flexible tower ([tower]) bounds the loop only where the mode barely moves it
        bounds = [v for v in lateral if abs(phi[int(np.argmin(abs(z - v)))]) < 0.1]
        lo = max([v for v in bounds if v < z[kmax]], default=z[0])
        hi = min([v for v in bounds if v > z[kmax]], default=z[-1])
        free_top = hi == z[-1]
        h_loop = (hi - lo) / 1000.0
        b_v = raw.get("vortex", {}).get("b", b_top * 1000.0) / 1000.0  # case [vortex] b overrides the top diameter
        vcrit = m.frequency * b_v / ST
        vm_h = site.vm(above(z[kmax]))
        row = {"mode": k + 1, "f": m.frequency, "vcrit": vcrit, "1.25vm": 1.25 * vm_h, "me": me, "z_max": z[kmax],
               "h": h_loop}
        if vcrit > 1.25 * vm_h:
            if m.frequency * b_v / 0.25 <= 1.25 * vm_h:
                print(f"  WARNING mode {k + 1}: Annex G 2026 (St up to 0.25) may not pass G.14; not evaluated")
            checks.append(Check(f"vortex mode {k + 1}: 1.25 vm(h) < vcrit", 1.25 * vm_h, vcrit, "m/s", "top",
                                "E.1.2 (2): not to be investigated"))
            vortex.append(row)
            continue
        re_c = b_v * vcrit / NU_AIR
        cc0, ka_max = table_e9(re_c)
        cc = cc0 * (2.24 if free_top else 1.41)
        iv = site.iv(above(z[kmax]))
        ka = ka_max * max(0.25, 1 - 3 * iv)
        sc = 2 * ds_struct * me / (wind.RHO * b_v**2)
        al = 0.4
        c1 = al**2 / 2 * (1 - sc / (4 * math.pi * ka))
        c2 = wind.RHO * b_v**2 / me * al**2 / ka * cc**2 / ST**4 * b_v / h_loop
        sy = b_v * math.sqrt(c1 + math.sqrt(c1**2 + c2))
        kp = math.sqrt(2) * (1 + 1.2 * math.atan(0.75 * (sc / (4 * math.pi * ka)) ** 4))
        ymax = sy * kp * 1000.0  # mm
        v0 = 0.2 * vm_h
        T = 3.2e7 * raw["basis"]["design_life"]
        N = max(1e4, 2 * T * m.frequency * 0.15 * (vcrit / v0) ** 2 * math.exp(-((vcrit / v0) ** 2)))
        row.update(limit=0.10 * b_v * 1000, Re=re_c, Sc=sc, Ka=ka, Cc=cc, kp=kp, sigma_y=sy * 1000, y_max=ymax, N=N)
        # EN 1991-1-4:2026 Annex G for comparison (vortex.annex_g_2026): le = int(phi^2) over the whole length (the
        # loop between guides follows from phi), Iu by our reading of G.5.4, same me, delta, v0 and life
        le = float(np.trapezoid(phi**2, z)) / 1000.0
        g0 = annex_g_2026(m.frequency, b_v, me, ds_struct, le, 0.0)
        iu_g = iu_annex_g(g0["vcrit"], iv)
        g = annex_g_2026(m.frequency, b_v, me, ds_struct, le, iu_g)
        n_g = max(1e4, 2 * T * m.frequency * 0.15 * (g["vcrit"] / v0) ** 2 * math.exp(-((g["vcrit"] / v0) ** 2)))
        y_g = g["y_max"] * 1000.0 if g["vcrit"] <= 1.25 * vm_h else 0.0  # (G.14)
        row["G2026"] = {"le": le, "Iu": iu_g, "vcrit": g["vcrit"], "St": g["St"], "Re": g["Re"], "Ka": g["Ka"],
                        "Cc": g["Cc"], "kp": g["kp"], "y_max": y_g, "N": n_g}
        gs = annex_g_2026(m.frequency, b_v, me, ds_struct, le, iv)  # site Iu, no low-turbulence case
        row["G2026"]["y_max_site_iu"] = gs["y_max"] * 1000.0 if gs["vcrit"] <= 1.25 * vm_h else 0.0
        row["G2026"]["kp_site_iu"] = gs["kp"]
        print(f"  Annex G 2026 with the site Iu {iv:.3f} (no low-turbulence case): a_VIV {gs['y_max'] * 1000:.0f} mm, "
              f"Ka {gs['Ka']:.3f}, g_R {gs['kp']:.2f}")
        print(f"  Annex G 2026: le {le:.2f} m, vcrit {g['vcrit']:.1f} m/s (St {g['St']:.3f}), Iu {iu_g:.3f}, "
              f"Ka {g['Ka']:.3f}, Cc {g['Cc']:.4f}, g_R {g['kp']:.2f}, a_VIV {y_g:.0f} mm, N {n_g:.3g}")
        vortex.append(row)
        print(f"vortex mode {k + 1}: f {m.frequency:.3f} Hz, vcrit {vcrit:.1f} m/s (1.25 vm {1.25 * vm_h:.1f}), "
              f"Re {re_c:.2g}, Sc {sc:.2f}, Ka {ka:.3f}, me {me:.0f} kg/m, kp {kp:.2f}, y_max {ymax:.0f} mm at "
              f"z {z[kmax] / 1000:.1f} m (h {h_loop:.1f} m), N {N:.3g}")
        for credit, label in ((1.0, "no rib credit"), (3.0, "ribs, ANB E.1.6 factor 3")):
            checks.append(Check(f"vortex amplitude mode {k + 1}, {label}", ymax / credit, 0.10 * b_v * 1000, "mm",
                                "top", "EN 1993-3-2 table 7.1, class 2: 0.10 b"))
    report["vortex"] = vortex

    def vortex_static(row, credit):
        m = bend[row["mode"] - 1]
        shape = m.shape.reshape(-1) / m.ux[int(np.argmax(abs(m.ux)))]
        f = (2 * math.pi * m.frequency) ** 2 * (model.M @ shape) * row["y_max"] / credit * 1e-3  # N
        return beam.solve(model, f.reshape(-1, beam.NDOF))

    # --- stations: base, every thickness step (bottom of the thinner course), flanges, top
    flanges = {f["name"]: f for f in raw.get("flange", ())}
    st = {"BASE": 0.0}
    for a, b in zip(case.segments[:-1], case.segments[1:]):
        if a.t != b.t:
            st[f"T{a.t:g}_{b.t:g}"] = b.z_bottom
    for n, f in flanges.items():
        st[n] = f["z"]
    parts = sorted([0.0] + [f["z"] for f in flanges.values()] + [case.z_top])

    def node(zz):
        return int(np.argmin(abs(z - zz)))

    # --- section and buckling, every course at its bottom (largest moment of the course)
    worst_sec, worst_bk = None, None
    rows = []
    def course_node(s, Mv):
        """Node of the largest design moment in the course: its bottom for a cantilever, a guide for a guided pipe."""
        idx = [i for i in range(len(z)) if s.z_bottom - 1 <= z[i] < s.z_top - 1]
        return max(idx, key=lambda i: (abs(Mv[i]), -i))

    for s in case.segments:
        k = course_node(s, GAMMA_G * G.My + GAMMA_Q * W.My)
        r = (s.d_outer - s.t) / 2
        A, Wel = s.area, s.inertia / (s.d_outer / 2)
        n_ed = GAMMA_G * G.N[k] + GAMMA_Q * W.N[k]
        m_ed = abs(GAMMA_G * G.My[k] + GAMMA_Q * W.My[k])
        length = min(p for p in parts if p > s.z_bottom + 1) - max(p for p in parts if p <= s.z_bottom + 1)
        res = shell.meridional_2007(mat.e, mat.fy, r, s.t, length, raw["basis"]["quality_class"])
        sec = shell.section_check(n_ed, m_ed, A, Wel, mat.fy, where=f"z {z[k] / 1000:.2f} t {s.t:g}")
        bk = shell.buckling_check(n_ed, m_ed, A, Wel, res, where=f"z {z[k] / 1000:.2f} t {s.t:g}")
        rows.append({"z": z[k], "t": s.t, "N": n_ed, "M": m_ed, "sec": sec.utilisation, "buck": bk.utilisation,
                     "s_rd": res["s_rd"], "chi": res["chi"]})
        if worst_sec is None or sec.utilisation > worst_sec.utilisation:
            worst_sec = sec
        if worst_bk is None or bk.utilisation > worst_bk.utilisation:
            worst_bk = bk
    checks += [worst_sec, worst_bk]
    print("\ncourse z (m)   t   N_Ed (kN)  M_Ed (kNm)  section  buckling (chi)")
    for r_ in rows:
        print(f"  {r_['z'] / 1000:6.2f} {r_['t']:4g} {r_['N'] / 1e3:10.1f} {r_['M'] / 1e6:11.0f} {r_['sec']:8.3f} "
              f"{r_['buck']:8.3f} ({r_['chi']:.3f})")
    report["courses"] = rows

    # --- bolts: flanges and anchors, ULS with G favourable
    bolt_sets = [(n, f["z"], f["bolts"], f["size"], f["bolt_circle"], f["grade"]) for n, f in flanges.items()]
    if "base" in raw:
        bb = raw["base"]
        bolt_sets.append(("BASE anchors", 0.0, bb["anchors"], bb["size"], bb["bolt_circle"], bb["grade"]))
    for name, zz, nb, size, dbc, grade in bolt_sets:
        k = node(zz)
        ft = 4 * abs(GAMMA_Q * W.My[k]) / (nb * dbc) + 1.0 * G.N[k] / nb
        ft_rd = 0.9 * FUB[grade] * AS[size] / 1.25
        checks.append(Check(f"bolt tension {nb} x {size} {grade}", max(ft, 0.0), ft_rd, "N", name,
                            "no prying, no preload; G favourable"))

    # --- fatigue: vortex (both variants) and along-wind gusts
    def fatigue(label, ranges_m, cycles_blocks):
        """ranges_m(zz) -> moment range in N mm at level zz; cycles_blocks(range) -> [(range, n)]."""
        out = []
        for s_lo, s_hi in zip(case.segments[:-1], case.segments[1:]):
            if s_lo.t == s_hi.t:
                continue
            zz = s_hi.z_bottom
            if any(abs(zz - f["z"]) < 1 for f in flanges.values()):
                continue
            t1, t2 = s_lo.t, s_hi.t
            scf = 1 + 6 * ((t1 - t2) / 2) / t2 / (1 + (t1 / t2) ** 1.5)  # eccentric thickness step (DNV-RP-C203 form)
            dsig = scf * ranges_m(zz) / (s_hi.inertia / (s_hi.d_outer / 2))
            out.append(("girth butt weld", f"step {t1:g}/{t2:g} z {zz / 1000:.1f}", dsig, f"SCF {scf:.2f}"))
        for zz in raw.get("girth_weld", ()):  # butt welds without a thickness step (case list of z)
            sg = case.segment_at(zz)
            out.append(("girth butt weld", f"z {zz / 1000:.2f}", ranges_m(zz) / (sg.inertia / (sg.d_outer / 2)), ""))
        for n, f in flanges.items():
            s = case.segment_at(f["z"] + 1)
            s_b = case.segment_at(f["z"] - 1)
            for ss, side, dz in ((s_b, "below", -150.0), (s, "above", 150.0)):
                wel = ss.inertia / (ss.d_outer / 2)
                out.append(("flange-shell fillet toe", f"{n} {side}", ranges_m(f["z"]) / wel, ""))
                out.append(("gusset end on shell", f"{n} {side}", ranges_m(f["z"] + dz) / wel, ""))
            ks = min(1.0, (30.0 / float(f["size"][1:])) ** 0.25)
            dsb = 4 * ranges_m(f["z"]) / (f["bolts"] * f["bolt_circle"]) / AS[f["size"]]
            out.append(("bolt in tension", f"{n} {f['size']}", dsb / ks, f"ks {ks:.2f} (range divided by ks)"))
        for zz in raw.get("fatigue", {}).get("girth_welds", ()):  # girth welds at given levels, no step (C3)
            ss = case.segment_at(zz)
            out.append(("girth butt weld", f"girth weld z {zz / 1000:.1f}", ranges_m(zz) / (ss.inertia / (ss.d_outer / 2)), ""))
        if raw.get("fatigue", {}).get("base_weld") and "base" not in raw:  # base detail unknown: shell to base plate only
            s0 = case.segments[0]
            out.append(("shell-base plate T butt weld", "BASE shell to base plate", ranges_m(0.0) / (s0.inertia / (s0.d_outer / 2)), ""))
        if "base" in raw:
            s0 = case.segments[0]
            w0 = s0.inertia / (s0.d_outer / 2)
            out.append(("shell-base plate T butt weld", "BASE shell to base plate", ranges_m(0.0) / w0, ""))
            out.append(("flange-shell fillet toe", "BASE top ring (30) to shell", ranges_m(250.0) / w0, ""))
            out.append(("gusset end on shell", "BASE chair top (250)", ranges_m(250.0) / w0, ""))
            bb = raw["base"]
            ks = min(1.0, (30.0 / float(bb["size"][1:])) ** 0.25)
            dsb = 4 * ranges_m(0.0) / (bb["anchors"] * bb["bolt_circle"]) / AS[bb["size"]]
            out.append(("bolt in tension", f"anchors {bb['size']}", dsb / ks, f"ks {ks:.2f}"))
        res = []
        for det, where, ds, note in out:
            d = miner_blocks(cycles_blocks(ds), DETAILS[det], gmf)
            res.append(Check(f"fatigue {label}: {det} ({DETAILS[det]:g})", d, 1.0, "D", where,
                             f"range {ds:.1f} MPa {note}"))
        return res

    for row in vortex:
        if "y_max" not in row:
            continue
        for credit, label in ((1.0, "vortex, no rib credit"), (3.0, "vortex, ribs /3")):
            V = vortex_static(row, credit)
            sup_v = {sp.name: abs(V.reactions[node(sp.z), 0]) / 1e3 for sp in case.supports if "lateral" in sp.restrains}
            print(f"\nlateral reactions under the vortex inertia load ({label}), kN: "
                  + ", ".join(f"{n_} {v_:.1f}" for n_, v_ in sup_v.items()))
            report.setdefault("vortex_reactions", {})[label] = sup_v
            fat = fatigue(label, lambda zz, V=V: 2 * abs(V.My[node(zz)]), lambda ds, N=row["N"]: [(ds, N)])
            worst = sorted(fat, key=lambda c: -c.utilisation)
            print(f"\nfatigue, {label} (mode {row['mode']}), all details:")
            for c in worst:
                print("  ", c.line())
            checks.append(worst[0])
            # ULS with the vortex inertia load: 1.1 G + 1.4 V, along-wind at vcrit neglected (small at 17 m/s)
            bk_v = None
            for s in case.segments:
                k = course_node(s, GAMMA_G * G.My + GAMMA_Q * V.My)
                length = min(p for p in parts if p > s.z_bottom + 1) - max(p for p in parts if p <= s.z_bottom + 1)
                res = shell.meridional_2007(mat.e, mat.fy, (s.d_outer - s.t) / 2, s.t, length, raw["basis"]["quality_class"])
                c = shell.buckling_check(GAMMA_G * G.N[k] + GAMMA_Q * V.N[k], abs(GAMMA_G * G.My[k] + GAMMA_Q * V.My[k]),
                                         s.area, s.inertia / (s.d_outer / 2), res,
                                         where=f"z {z[k] / 1000:.2f} t {s.t:g}")
                if bk_v is None or c.utilisation > bk_v.utilisation:
                    bk_v = c
            checks.append(Check(f"buckling, 1.1 G + 1.4 vortex ({label})", bk_v.demand, bk_v.capacity, "MPa", bk_v.where,
                                bk_v.note))
    if variants:
        report["vortex_variants"] = vortex_variants(vortex, vortex_static, fatigue, course_node, parts, bolt_sets,
                                                    case, mat, raw, G, node, checks)
    fat_g = fatigue("gust", lambda zz: abs(W.My[node(zz)]), gust_blocks)
    worst_g = max(fat_g, key=lambda c: c.utilisation)
    checks.append(worst_g)

    # --- ovalling: ring frequency of the thinnest course against vortex shedding (E.1.3.1? / E.3 form of r4.py)
    for s in (case.segments[-1],):
        mu_s = mat.density * s.t / 1000.0
        n0 = wind.ovalling_frequency(mat.e * 1e6, s.t / 1000, mat.nu, mu_s, s.d_outer / 1000)
        checks.append(Check("ovalling: 1.25 vm(h) < vcrit,ov", 1.25 * site.vm(above(case.z_top)),
                            s.d_outer / 1000 * n0 / (2 * ST), "m/s", f"t {s.t:g}", f"n0 {n0:.2f} Hz (F.5)"))

    print("\nchecks")
    for c in checks:
        print(" ", c.line())
    report["checks"] = [{"name": c.name, "where": c.where, "demand": c.demand, "capacity": c.capacity,
                         "utilisation": c.utilisation, "note": c.note} for c in checks]
    if out:
        json.dump(report, open(out, "w"), indent=1, default=float)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(*args, no_delta_a="--no-delta-a" in sys.argv, variants="--no-variants" not in sys.argv)
