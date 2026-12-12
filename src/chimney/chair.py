"""M3: shell-and-plate model of the base chair of a self-supporting stack (C2-R4), written from the [chair] and
[base] tables of the case file.

DKT shells on mid-surfaces: the bottom shell course from the base plate mid-plane (z = -t_plate / 2) to z_top; the
base plate and the top ring as annular plates from the shell to r_out (the base plate also inside the shell, to
r_plate_in); the gussets as radial plates between plate and ring, equally spaced (count from [base], assumed, D26).
z = 0 is the top face of the base plate, so the shell-to-plate weld toe is taken at z = 0 and the hot-spot read
points at 0.4 t and 1.0 t above it (IIW, type a, toe position without the weld leg: conservative). The top ring toes
likewise at the ring faces. The top edge of the shell is tied rigidly (LIAISON_SOLIDE) to MASTER on the axis.

Two support bounds for the base plate on its concrete ring: ANCHORS (the plate held vertically only at the anchor
patches: r_bc - 45, r_bc, r_bc + 45 at each anchor) and BEDDED (every plate node held vertically: a fully bedded
plate, as with preloaded anchors that do not decompress). The real plate lies between them.

Named groups shared with Ansys: SHELL, PLATE, RING, GUSSET, MASTER, TOP_EDGE, ANCHORS, PLATE_N, HS_BASE_04,
HS_BASE_10 (shell nodes at 0.4 t and 1.0 t above the plate), HS_RINGB_04/10 (below the ring), HS_RINGT_04/10 (above).

Not calibrated: no reference result yet; gusset count and arrangement assumed.
"""
from __future__ import annotations

import json
import math
import shutil
from pathlib import Path

import numpy as np
from aster_run import Mesh, run, write_mail

from chimney.case import Case

COMMAND = Path(__file__).with_name("aster_chair.py")


