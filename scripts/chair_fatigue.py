"""C2-R4 post-processing: hot-spot stresses at the base chair (M3 unit cases) under the vortex moment range of R3,
and the Miner sums against the hot-spot categories of EN 1993-1-9 Annex B (recalled, to check: 90 for a
load-carrying fillet weld toe, 100 for a full-penetration T toe).

python scripts/chair_fatigue.py cases/C2.toml runs/C2-R4/chair.json runs/C2-R3.json

Hot spot (IIW type a): 1.67 sigma(0.4 t) - 0.67 sigma(1.0 t), meridional surface stress, per angle and surface,
for M (1e9 N mm) and V (1e5 N) at z_top of M3, combined with the M0 vortex section forces at that level.
"""
import json
import math
import sys
import importlib.util
from pathlib import Path

import numpy as np

from chimney import beam
from chimney.case import load

spec = importlib.util.spec_from_file_location("ss", Path(__file__).with_name("selfsupporting.py"))
ss = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ss)

CATS = {"BASE": ("shell to base plate, T toe", 100.0), "RINGB": ("top ring, lower fillet toe", 90.0),
        "RINGT": ("top ring, upper fillet toe", 90.0)}


def hot_spots(row, loc):
    out = {}
    for lev in ("SUP", "INF"):
        a = {round(x, 2): v for x, v in row[f"HS_{loc}_04"][lev]}
        b = {round(x, 2): v for x, v in row[f"HS_{loc}_10"][lev]}
        for ang in a:
            out[(lev, ang)] = 1.67 * a[ang] - 0.67 * b[ang]
    return out


def main(case_path, chair_json, r3_json):
    case = load(case_path)
    raw = case.raw
    d = json.load(open(chair_json))
    r3 = json.load(open(r3_json))
    gmf = raw["basis"]["gamma_mf"]
    model = beam.build(case)
    m1 = [m for m in beam.modes(model, 8) if m.kind == "x"][0]
    vx = [v for v in r3["vortex"] if v["mode"] == 1][0]
    shape = m1.shape.reshape(-1) / m1.ux[-1]
    k = int(np.argmin(abs(model.z - raw["chair"]["z_top"])))
    s0 = case.segments[0]
    wel = s0.inertia / (s0.d_outer / 2)
    print(f"vortex mode 1: y_max {vx['y_max']:.0f} mm, N {vx['N']:.3g}")
    rows = []
    for credit, label in ((1.0, "no rib credit"), (3.0, "ribs / 3")):
        f = (2 * math.pi * m1.frequency) ** 2 * (model.M @ shape) * vx["y_max"] / credit * 1e-3
        V = beam.solve(model, f.reshape(-1, beam.NDOF))
        M_amp, V_amp = abs(V.My[k]), abs(V.Vx[k])
        nominal = 2 * abs(V.My[0]) / wel
        for bound in ("ANCHORS", "BEDDED"):
            for loc, (name, cat) in CATS.items():
                hm, hv = hot_spots(d[f"{bound}_M"], loc), hot_spots(d[f"{bound}_V"], loc)
                # the moment at the model top and the shear act in the same sense (vortex inertia towards +x)
                hs = max(abs(hm[key] * M_amp / 1e9 + hv[key] * V_amp / 1e5) for key in hm)
                dsig = 2 * hs
                D = ss.miner_blocks([(dsig, vx["N"])], cat, gmf)
                rows.append({"credit": label, "bound": bound, "detail": name, "cat": cat, "range": dsig,
                             "scf_vs_base_nominal": dsig / nominal, "miner": D})
                print(f"{label:14s} {bound:8s} {name:28s} cat {cat:4.0f}: hot-spot range {dsig:6.1f} MPa "
                      f"({dsig / nominal:4.2f} x nominal at the base {nominal:.0f}), Miner {D:8.1f}")
    json.dump(rows, open(Path(chair_json).with_name("chair_fatigue.json"), "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:])
