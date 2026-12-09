"""Compare M0 (Python beam) with M1 (Code_Aster beam) modes for a case: R2 of the run list.

python scripts/compare_modes.py cases/C1.toml runs/C1-R2 [runs/C1-R2-compare.json]
"""
import json
import sys

import numpy as np

from chimney import aster, beam
from chimney.case import load


def classify(r, i, z):
    dx, dy = np.array(r["dx"][i]), np.array(r["dy"][i])
    ax, ay = abs(dx).max(), abs(dy).max()
    if max(ax, ay) < 1e-3:  # normalised to 1 on the largest translation: that is DZ or a rotation
        return "axial/torsion", None
    plane = "x" if ax >= ay else "y"
    shape = dx if plane == "x" else dy
    return plane, shape / shape[np.argmax(abs(shape))]


def main(path, folder, out=None, no_elbow=False):
    case = load(path)
    if no_elbow:
        import dataclasses
        case = dataclasses.replace(case, elbow=None)
    r = aster.modes(case, folder)
    assert r.ok, r.log
    z = np.array(r.results["z"])
    rows = []
    for plane in ("x", "y"):
        m0 = beam.modes(beam.build(case, plane), 6)
        m1 = [(f, s) for i, f in enumerate(r.results["freq"]) for p, s in [classify(r.results, i, z)] if p == plane]
        for k, mode in enumerate(m0):
            macs = [float((mode.u @ s1) ** 2 / ((mode.u @ mode.u) * (s1 @ s1))) for _, s1 in m1]
            if not macs:
                break
            j = int(np.argmax(macs))  # the M1 mode of the same plane with the most similar shape
            f1, s1 = m1[j]
            mac = macs[j]
            rows.append({"plane": plane, "mode": k + 1, "m0": mode.frequency, "m1": f1, "ratio": mode.frequency / f1,
                         "mac": mac, "max_at": float(z[np.argmax(abs(s1))])})
            print(f"{plane} {k + 1}: M0 {mode.frequency:8.3f} Hz  M1 {f1:8.3f} Hz  M0/M1 {mode.frequency / f1:.4f}  "
                  f"MAC {mac:.4f}  max at z = {z[np.argmax(abs(s1))] / 1000:.2f} m")
    others = [(f, p) for i, f in enumerate(r.results["freq"]) for p, _ in [classify(r.results, i, z)] if p not in "xy"]
    for f, p in others:
        print(f"M1 only: {f:8.3f} Hz ({p})")
    if out:
        json.dump({"rows": rows, "m1_other": others}, open(out, "w"), indent=1)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != '--no-elbow']
    main(*args, no_elbow='--no-elbow' in sys.argv)
