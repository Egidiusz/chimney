"""Checks of the fixed support B-B (C1): bolts, welds and fatigue, from the M2 runs.

python scripts/bb_checks.py [--vortex runs/C1-BBV-*.json ...]

Inputs: runs/C1-R5-pad.json (M2 with pad pos 20, design combinations 1.1 G + 1.4 (W + friction), bolt reactions)
and runs/C1-R5-ranges.json (M2 without gravity: characteristic wind K000-K270 and a unit lateral force of 1 kN at
B-B, HX1 and HY1). Each bracket's force is the sum of its four bolt reactions.

Assumptions (Jan, 2026-12-11): bolts M16 grade 8.8 (As 157 mm2), fillet welds a = 0.7 t_min (CASES.md:
gusset-pad 0.7 x 8, gusset-plate 0.7 x 10, pad-pipe 0.7 x 8), S235JR fu 360 MPa.

Checks (EN 1993-1-8:2005):
- bolt tension F_t,Rd = k2 fub As / gamma_M2 (table 3.4), shear F_v,Rd = 0.6 fub As / gamma_M2 (table 3.4, threads in
  the shear plane), bearing F_b,Rd = k1 alpha_b fu d t / gamma_M2 (table 3.4) with e1 30, e2 25, d0 18, interaction
  F_v/F_v,Rd + F_t/(1.4 F_t,Rd) (table 3.4);
- fillet welds by the simplified method (4.5.3.3): resultant force per length <= f_vw,d a,
  f_vw,d = fu / sqrt(3) / (beta_w gamma_M2) (4.4), beta_w 0.8 (table 4.1); weld groups taken elastic, with the
  pad bearing on the pipe ignored (conservative).
Fatigue (EN 1993-1-9, gamma_Mf 1.25, D18): weld throat stress ranges against category 36 (36*, taken as 36, the
lowest category, for every weld at B-B); wind: the full characteristic stress as the range against the cut-off
(as R4); vortex: Miner sum on the rainflow ranges of the lateral force at B-B (scripts/bb_vortex.py).
D21 (closed bracket): gusset-plate weld from the pad face to r1; plate-to-pad double fillet a_plate_pad carrying the
whole bracket force (strength only; its fatigue is in scripts/bb_hotspot.py).
Not calibrated: hand checks on model forces; no reference.
"""
import argparse
import glob
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import vortex_th as VT  # noqa: E402
from chimney.case import load  # noqa: E402
from chimney.result import Check  # noqa: E402

GM2, BW, FU, FUB, AS, D, D0 = 1.25, 0.8, 360.0, 800.0, 157.0, 16.0, 18.0
FVWD = FU / math.sqrt(3) / (BW * GM2)


def bracket_forces(bolts, side, r_face, z_lever):
    """Sum of the bolt reactions of one bracket (side +1: x > 0) in the bracket axes: V (up), Hr (outward
    radial), Ht (tangential), M (moment of the bolt reactions about the pad face line plus Hr times the lever
    from the plate to the middle of the gusset-pad weld). Units N, N mm."""
    V = Hr = Ht = M = 0.0
    for x, y, fx, fy, fz in bolts:
        if np.sign(x) != side:
            continue
        V += fz
        Hr += side * fx
        Ht += side * fy
        M += fz * (abs(x) - r_face)
    return {"V": V, "Hr": Hr, "Ht": Ht, "M": M + Hr * z_lever}


def bolt_checks(bolts, t_plate):
    k1 = min(2.8 * 25.0 / D0 - 1.7, 2.5)
    ab = min(30.0 / (3 * D0), FUB / FU, 1.0)
    ft_rd = 0.9 * FUB * AS / GM2
    fv_rd = 0.6 * FUB * AS / GM2
    fb_rd = k1 * ab * FU * D * t_plate / GM2
    ft = max(max(-b[4], 0.0) for b in bolts)
    fv = max(math.hypot(b[2], b[3]) for b in bolts)
    inter = max(math.hypot(b[2], b[3]) / fv_rd + max(-b[4], 0.0) / (1.4 * ft_rd) for b in bolts)
    return [Check("bolt tension M16 8.8", ft, ft_rd, "N", "B-B", "table 3.4"),
            Check("bolt shear M16 8.8", fv, fv_rd, "N", "B-B", "table 3.4, threads in the shear plane"),
            Check("bolt bearing on plate 12 mm", fv, fb_rd, "N", "B-B", f"table 3.4, k1 {k1:.2f}, alpha_b {ab:.3f}"),
            Check("bolt shear + tension", inter, 1.0, "-", "B-B", "table 3.4")]


def weld_forces(f, h_g, l_gp, pad_h, pad_b):
    """Resultant force per unit length (N/mm) in the three weld groups of one bracket."""
    gp = math.sqrt((f["V"] / (4 * h_g)) ** 2 + (6 * f["M"] / (4 * h_g ** 2)) ** 2 + (f["Ht"] / (4 * h_g)) ** 2)
    gb = math.hypot(f["V"] / (4 * l_gp), f["Hr"] / (4 * l_gp))
    per = 2 * (pad_h + pad_b)
    inertia = 2 * pad_b * (pad_h / 2) ** 2 + 2 * pad_h ** 3 / 12
    pp = math.sqrt((f["V"] / per) ** 2 + (f["M"] * (pad_h / 2) / inertia + f["Hr"] / per) ** 2 + (f["Ht"] / per) ** 2)
    return {"gusset-pad": gp, "gusset-plate": gb, "pad-pipe": pp}


