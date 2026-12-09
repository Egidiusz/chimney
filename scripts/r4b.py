"""R4b for a case: guide play. Each guide level in turn starts disengaged; where the pipe moves more
than the play at that level, the guide engages after the play (linear, superposition of a unit load).

python scripts/r4b.py cases/C1.toml [play_mm] [runs/C1-R4b.json]

Characteristic wind along (the four R4 directions, same cscd and cf as R4) and the ULS section moment
with gamma_G 1.1 and gamma_Q 1.4. Friction at the guides is left out here (R4 shows it is small).
Not calibrated: the play is taken as a free gap on the full value at every direction.
"""
import dataclasses
import json
import math
import sys

import numpy as np

from chimney import beam, loads, wind
from chimney.case import load

GAMMA_G, GAMMA_Q = 1.1, 1.4


def run(case, site, cscd, cf, play):
    rows = []
    guides = [s for s in case.supports if s.name.startswith("GUIDE")]
    for off in [None] + guides:
        sup = tuple(s for s in case.supports if s is not off)
        c = dataclasses.replace(case, supports=sup)
        m = beam.build(c)
        G = beam.solve(m, loads.self_weight(c, m))
        res = {"disengaged": off.name if off else "none", "R": {}, "M_max": 0.0, "u_gap": 0.0}
        for direction in (0.0, 90.0, 180.0, 270.0):
            F = loads.wind_along(c, m, site, direction, cscd, cf)
            W = beam.solve(m, F)
            if off is not None:
                k = int(np.argmin(abs(m.z - off.z)))
                u = W.u[k, :2]
                umag = math.hypot(*u)
                res["u_gap"] = max(res["u_gap"], umag)
                if umag > play:
                    e = u / umag
                    unit = np.zeros_like(F)
                    unit[k, :2] = -e
                    U = beam.solve(m, unit)
                    r = (umag - play) / float(e @ (-U.u[k, :2]))
                    W = beam.solve(m, F + r * unit)
                    res["R"][off.name] = max(res["R"].get(off.name, 0.0), r)
            M = np.hypot(GAMMA_G * G.Mx + GAMMA_Q * W.Mx, GAMMA_G * G.My + GAMMA_Q * W.My)
            res["M_max"] = max(res["M_max"], float(M.max()))
            for s in sup:
                k = int(np.argmin(abs(m.z - s.z)))
                res["R"][s.name] = max(res["R"].get(s.name, 0.0), float(math.hypot(*W.reactions[k, :2])))
        rows.append(res)
    return rows


def main(path, play=10.0, out=None):
    case = load(path)
    r4 = json.load(open(path.replace("cases/", "runs/").replace(".toml", "-R4.json")))
    site = wind.Site(case.raw["site"]["vb0"], case.raw["site"]["terrain"])
    rows = run(case, site, r4["cscd"], r4["cf"], play)
    names = [s.name for s in case.supports]
    print(f"play {play:.0f} mm; characteristic H reactions (kN), ULS max M_Ed (kNm)")
    print("disengaged   u_free(mm) " + " ".join(f"{n:>10s}" for n in names) + "   M_Ed")
    for r in rows:
        print(f"{r['disengaged']:12s} {r['u_gap']:9.1f} " + " ".join(f"{r['R'].get(n, 0) / 1e3:10.2f}" for n in names)
              + f" {r['M_max'] / 1e6:7.2f}")
    if out:
        json.dump({"play": play, "rows": rows}, open(out, "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 10.0, sys.argv[3] if len(sys.argv) > 3 else None)
