"""M3: shell model of a guide lug on the pipe (C1-R5b), written from the [guide] table of the case file.

A pipe length of +-L/2 around the lug, clamped at both ends; the radial lug (pos 21) and the T-head (pos 22) as
shell plates on their mid-planes, sharing nodes with the pipe along the root line. DKT shells, units N, mm, MPa.
Load cases: T (tangential guide force on the head edge) and R (radial force on the two head edges), each with the
friction force mu F along the axis. Named groups: SHELL_ROOT (pipe elements touching the root line), LUG_ROOT
(lug elements on the root), HEAD, and the groups PIPE, LUG, HEAD_EDGE_P, HEAD_EDGE_M, ENDS.

A pad plate under the lug ([guide] pad) is taken as a thicker shell over its area, with the unbonded thickness
sqrt(t_pipe^2 + t_pad^2): pipe and pad bend separately (only the perimeter weld joins them), which is the lower
bound of their bending resistance. SHELL_ROOT then lies in the pad.

Not calibrated: no reference result yet; the mid-plane intersection gives no weld geometry, so the root stresses
are mesh-dependent and reported for two mesh sizes.
"""
from __future__ import annotations

import json
import math
import shutil
from pathlib import Path

import numpy as np
from aster_run import Mesh, run, write_mail

from chimney.case import Case

COMMAND = Path(__file__).with_name("aster_lug.py")


def _grid(a, b, fine, coarse, fine_to):
    """Points from a to b (a < 0 < b symmetric use), step `fine` within |x| <= fine_to, then growing to coarse."""
    pts = [0.0]
    x, h = 0.0, fine
    while x < b - 1e-9:
        if x >= fine_to - 1e-9:
            h = min(coarse, h * 1.25)
        x = min(b, x + h)
        pts.append(x)
    pos = np.array(pts)
    return np.concatenate([-pos[::-1][:-1], pos]) if a < 0 else pos


def mesh(case: Case, h: float = 5.0, length: float = 2000.0) -> tuple[Mesh, dict]:
    g = case.raw["guide"]
    seg = case.segments[0]
    R = (seg.d_outer - seg.t) / 2.0
    lug, head = g["lug"], g["head"]
    Rh = seg.d_outer / 2.0 + lug["standoff"] + head["t"] / 2.0
    half = lug["length"] / 2.0
    pad = g.get("pad")
    fine_z = max(half + 100.0, pad["length"] / 2 + 60.0) if pad else half + 100.0
    fine_s = max(120.0, pad["width"] / 2 + 60.0) if pad else 120.0
    zs = _grid(-length / 2, length / 2, h, 40.0, fine_z)
    zs = np.unique(np.round(np.concatenate([zs, [-half, half]]), 6))
    # circumferential: fine near the lug, theta in (-pi, pi]
    s = _grid(-math.pi * R, math.pi * R, h, 40.0, fine_s)
    th = s / R
    th = th[th > -math.pi + 1e-9]
    if abs(th[-1] - math.pi) > 1e-9:
        th = np.append(th, math.pi)
    nt, nz = len(th), len(zs)
    m = Mesh()
    pipe = np.empty((nt, nz), dtype=int)
    for i, t in enumerate(th):
        for j, z in enumerate(zs):
            pipe[i, j] = m.add_node(R * math.cos(t), R * math.sin(t), z)
    i0 = int(np.argmin(abs(th)))
    jl = [j for j, z in enumerate(zs) if -half - 1e-6 <= z <= half + 1e-6]
    for i in range(nt):
        ii = (i + 1) % nt
        for j in range(nz - 1):
            touch = (i == i0 or ii == i0) and jl[0] <= j < jl[-1]
            tc = th[i] + ((th[ii] - th[i]) % (2 * math.pi)) / 2
            tc = (tc + math.pi) % (2 * math.pi) - math.pi
            zc = (zs[j] + zs[j + 1]) / 2
            in_pad = bool(pad) and abs(tc * R) <= pad["width"] / 2 and abs(zc) <= pad["length"] / 2
            grp = "SHELL_ROOT" if touch else ("PAD" if in_pad else "PIPE")
            m.add_cell("QUAD4", (pipe[i, j], pipe[ii, j], pipe[ii, j + 1], pipe[i, j + 1]), group=grp)
    # lug: plane y = 0, x from R to Rh
    nr = max(2, round((Rh - R) / h))
    xs = np.linspace(R, Rh, nr + 1)
    lugn = np.empty((nr + 1, len(jl)), dtype=int)
    for a, x in enumerate(xs):
        for b, j in enumerate(jl):
            lugn[a, b] = pipe[i0, j] if a == 0 else m.add_node(x, 0.0, zs[j])
    for a in range(nr):
        for b in range(len(jl) - 1):
            m.add_cell("QUAD4", (lugn[a, b], lugn[a + 1, b], lugn[a + 1, b + 1], lugn[a, b + 1]),
                       group="LUG_ROOT" if a == 0 else "LUG")
    # head: plane x = Rh, y in [-w/2, w/2]
    w2 = head["width"] / 2.0
    ny = max(2, 2 * round(w2 / h))
    ys = np.linspace(-w2, w2, ny + 1)
    hn = np.empty((ny + 1, len(jl)), dtype=int)
    for a, y in enumerate(ys):
        for b, j in enumerate(jl):
            hn[a, b] = lugn[-1, b] if abs(y) < 1e-9 else m.add_node(Rh, y, zs[j])
    for a in range(ny):
        for b in range(len(jl) - 1):
            m.add_cell("QUAD4", (hn[a, b], hn[a + 1, b], hn[a + 1, b + 1], hn[a, b + 1]), group="HEAD")
    m.node_groups["HEAD_EDGE_P"] = [int(n) for n in hn[-1]]
    m.node_groups["HEAD_EDGE_M"] = [int(n) for n in hn[0]]
    m.node_groups["ENDS"] = [int(n) for n in pipe[:, 0]] + [int(n) for n in pipe[:, -1]]
    F = case.raw["basis"].get("gamma_q", 1.4) * g["f_k"]
    settings = {"mail": "lug.mail", "e": case.material.e, "nu": case.material.nu, "t_pipe": seg.t,
                "t_lug": lug["t"], "t_head": head["t"], "F": F, "mu": g["friction"], "fy": g["fy"],
                "groups": g["result_groups"], "h": h,
                "t_pad": math.hypot(seg.t, pad["t"]) if pad else None}
    return m, settings


def solve(case: Case, folder: str | Path, h: float = 5.0) -> dict:
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    m, settings = mesh(case, h)
    write_mail(m, folder / "lug.mail")
    (folder / "settings.json").write_text(json.dumps(settings))
    shutil.copy(COMMAND, folder / "lug.py")
    res = run(folder / "lug.py", timeout=1200)
    return res


COMMAND_MNA = Path(__file__).with_name("aster_lug_mna.py")


def mna(case: Case, folder: str | Path, load_case: str = "T", h: float = 5.0) -> dict:
    """MNA of M3 for load case T or R; returns the run result (load factor and head displacement per step)."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    m, settings = mesh(case, h)
    settings["mna_case"] = load_case
    write_mail(m, folder / "lug.mail")
    (folder / "settings.json").write_text(json.dumps(settings))
    shutil.copy(COMMAND_MNA, folder / "mna.py")
    return run(folder / "mna.py", timeout=3000)