def mesh(case: Case) -> tuple[Mesh, dict]:
    C, B = case.raw["chair"], case.raw["base"]
    seg = case.segments[0]
    t = seg.t
    R = (seg.d_outer - t) / 2.0
    tp, tr = B["base_plate"], B["top_ring"]
    zr = C["z_ring"]
    rbc = B["bolt_circle"] / 2.0
    ncol = C["columns"]
    per_g = ncol // B["gussets"]
    th = np.arange(ncol) * 2 * math.pi / ncol
    # radii: inside part of the plate, shell, then out to r_out with the anchor patch
    r_in = [C["r_plate_in"]]
    r_out = sorted({R, R + 20, R + 45, R + 75, rbc - 45, rbc, rbc + 45, C["r_out"]})
    rr = r_in + r_out
    z_ring_lo, z_ring_hi = zr - tr / 2, zr + tr / 2
    zs = sorted({-tp / 2, 0.4 * t, 1.0 * t, 25, 40, 60, 85, 110, 140, z_ring_lo - 1.0 * t, z_ring_lo - 0.4 * t, zr,
                 z_ring_hi + 0.4 * t, z_ring_hi + 1.0 * t, 245, 270, 300, 350, 420, 500, 600, 750, 950, 1200, 1500,
                 C["z_top"]})
    m = Mesh()
    shell_n = {}  # (i, z) -> node on the shell
    for i, a in enumerate(th):
        for z in zs:
            shell_n[(i, z)] = m.add_node(R * math.cos(a), R * math.sin(a), z)
    plate_n, ring_n = {}, {}
    for i, a in enumerate(th):
        for r in rr:
            plate_n[(i, r)] = shell_n[(i, -tp / 2)] if r == R else m.add_node(r * math.cos(a), r * math.sin(a), -tp / 2)
        for r in r_out:
            ring_n[(i, r)] = shell_n[(i, zr)] if r == R else m.add_node(r * math.cos(a), r * math.sin(a), zr)
    for i in range(ncol):
        ii = (i + 1) % ncol
        for z0, z1 in zip(zs[:-1], zs[1:]):
            m.add_cell("QUAD4", (shell_n[(i, z0)], shell_n[(ii, z0)], shell_n[(ii, z1)], shell_n[(i, z1)]), "SHELL")
        for r0, r1 in zip(rr[:-1], rr[1:]):
            m.add_cell("QUAD4", (plate_n[(i, r0)], plate_n[(i, r1)], plate_n[(ii, r1)], plate_n[(ii, r0)]), "PLATE")
        for r0, r1 in zip(r_out[:-1], r_out[1:]):
            m.add_cell("QUAD4", (ring_n[(i, r0)], ring_n[(i, r1)], ring_n[(ii, r1)], ring_n[(ii, r0)]), "RING")
    # gussets: radial plates at every per_g-th column, between plate and ring, nodes shared on the shell line
    zg = [z for z in zs if -tp / 2 <= z <= zr]
    for i in range(0, ncol, per_g):
        a = th[i]
        grid = {}
        for z in zg:
            for r in r_out:
                if r == R:
                    grid[(r, z)] = shell_n[(i, z)]
                elif z == -tp / 2:
                    grid[(r, z)] = plate_n[(i, r)]
                elif z == zr:
                    grid[(r, z)] = ring_n[(i, r)]
                else:
                    grid[(r, z)] = m.add_node(r * math.cos(a), r * math.sin(a), z)
        for z0, z1 in zip(zg[:-1], zg[1:]):
            for r0, r1 in zip(r_out[:-1], r_out[1:]):
                m.add_cell("QUAD4", (grid[(r0, z0)], grid[(r1, z0)], grid[(r1, z1)], grid[(r0, z1)]), "GUSSET")
    # anchors midway in every other gusset bay
    anchors = []
    for i in range(per_g // 2, ncol, 2 * per_g):
        anchors += [plate_n[(i, r)] for r in (rbc - 45, rbc, rbc + 45)]
    assert len(anchors) == 3 * B["anchors"], (len(anchors), B["anchors"])
    master = m.add_node(0.0, 0.0, C["z_top"])
    m.add_cell("POI1", (master,), "MASTER")
    m.node_groups.update({
        "MASTER": [master], "TOP_EDGE": [shell_n[(i, C["z_top"])] for i in range(ncol)], "ANCHORS": anchors,
        "PLATE_N": sorted(set(plate_n.values())),
        "HS_BASE_04": [shell_n[(i, 0.4 * t)] for i in range(ncol)],
        "HS_BASE_10": [shell_n[(i, 1.0 * t)] for i in range(ncol)],
        "HS_RINGB_04": [shell_n[(i, z_ring_lo - 0.4 * t)] for i in range(ncol)],
        "HS_RINGB_10": [shell_n[(i, z_ring_lo - 1.0 * t)] for i in range(ncol)],
        "HS_RINGT_04": [shell_n[(i, z_ring_hi + 0.4 * t)] for i in range(ncol)],
        "HS_RINGT_10": [shell_n[(i, z_ring_hi + 1.0 * t)] for i in range(ncol)],
    })
    levels = {"HS_BASE_04": 0.4 * t, "HS_BASE_10": 1.0 * t, "HS_RINGB_04": z_ring_lo - 0.4 * t,
              "HS_RINGB_10": z_ring_lo - 1.0 * t, "HS_RINGT_04": z_ring_hi + 0.4 * t, "HS_RINGT_10": z_ring_hi + 1.0 * t}
    settings = {"mail": "chair.mail", "levels": levels, "t_shell": t, "t_plate": tp, "t_ring": tr, "t_gusset": B["gusset_t"],
                "e": case.material.e, "nu": case.material.nu}
    return m, settings


def run_unit(case: Case, folder: str | Path, moment: float = 1e9, shear: float = 1e5):
    """Unit cases at MASTER (z_top): moment My and shear Fx, for both support bounds."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    m, settings = mesh(case)
    write_mail(m, folder / "chair.mail")
    settings.update({"moment": moment, "shear": shear})
    (folder / "settings.json").write_text(json.dumps(settings))
    shutil.copy(COMMAND, folder / "chair.py")
    return run(folder / "chair.py", timeout=3600)
