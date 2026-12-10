"""Seed study for the vortex time-history (scripts/vortex_rand.py, near-lock-in variant, table E.5 correlation)
for two guides per level, 5 mm play, vortex across the tangential faces, with the pad 10 x 300 x 400 and a
20 mm lug 21.

python scripts/vortex_seeds.py cases/C1.toml SEED [--out F]

Guide stiffness: tangential 10.2 kN/mm per lug (M3 MNA pad and 20 mm lug, elastic part), radial 23.6 kN/mm.
Fatigue per contact event (one cycle of the peak, half the pair force per lug), EN 1993-1-9 (7.1) curve,
gamma_Mf 1.25 (D18), two details (EN 1993-1-9:2005 + AC:2009 table 8.5, load-carrying fillet welds at the lug
root, a = 0.7 x 10 mm pad = 7 mm; checked 2026-12-10):
- weld root, throat stress M / ((t + a) a L), detail 3, category 36* (taken as 36, without the * enhancement);
- lug plate at the weld toe, 6 M / (L t^2), detail 1, category 80 (l about 30 mm); D19: the lug-to-pad welds are
  specified to ISO 5817 level B90 (EN 1090-2 7.6.2).
The --out file keeps the contact peaks per speed, so the damage can be recomputed without a rerun.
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
import vortex_th as VT  # noqa: E402
from chimney import wind  # noqa: E402
from chimney.case import load  # noqa: E402

K_TAN_PAD20 = 10200.0
T, A, L, ARM = 20.0, 7.0, 255.0, 152.5
DETAILS = {"weld root (36*)": (ARM / ((T + A) * A * L), 36.0), "lug toe (80)": (6 * ARM / (L * T ** 2), 80.0)}  # D19


def damage(case, rows, rec, years=50.0):
    site = wind.Site(case.raw["site"]["vb0"], case.raw["site"]["terrain"])
    sig = 0.2 * site.vm(case.z_top / 1000.0) / math.sqrt(2)
    Ty = 3.2e7 * years
    vs = [r["v"] for r in rows]
    dv = np.gradient(vs)
    out = {k: 0.0 for k in DETAILS}
    for r, d in zip(rows, dv):
        scale = Ty * r["v"] / sig ** 2 * math.exp(-r["v"] ** 2 / (2 * sig ** 2)) * d / rec
        for lev in r["peaks"]:
            for pk in lev:
                for k, (per_n, cat) in DETAILS.items():
                    out[k] += VT.sn_damage([pk / 2 * per_n], [scale], cat=cat)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("case")
    ap.add_argument("seed", type=int)
    ap.add_argument("--seconds", type=float, default=300.0)
    ap.add_argument("--mu", type=float, default=VT.MU, help="friction coefficient on the guide faces")
    ap.add_argument("--out")
    a = ap.parse_args()
    VT.MU = a.mu
    case = load(a.case)
    alpha = json.load(open(VR.CAL[True]))["alpha"]
    lv = (2 * VR.K_RAD, 2 * K_TAN_PAD20, 5.0)
    rows, dt, rec = VR.simulate(case, np.arange(5.0, 20.01, 1.0), [lv, lv, lv], alpha, a.seconds,
                                seed=a.seed * 100, off_lock=True, corr_e5=True)
    dmg = damage(case, rows, rec)
    hits = [(r["v"], round(max(r["peak_max"]) / 1e3, 1), round(sum(r["events_per_s"]), 2)) for r in rows
            if max(r["peak_max"]) > 0]
    ymax = max(max(r["ymax_g"]) for r in rows)
    print(f"mu {a.mu} seed {a.seed}: max at guides {ymax:.2f} mm; contacts (v, peak pair kN, events/s) {hits}; Miner " +
          ", ".join(f"{k} {v:.3g}" for k, v in dmg.items()))
    if a.out:
        json.dump({"seed": a.seed, "rows": rows, "damage": dmg, "hits": hits}, open(a.out, "w"), indent=1,
                  default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o))
