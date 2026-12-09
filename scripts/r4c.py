"""R4c for a case: play at all guides at once, as contact gaps (active-set iteration on M0).

python scripts/r4c.py cases/C1.toml [play_mm]

The fixed support stays rigid; each guide is a stiff spring that only acts once the pipe has moved
through that guide's gap, ahead or behind (the two add up to the play) (perpendicular to the wind: no gap). Every gap is
taken in turn as 0, 1/4, 1/2, 3/4 and all of the play (125 combinations), for the four R4 wind directions. Characteristic
wind with the R4 cscd and cf; self-weight and friction are left out of the guide forces.
Not calibrated: no reference yet; the gaps are free (no impact, no friction).
"""
import dataclasses
import itertools
import json
import math
import sys

import numpy as np

from chimney import beam, loads, wind
from chimney.case import load

K_SPRING = 1e6  # N/mm, stands for a rigid guide
NDOF = 6


def contact(model, F, nodes, gaps, e, play):
    """Solve with two-sided gap springs along e at the guide nodes.

    gaps[i] is the gap ahead of guide i in the wind direction; the gap behind it is play - gaps[i].
    Returns (Static, guide forces along e, positive in the wind direction)."""
    p = np.array([-e[1], e[0]])
    tol = 1e-6
    # the contact problem is convex, so exactly one contact state is consistent: try them all
    for state in itertools.product((0, 1, -1), repeat=len(nodes)):
        K = model.K.copy()
        Fx = F.copy().reshape(-1)
        for k, g, st in zip(nodes, gaps, state):
            idx = [NDOF * k, NDOF * k + 1]
            K[np.ix_(idx, idx)] += K_SPRING * np.outer(p, p)
            if st:
                stop = g if st > 0 else -(play - g)
                K[np.ix_(idx, idx)] += K_SPRING * np.outer(e, e)
                Fx[idx] += K_SPRING * stop * e
        try:
            S = beam.solve(dataclasses.replace(model, K=K), Fx.reshape(-1, NDOF))
        except np.linalg.LinAlgError:
            continue
        u = [float(S.u[k, :2] @ e) for k in nodes]
        ok = True
        for ui, g, st in zip(u, gaps, state):
            if st == 0:
                ok &= -(play - g) - tol <= ui <= g + tol
            else:
                stop = g if st > 0 else -(play - g)
                ok &= (ui - stop) * st >= -tol
        if ok:
            break
    else:
        raise RuntimeError("no consistent contact state")
    R = [K_SPRING * (ui - (g if st > 0 else -(play - g))) if st else 0.0 for ui, g, st in zip(u, gaps, state)]
    return S, R


def main(path, play=10.0):
    case = load(path)
    r4 = json.load(open(path.replace("cases/", "runs/").replace(".toml", "-R4.json")))
    site = wind.Site(case.raw["site"]["vb0"], case.raw["site"]["terrain"])
    model = beam.build(case)
    guides = [s for s in case.supports if s.name.startswith("GUIDE")]
    # model without the guides (they come back as gap springs)
    bare = beam.build(dataclasses.replace(case, supports=tuple(s for s in case.supports if s not in guides)))
    nodes = [int(np.argmin(abs(bare.z - s.z))) for s in guides]
    worst = {s.name: (0.0, None) for s in guides}
    mmax = (0.0, None)
    for direction in (0.0, 90.0, 180.0, 270.0):
        e = np.array([math.cos(math.radians(direction)), math.sin(math.radians(direction))])
        F = loads.wind_along(case, bare, site, direction, r4["cscd"], r4["cf"])
        for gaps in itertools.product([play * i / 4 for i in range(5)], repeat=len(guides)):
            S, R = contact(bare, F, nodes, gaps, e, play)
            for s, r in zip(guides, R):
                if abs(r) > worst[s.name][0]:
                    worst[s.name] = (abs(r), (direction, gaps))
            m = float(S.M.max()) * 1.4
            if m > mmax[0]:
                mmax = (m, (direction, gaps))
    print(f"play {play:.0f} mm, all guides at once")
    for n, (r, how) in worst.items():
        print(f"{n}: max H_k {r / 1e3:6.2f} kN  (wind {how[0]:.0f} deg, gaps {how[1]})")
    print(f"max wind M_Ed (1.4 W only) {mmax[0] / 1e6:.1f} kNm (wind {mmax[1][0]:.0f} deg, gaps {mmax[1][1]})")
    return worst, mmax


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 10.0)
