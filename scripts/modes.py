"""Run M0 modal for a case and print and save the lowest modes (R1).

python scripts/modes.py cases/C1.toml [runs/C1-R1.json]
"""
import json
import sys

import numpy as np

from chimney import beam
from chimney.case import load


def main(path, out=None):
    case = load(path)
    result = {"case": case.id, "elbow_mass": case.elbow_mass() if case.elbow else None}
    for cold in (False, True):
        model = beam.build(case, cold)
        rows = []
        for m in beam.modes(model, 12):
            k = int(np.argmax(abs(m.shape[:, :3]).max(axis=1)))
            rows.append({"f": m.frequency, "kind": m.kind, "max_at": float(model.z[k]), "modal_mass": m.modal_mass})
        key = "cold" if cold else "hot"
        result[key] = rows
        result["total_mass"] = model.total_mass
        print(key, "total mass", round(model.total_mass, 1), "kg")
        for r in rows:
            print(f"  {r['f']:8.3f} Hz  {r['kind']:14s} max at z = {r['max_at'] / 1000:6.2f} m")
    if out:
        json.dump(result, open(out, "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:])
