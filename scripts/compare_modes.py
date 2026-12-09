"""Compare M0 (3D Python beam) with M1 (Code_Aster beam) modes for a case: R2 of the run list.

python scripts/compare_modes.py cases/C1.toml runs/C1-R2 [runs/C1-R2-compare.json] [--no-elbow]
Each M0 mode is paired with the M1 mode whose lateral shape (DX and DY at all nodes) is most alike (MAC).
"""
import dataclasses
import json
import sys

import numpy as np

from chimney import aster, beam
from chimney.case import load


def mac(a, b):
    return float((a @ b) ** 2 / ((a @ a) * (b @ b))) if a @ a > 0 and b @ b > 0 else 0.0


def compare(case, folder, fmax=100.0):
    r = aster.modes(case, folder, fmax=fmax)
    assert r.ok, r.log.read_text()[-3000:]
    m1 = [(f, np.concatenate([r.results["dx"][i], r.results["dy"][i]])) for i, f in enumerate(r.results["freq"])]
    rows = []
    for k, mode in enumerate(m for m in beam.modes(beam.build(case), 40) if m.frequency < fmax):
        s0 = np.concatenate([mode.ux, mode.uy])
        macs = [mac(s0, s1) for _, s1 in m1]
        # among shapes that are alike, take the nearest frequency (bending pairs have the same shape)
        cands = [j for j, v in enumerate(macs) if v > 0.9 * max(macs)]
        j = min(cands, key=lambda j: abs(m1[j][0] - mode.frequency))
        rows.append({"mode": k + 1, "kind": mode.kind, "m0": mode.frequency, "m1": m1[j][0],
                     "ratio": mode.frequency / m1[j][0], "mac": macs[j]})
    return rows, r.results["freq"]


def main(path, folder, out=None, no_elbow=False):
    case = load(path)
    if no_elbow:
        case = dataclasses.replace(case, elbow=None)
    rows, f1 = compare(case, folder)
    for row in rows:
        print(f"{row['mode']:2d} {row['kind']:14s} M0 {row['m0']:8.3f} Hz  M1 {row['m1']:8.3f} Hz  "
              f"M0/M1 {row['ratio']:.4f}  MAC {row['mac']:.4f}")
    print("M1 frequencies:", ", ".join(f"{f:.3f}" for f in f1))
    if out:
        json.dump({"rows": rows, "m1": f1}, open(out, "w"), indent=1)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--no-elbow"]
    main(*args, no_elbow="--no-elbow" in sys.argv)
