"""Run M0 modal for a case in both bending planes and print and save the lowest modes.

python scripts/modes.py cases/C1.toml [runs/C1-R1.json]
"""
import json
import sys

import numpy as np

from chimney import beam
from chimney.case import load


def where(z, u, case):
    """Name the part of the pipe where the mode shape is largest."""
    k = int(np.argmax(abs(u)))
    bounds = sorted([0.0] + [s.z for s in case.supports] + [case.z_top])
    for a, b in zip(bounds[:-1], bounds[1:]):
        if a <= z[k] <= b:
            return f"{a / 1000:.2f}-{b / 1000:.2f} m", float(z[k])
    return "?", float(z[k])


def main(path, out=None):
    case = load(path)
    result = {"case": case.id, "elbow_mass": case.elbow_mass()}
    for plane in ("x", "y"):
        for cold in (False, True):
            model = beam.build(case, plane, cold)
            key = f"{plane}_{'cold' if cold else 'hot'}"
            rows = []
            for m in beam.modes(model, 6):
                part, zmax = where(model.z, m.u, case)
                rows.append({"f": m.frequency, "max_at": zmax, "part": part, "modal_mass": m.modal_mass})
            result[key] = rows
            result["total_mass"] = model.total_mass
            print(key, "total mass", round(model.total_mass, 1), "kg")
            for r in rows:
                print(f"  {r['f']:8.3f} Hz  max at z = {r['max_at'] / 1000:6.2f} m ({r['part']}), modal mass {r['modal_mass']:.0f} kg")
    if out:
        json.dump(result, open(out, "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:])
