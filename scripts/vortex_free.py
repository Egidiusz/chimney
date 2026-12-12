"""Vortex amplitude (EN 1991-1-4 Annex E method 2, with NBN EN 1991-1-4 ANB:2010) for the bending modes of M0
with only some guides in contact, as happens inside the guide play.

python scripts/vortex_free.py cases/C1.toml

E.1.5.3: (E.13) y_max = sigma_y kp; (E.15), (E.16) sigma_y / b; (E.17) kp with the ANB correction (sqrt 2);
Ka = Ka,max Kv (E.27 ANB), Kv = 1 - 3 Iv; constants from table E.9 ANB (Cc x gamma_c, St 0.18, aL 0.4),
interpolated in log Re as in the note to table E.6; Re at vcrit (E.1.3.4). me per F.4 (1) over the loop that
carries the largest deflection; h is the length of that loop (ANB: length on which the excitation acts).
Cycles (E.10) with eps0 = 0.15 (E.1.5.3 (7)), v0 = 0.2 vm (note 2), N >= 1e4.
Not calibrated: no reference example run yet.
"""
import dataclasses
import itertools
import json
import math
import sys

import numpy as np

from chimney import beam, wind
from chimney.case import load

RHO, NU_AIR, ST, AL = 1.25, 15e-6, 0.18, 0.4


def constants(re):
    """Cc and Ka,max for a circular cylinder, table E.9 ANB, log-linear in Re between the tabulated points."""
    pts = [(1e5, 0.02, 2.0), (5e5, 0.005, 0.5), (1e6, 0.01, 1.0)]
    if re <= pts[0][0]:
        return pts[0][1:]
    if re >= pts[-1][0]:
        return pts[-1][1:]
    for (r0, c0, k0), (r1, c1, k1) in zip(pts, pts[1:]):
        if r0 <= re <= r1:
            s = math.log(re / r0) / math.log(r1 / r0)
            return c0 + s * (c1 - c0), k0 + s * (k1 - k0)


def amplitude(case, contacts, site, years=50.0):
    c = dataclasses.replace(case, supports=tuple(s for s in case.supports if not s.name.startswith("GUIDE") or s.name in contacts))
    m = beam.build(c)
    mode = [x for x in beam.modes(m, 6) if x.kind != "axial/torsion"][0]
    phi = np.hypot(mode.ux, mode.uy)
    phi = phi / phi.max()
    z = m.z
    k = int(np.argmax(phi))
    sup = sorted(s.z for s in c.supports)
    lo = max([zz for zz in sup if zz < z[k]], default=z[0])
    hi = min([zz for zz in sup if zz > z[k]], default=z[-1])
    free_top = hi == z[-1]
    sel = (z >= lo - 1e-6) & (z <= hi + 1e-6)
    mass = np.array([(case.pipe_mass(v) + case.nonstructural_mass(v)) * 1000.0 for v in z])  # kg/m
    me = np.trapezoid(mass[sel] * phi[sel] ** 2, z[sel]) / np.trapezoid(phi[sel] ** 2, z[sel])
    h = (hi - lo) / 1000.0
    gamma_c = 2.24 if free_top else 1.41  # table E.9 ANB: (z/h)^2 for the free top, sin for a loop between supports
    b = case.cladding_diameter(z[k]) / 1000.0
    n = mode.frequency
    vcrit = n * b / ST
    re = b * vcrit / NU_AIR
    cc0, ka_max = constants(re)
    cc = cc0 * gamma_c
    zk = max(z[k] / 1000.0, 1.0)
    iv = site.iv(zk)
    kv = max(0.25, 1 - 3 * iv)
    ka = ka_max * kv
    ds = case.raw["basis"]["delta_s"]
    sc = 2 * ds * me / (RHO * b ** 2)
    c1 = AL ** 2 / 2 * (1 - sc / (4 * math.pi * ka))
    c2 = RHO * b ** 2 / me * AL ** 2 / ka * cc ** 2 / ST ** 4 * b / h
    sy = b * math.sqrt(c1 + math.sqrt(c1 ** 2 + c2))
    kp = math.sqrt(2) * (1 + 1.2 * math.atan(0.75 * (sc / (4 * math.pi * ka)) ** 4))
    ymax = sy * kp
    v0 = 0.2 * site.vm(zk)
    T = 3.2e7 * years
    N = max(1e4, 2 * T * n * 0.15 * (vcrit / v0) ** 2 * math.exp(-(vcrit / v0) ** 2))
    at = {s.name: float(ymax * 1000 * phi[int(np.argmin(abs(z - s.z)))]) for s in case.supports}
    return {"contacts": list(contacts), "f": n, "z_max": float(z[k] / 1000), "h": h, "me": me, "b": b,
            "vcrit": vcrit, "1.25vm": 1.25 * site.vm(zk), "Re": re, "Sc": sc, "Ka": ka, "Cc": cc, "kp": kp,
            "y_max_mm": ymax * 1000, "N": N, "y_at_mm": at}


def main(path):
    case = load(path)
    site = wind.Site(case.raw["site"]["vb0"], case.raw["site"]["terrain"])
    guides = [s.name for s in case.supports if s.name.startswith("GUIDE")]
    rows = []
    for r in range(1, len(guides) + 1):
        for comb in itertools.combinations(guides, r):
            a = amplitude(case, comb, site)
            rows.append(a)
            print(f"{'+'.join(g[-1] for g in comb):6s} f {a['f']:5.2f} Hz vcrit {a['vcrit']:5.1f} m/s (1.25vm {a['1.25vm']:4.1f})"
                  f" Re {a['Re']:.2g} Sc {a['Sc']:5.1f} Ka {a['Ka']:.2f} Cc {a['Cc']:.4f} me {a['me']:5.0f} kg/m h {a['h']:4.1f} m"
                  f" y_max {a['y_max_mm']:6.1f} mm at z {a['z_max']:.1f}, N {a['N']:.2g}; at guides "
                  + ", ".join(f"{k[-1]}: {v:.1f}" for k, v in a["y_at_mm"].items() if k.startswith("GUIDE")))
    return rows


if __name__ == "__main__":
    main(sys.argv[1])
