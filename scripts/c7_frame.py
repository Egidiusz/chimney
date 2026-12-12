"""C7-R4a: local lateral stiffness of a guide level of tower 37466-032-002, as a plane frame in the horizontal plane.

python scripts/c7_frame.py [runs/C7-R4a.json]

Layout of sections B-B and C-C (TOP taken the same): legs at the corners of a 2500 x 2500 square (centre lines),
perimeter UPN 140 (pos 12, 14, 15, 16), an inner member along x at y = 1400 (pos 18 / 20) and one along y at
x = 1300 from y = 1400 to 2500 (pos 19 / 21). Pipe axis at (1900, 1900). Guide 37466-032-160 west on the member at
x = 1300, east on the perimeter member at x = 2500, each bolted with three M16 per row at y = 1740, 1900, 2060.
The UPN lie flat (two bolt rows 60 apart fit on the 140 web, not on a 60 flange): in-plane bending about the strong
axis (I 605e4 mm4), A 2040 mm2; the weak axis (62.7e4) is reported as a variant. The legs hold the corners in the
plane (the tower beam carries the global sway). Joints: member ends pinned (bolted end plates) or rigid, as bounds.
Loads: +x on the east guide alone, -x on the west guide alone (the pipe pushes one saddle); y on both saddles with
the wedge component of a 130 degree saddle (contact normal 25 degrees off y: x = tan 25 = 0.47 of y, outward).
The load of a guide is shared equally by its three bolt nodes; stiffness = load / mean displacement of those nodes.
Not calibrated. Bolt hole slip is play, not stiffness (R4b).
"""
import json
import math
import sys

import numpy as np

E = 210000.0
UPN140 = {"A": 2040.0, "I_strong": 605e4, "I_weak": 62.7e4}
BOLT_Y = (1740.0, 1900.0, 2060.0)


def frame_stiffness(inertia, area=UPN140["A"], pinned=True):
    """Return kx+ (east guide), kx- (west guide), ky (both guides) in N/mm for one guide level."""
    pts = {}

    def node(x, y):
        key = (round(x, 3), round(y, 3))
        if key not in pts:
            pts[key] = len(pts)
        return pts[key]

    # members as polylines of nodes; each member is continuous along its length, its ends pinned or rigid
    members = [
        [(0, 0), (2500, 0)],  # 14
        [(0, 2500), (1300, 2500), (2500, 2500)],  # 12
        [(0, 0), (0, 1400), (0, 2500)],  # 15
        [(2500, 0), (2500, 1400)] + [(2500, y) for y in BOLT_Y] + [(2500, 2500)],  # 16, east guide
        [(0, 1400), (1300, 1400), (2500, 1400)],  # 18
        [(1300, 1400)] + [(1300, y) for y in BOLT_Y] + [(1300, 2500)],  # 19, west guide
    ]
    corners = [(0, 0), (2500, 0), (0, 2500), (2500, 2500)]
    for m in members:
        for p in m:
            node(*p)
    # each member gets its own rotation dof at its ends when pinned: give every member-end a private rotation
    elems = []
    ndof_t = 2 * len(pts)
    rot_index = {}
    extra = 0

    def rot(member_id, p, is_end):
        nonlocal extra
        key = (member_id if (pinned and is_end) else None, round(p[0], 3), round(p[1], 3))
        if key not in rot_index:
            rot_index[key] = ndof_t + extra
            extra += 1
        return rot_index[key]

    for mid, m in enumerate(members):
        for i in range(len(m) - 1):
            a, b = m[i], m[i + 1]
            elems.append((a, b, rot(mid, a, i == 0), rot(mid, b, i + 1 == len(m) - 1)))
    n = ndof_t + extra
    K = np.zeros((n, n))
    for a, b, ra, rb in elems:
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        c, s = dx / L, dy / L
        ea, ei = E * area / L, E * inertia
        kl = np.array([
            [ea, 0, 0, -ea, 0, 0],
            [0, 12 * ei / L**3, 6 * ei / L**2, 0, -12 * ei / L**3, 6 * ei / L**2],
            [0, 6 * ei / L**2, 4 * ei / L, 0, -6 * ei / L**2, 2 * ei / L],
            [-ea, 0, 0, ea, 0, 0],
            [0, -12 * ei / L**3, -6 * ei / L**2, 0, 12 * ei / L**3, -6 * ei / L**2],
            [0, 6 * ei / L**2, 2 * ei / L, 0, -6 * ei / L**2, 4 * ei / L],
        ])
        T = np.zeros((6, 6))
        T[0, 0] = T[1, 1] = T[3, 3] = T[4, 4] = c
        T[0, 1] = T[3, 4] = s
        T[1, 0] = T[4, 3] = -s
        T[2, 2] = T[5, 5] = 1.0
        ia, ib = pts[(round(a[0], 3), round(a[1], 3))], pts[(round(b[0], 3), round(b[1], 3))]
        dofs = [2 * ia, 2 * ia + 1, ra, 2 * ib, 2 * ib + 1, rb]
        K[np.ix_(dofs, dofs)] += T.T @ kl @ T
    fixed = [d for p in corners for d in (2 * pts[p], 2 * pts[p] + 1)]
    free = np.setdiff1d(np.arange(n), fixed)
    # guard against mechanisms of free rotations: tiny rotational spring
    K[np.arange(ndof_t, n), np.arange(ndof_t, n)] += 1e-3

    def solve(F):
        u = np.zeros(n)
        u[free] = np.linalg.solve(K[np.ix_(free, free)], F[free])
        return u

    east = [pts[(2500, y)] for y in BOLT_Y]
    west = [pts[(1300, y)] for y in BOLT_Y]
    out = {}
    F = np.zeros(n)
    for i in east:
        F[2 * i] = 1000.0 / 3
    u = solve(F)
    out["kx_east"] = 1000.0 / np.mean([u[2 * i] for i in east])
    F = np.zeros(n)
    for i in west:
        F[2 * i] = -1000.0 / 3
    u = solve(F)
    out["kx_west"] = 1000.0 / np.mean([-u[2 * i] for i in west])
    F = np.zeros(n)
    w = math.tan(math.radians(25.0))
    for i in east:
        F[2 * i + 1] = 500.0 / 3
        F[2 * i] = w * 500.0 / 3
    for i in west:
        F[2 * i + 1] = 500.0 / 3
        F[2 * i] = -w * 500.0 / 3
    u = solve(F)
    out["ky"] = 1000.0 / np.mean([u[2 * i + 1] for i in east + west])
    return out


def main(out=None):
    rows = {}
    for axis in ("I_strong", "I_weak"):
        for pinned in (True, False):
            key = f"{axis} {'pinned' if pinned else 'rigid'}"
            rows[key] = frame_stiffness(UPN140[axis], pinned=pinned)
            r = rows[key]
            print(f"{key:16s} kx east {r['kx_east']:8.0f}  kx west {r['kx_west']:8.0f}  ky {r['ky']:8.0f} N/mm")
    if out:
        json.dump(rows, open(out, "w"), indent=1)
    return rows


if __name__ == "__main__":
    main(*sys.argv[1:])