def plate_pad_force(f, l_pp):
    """D21 plate-to-pad double fillet: the whole bracket force through it (conservative), N/mm per fillet."""
    return math.sqrt(f["V"] ** 2 + f["Hr"] ** 2 + f["Ht"] ** 2) / (2 * l_pp)


THROATS = {"gusset-pad": 0.7 * 8.0, "gusset-plate": 0.7 * 10.0, "pad-pipe": 0.7 * 8.0}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vortex", nargs="*", default=[])
    a = ap.parse_args()
    case = load("cases/C1.toml")
    br = case.raw["bottom"]["bracket"]
    seg = case.segments[0]
    r_face = seg.d_outer / 2 + br["pad"]["t"]
    z_lever = br["h_gusset"] / 2
    closed = br.get("closed", False)
    r_in = (seg.d_outer / 2 + br["pad"]["t"]) if closed else br["r_plate"][0]
    geo = dict(h_g=br["h_gusset"], l_gp=br["r_plate"][1] - r_in, pad_h=br["pad"]["length"], pad_b=br["pad"]["chord"])
    if closed:  # D21: plate-to-pad double fillet a_plate_pad along the curved inner edge
        THROATS["plate-pad"] = br["a_plate_pad"]
        l_pp = 2 * r_face * math.asin(br["w_plate"] / 2 / r_face)
    des = json.load(open("runs/C1-R5-pad.json"))["cases"]
    rng = json.load(open("runs/C1-R5-ranges.json"))["cases"]
    checks = []
    allb = [b for c in des.values() for b in c["bolts"]]
    checks += bolt_checks(allb, br["t_plate"])
    worst = {k: 0.0 for k in THROATS}
    if closed:
        worst["plate-pad"] = 0.0
    for c in des.values():
        for side in (1, -1):
            bf = bracket_forces(c["bolts"], side, r_face, z_lever)
            wf = weld_forces(bf, **geo)
            if closed:
                wf["plate-pad"] = plate_pad_force(bf, l_pp)
            for k in worst:
                worst[k] = max(worst[k], wf[k])
    for k, fw in worst.items():
        checks.append(Check(f"fillet weld {k}", fw, FVWD * THROATS[k], "N/mm", "B-B",
                            f"4.5.3.3, a = {THROATS[k]:.1f} mm" + (" (D21)" if k == "plate-pad" else " (assumed 0.7 t_min)")))
    # fatigue, wind: full characteristic as the range, cut-off of category 36
    cut = 0.405 * 36.0 / VT.GAMMA_MF
    wk = {k: 0.0 for k in THROATS}
    for name in ("K000", "K090", "K180", "K270"):
        for side in (1, -1):
            bf = bracket_forces(rng[name]["bolts"], side, r_face, z_lever)
            wf = weld_forces(bf, **geo)
            if closed:
                wf["plate-pad"] = plate_pad_force(bf, l_pp)
            for k in wk:
                if k in wf:
                    wk[k] = max(wk[k], wf[k] / THROATS[k])
    for k, s in wk.items():
        checks.append(Check(f"fatigue wind, weld {k}, below cut-off", s, cut, "MPa", "B-B", "category 36, gamma_Mf 1.25"))
    # base metal at the weld toes: hot-spot method on the refined M2, scripts/bb_hotspot.py (supersedes the
    # von Mises screening of the coarse mesh)
    # fatigue, vortex: stress per kN of lateral force at B-B, worst direction and bracket
    per_kn = {k: 0.0 for k in THROATS}
    for name in ("HX1", "HY1"):
        for side in (1, -1):
            wf = weld_forces(bracket_forces(rng[name]["bolts"], side, r_face, z_lever), **geo)
            for k in per_kn:
                if k in wf:
                    per_kn[k] = max(per_kn[k], wf[k] / THROATS[k])
    for g, label in (("PAD_EDGE", "pipe at pad edge"), ("SUPB_W1", "pad at gusset root"), ("GUSSET", "gusset (M2 peak)"),
                     ("PLATE", "base plate (M2 peak)")):
        per_kn[label] = max(rng[n][g][lv][0] for n in ("HX1", "HY1") for lv in ("SUP", "INF"))
    files = [f for p in a.vortex for f in glob.glob(p)]
    dmg = {}
    for f in files:
        d = json.load(open(f))
        for k, spk in per_kn.items():
            tot = 0.0
            for r in d["rows"]:
                for comp in ("x", "y"):
                    tot += VT.sn_damage([x * spk for x in r[comp]["ranges"]],
                                        [c * r["scale"] for c in r[comp]["counts"]], cat=36.0)
            dmg.setdefault(k, []).append(tot)
    for k, v in dmg.items():
        checks.append(Check(f"fatigue vortex, {k}, Miner (largest seed)", max(v), 1.0, "-", "B-B",
                            f"category 36, {len(v)} seeds, {per_kn[k]:.2f} MPa/kN"))
    for c in checks:
        print(" ", c.line())
    json.dump({"checks": [c.__dict__ for c in checks], "per_kn": per_kn, "wind_ranges": wk},
              open("runs/C1-BB-checks.json", "w"), indent=1)


if __name__ == "__main__":
    main()
