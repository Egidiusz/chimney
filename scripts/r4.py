"""R4 for a case: static load cases on M0, wind actions, and the hand checks on the beam forces.

python scripts/r4.py cases/C1.toml [runs/C1-R4.json]

Prints the inputs it derives (wind, structural factor, force coefficient), the governing section forces and
reactions, and every check as demand / capacity.
"""
import json
import math
import sys

import numpy as np

from chimney import beam, loads, shell, wind
from chimney.case import load
from chimney.result import Check

GAMMA_G, GAMMA_Q = 1.1, 1.4  # EN 1993-3-2 table A.2, reliability class 2 (ANB to check)
K_ROUGH = 0.2  # mm, equivalent roughness of the aluminium cladding, taken as galvanised steel (table 7.13)


def main(path, out=None):
    case = load(path)
    raw = case.raw
    site = wind.Site(raw["site"]["vb0"], raw["site"]["terrain"])
    model = beam.build(case)
    modes = beam.modes(model, 12)
    n1 = modes[0].frequency
    z_top_m = case.z_top / 1000.0
    b = case.cladding_diameter(case.z_top) / 1000.0
    seg = case.segments[0]
    area, w_el = seg.area, seg.inertia / (seg.d_outer / 2)
    mat = case.material
    report = {"n1": n1}
    print(f"f1 = {n1:.3f} Hz, b = {b:.4f} m, mass {model.total_mass:.0f} kg")

    # --- wind actions
    qp_top = site.qp(z_top_m)
    re = wind.reynolds(b, wind.peak_speed(qp_top))
    cf0 = wind.cf0_cylinder(re, K_ROUGH / (b * 1000))
    psi = 1.0  # end-effect factor taken as 1 (conservative; table 7.16 ANB not used)
    cf = cf0 * psi
    mass_per_m = (case.pipe_mass(0) + case.nonstructural_mass(0)) * 1000
    delta_s = raw["basis"]["delta_s"]
    delta_a = wind.aerodynamic_damping(cf, b, site.vm(0.6 * z_top_m), n1, mass_per_m)
    sf = wind.structural_factor(site, z_top_m, b, n1, delta_s + delta_a)
    cscd = max(1.0, sf["cscd"])
    print(f"qp(top) = {qp_top:.0f} Pa, vm(top) = {site.vm(z_top_m):.2f} m/s, Re = {re:.3g}, cf0 = {cf0:.3f}, "
          f"cf = {cf:.3f}")
    print(f"Annex B: cscd = {sf['cscd']:.3f} (B2 {sf['B2']:.3f}, R2 {sf['R2']:.4f}, kp {sf['kp']:.2f}, "
          f"delta {delta_s + delta_a:.4f}); used cscd = {cscd:.3f}")
    report.update(qp_top=qp_top, re=re, cf0=cf0, cf=cf, cscd_annex_b=sf["cscd"], cscd=cscd, delta_a=delta_a)

    # --- vortex shedding and ovalling criteria (E.1.2, E.1.3.1 (2))
    checks = []
    vm_top = site.vm(z_top_m)
    for m in modes:
        if m.kind == "axial/torsion":
            continue
        k = int(np.argmax(np.hypot(m.ux, m.uy)))
        z_at = model.z[k] / 1000.0
        vcrit = wind.critical_velocity(m.frequency, b)
        checks.append(Check(f"vortex: 1.25 vm < vcrit ({m.kind}, {m.frequency:.2f} Hz)", 1.25 * site.vm(max(z_at, 1)),
                            vcrit, "m/s", f"z = {z_at:.2f} m", "E.1.2 (2): not to be investigated if ok"))
        if len(checks) >= 4:
            break
    mu_s = mat.density * seg.t / 1000.0
    n0 = wind.ovalling_frequency(mat.e * 1e6, seg.t / 1000, mat.nu, mu_s, seg.d_outer / 1000)
    checks.append(Check("ovalling: 1.25 vm < vcrit,oval", 1.25 * vm_top, b * n0 / (2 * 0.18), "m/s", "free top",
                        f"n0 = {n0:.1f} Hz (F.5), (E.3)"))

    # --- static load cases
    G = beam.solve(model, loads.self_weight(case, model))
    worst = {}
    for direction in (0.0, 90.0, 180.0, 270.0):
        W = beam.solve(model, loads.wind_along(case, model, site, direction, cscd, cf))
        Tf = beam.solve(model, loads.guide_friction(case, model, W.reactions))
        N = GAMMA_G * G.N + GAMMA_Q * (W.N + Tf.N)
        Mx = GAMMA_G * G.Mx + GAMMA_Q * (W.Mx + Tf.Mx)
        My = GAMMA_G * G.My + GAMMA_Q * (W.My + Tf.My)
        M = np.hypot(Mx, My)
        T = GAMMA_G * G.T + GAMMA_Q * W.T
        worst[direction] = {"N": N, "M": M, "T": T, "W": W, "Tf": Tf}
        top_disp = math.hypot(*W.u[-1, :2])
        print(f"wind {direction:5.0f} deg: max M_Ed {M.max() / 1e6:7.2f} kNm at z = {model.z[np.argmax(M)] / 1000:.2f} m,"
              f" N_Ed at support {N[np.argmin(abs(model.z - 2482))] / 1e3:7.1f} kN, top deflection (char) "
              f"{top_disp:.1f} mm")

    # governing section forces per station
    stations = {s.name: s.z for s in case.supports} | case.stations
    stations |= {"FLANGE_1": 5017.0, "FLANGE_2": 17068.0}
    rows = []
    for name, zz in sorted(stations.items(), key=lambda kv: kv[1]):
        k = int(np.argmin(abs(model.z - zz)))
        d = max(worst, key=lambda dd: worst[dd]["M"][k])
        rows.append({"station": name, "z": float(model.z[k]), "N": float(worst[d]["N"][k]),
                     "M": float(worst[d]["M"][k]), "T": float(worst[d]["T"][k]), "dir": d})
    print("\nstation              z (m)    N_Ed (kN)   M_Ed (kNm)  T_Ed (kNm)  wind")
    for r in rows:
        print(f"{r['station']:18s} {r['z'] / 1000:7.2f} {r['N'] / 1e3:11.1f} {r['M'] / 1e6:12.2f} {r['T'] / 1e6:11.2f}"
              f" {r['dir']:6.0f}")
    report["stations"] = rows

    # support reactions (characteristic wind, the largest over the directions)
    print("\nsupport        H_k wind (kN)  V_k G (kN)  friction (kN)")
    reac = []
    for s in case.supports:
        k = int(np.argmin(abs(model.z - s.z)))
        h = max(math.hypot(*worst[d]["W"].reactions[k, :2]) for d in worst)
        v = G.reactions[k, 2]
        fr = max(abs(worst[d]["Tf"].reactions[k, 2]) for d in worst)
        reac.append({"support": s.name, "H_wind_k": h, "V_G_k": v})
        print(f"{s.name:12s} {h / 1e3:13.2f} {v / 1e3:11.2f} {fr / 1e3:13.2f}")
    report["reactions"] = reac

    # --- section and buckling at every node, worst direction
    k_max = max(range(len(model.z)), key=lambda k: max(worst[d]["M"][k] for d in worst))
    s_res = shell.meridional_2007(mat.e, mat.fy, (seg.d_outer - seg.t) / 2, seg.t, 8164.0,
                                  raw["basis"]["quality_class"])
    best = (None, -1.0)
    for d in worst:
        for k in range(len(model.z)):
            u = shell.section_stress(worst[d]["N"][k], worst[d]["M"][k], area, w_el)
            if u > best[1]:
                best = ((d, k), u)
    (d, k), _ = best
    checks.append(shell.section_check(worst[d]["N"][k], worst[d]["M"][k], area, w_el, mat.fy,
                                      where=f"z = {model.z[k] / 1000:.2f} m"))
    bk = max(((d, k) for d in worst for k in range(len(model.z))),
             key=lambda dk: max(0, -worst[dk[0]]["N"][dk[1]]) / area + worst[dk[0]]["M"][dk[1]] / w_el)
    checks.append(shell.buckling_check(worst[bk[0]]["N"][bk[1]], worst[bk[0]]["M"][bk[1]], area, w_el, s_res,
                                       where=f"z = {model.z[bk[1]] / 1000:.2f} m"))

    # --- deflection (reported; EN 1993-3-2 7.2 (1) recommends h/50)
    top = max(math.hypot(*worst[d]["W"].u[-1, :2]) for d in worst)
    checks.append(Check("top deflection, characteristic wind", top, case.z_top / 50, "mm", "top",
                        "reported only (Jan); h/50 quoted"))

    # --- seismic screening, NBN EN 1998-1 ANB spectrum (3.2.2.5), lateral force against wind
    sei = raw["site"]["seismic"]
    ag = sei["ag"] * 9.81 * sei["importance"]
    S, TB, TC, TD = (1.15, 0.2, 0.6, 2.0) if sei["ground"] == "C" else (1.35, 0.2, 0.8, 2.0)
    T1 = 1.0 / n1
    q = sei["q"]
    sd = ag * S * (2 / 3 + T1 / TB * (2.5 / q - 2 / 3)) if T1 < TB else ag * S * 2.5 / q
    F_eq = sd * model.total_mass  # N, all mass in the first mode (upper bound)
    F_wind = max(np.sum(np.hypot(worst[d]["W"].reactions[:, 0], worst[d]["W"].reactions[:, 1])) for d in worst)
    checks.append(Check("seismic screening: F_E,d / (1.4 F_W,k)", F_eq, GAMMA_Q * F_wind, "N", "all supports",
                        f"Sd(T1 = {T1:.3f} s) = {sd:.2f} m/s2 on the whole mass; < 1 means wind governs"))

    # --- flanged joints DN700 PN10 (D11: bolts not preloaded): bolt tension from N and M on the bolt circle
    BOLT_CIRCLE, N_BOLTS, AS_M27 = 840.0, 24, 459.0  # EN 1092-1 DN700 PN10 (bolt circle from memory, to check)
    for r in rows:
        if r["station"].startswith("FLANGE"):
            # G favourable (gamma 1.0) and guide friction reversed (pipe cooling down, friction pulls up)
            kf = int(np.argmin(abs(model.z - r["z"])))
            f_t = max(4 * worst[d]["M"][kf] / (N_BOLTS * BOLT_CIRCLE)
                      + (G.N[kf] - GAMMA_Q * worst[d]["Tf"].N[kf]) / N_BOLTS for d in worst)
            ft_rd = 0.9 * 700.0 * AS_M27 / 1.25  # A2-70: fub = 700 MPa, k2 = 0.9, gamma_M2 = 1.25 (EN 1993-1-8 t. 3.4)
            checks.append(Check("flange bolt tension (no preload, no prying)", max(f_t, 0.0), ft_rd, "N",
                                r["station"], f"F_t = 4M/(n d) + N/n = {f_t / 1e3:.1f} kN: "
                                + ("joint stays closed" if f_t <= 0 else "prying to add")))

    # --- fatigue from along-wind gusts (vortex shedding excluded above): the full characteristic wind stress as
    # the range, against the cut-off limit of the lowest detail category 36 (EN 1993-1-9 7.1, (7.1) to (7.3))
    k = int(np.argmax([max(worst[d]["M"][kk] for d in worst) for kk in range(len(model.z))]))
    m_wk = max(math.hypot(worst[d]["W"].Mx[k], worst[d]["W"].My[k]) for d in worst)
    dsl = 0.549 * 0.737 * 36.0
    gamma_mf = 1.25  # D18: NBN EN 1993-1-9 ANB table 3.1 ANB, highest value
    checks.append(Check("fatigue: wind stress range below cut-off", m_wk / w_el, dsl / gamma_mf, "MPa",
                        f"z = {model.z[k] / 1000:.2f} m", "class 36, gamma_Mf 1.25: no damage if ok"))

    print("\nchecks")
    for c in checks:
        print(" ", c.line())
    report["checks"] = [{"name": c.name, "where": c.where, "demand": c.demand, "capacity": c.capacity,
                         "utilisation": c.utilisation, "note": c.note} for c in checks]
    report["buckling"] = s_res
    if out:
        json.dump(report, open(out, "w"), indent=1, default=float)


if __name__ == "__main__":
    main(*sys.argv[1:])
