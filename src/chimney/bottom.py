"""M2: shell model of the bottom part of the pipe (C1-R5 linear static, C1-R6 LBA), written from the [bottom] table
of the case file.

The pipe from its bottom (z = 0) to z_top, mid-surface radius, DKT shells; door and inlet as openings (frame and
duct not modelled: conservative for the shell); the two brackets of the fixed support B-B (base plate pos 18 and
two gussets pos 19 each, pad pos 20 under them as a thicker shell sqrt(t_pipe^2 + t_pad^2) over its envelope:
pipe and pad bend separately, the lower bound of their bending resistance, as in M3) with the bolt nodes of the base plates held. The top
ring is tied rigidly (LIAISON_SOLIDE) to a master node on the axis that carries the section forces of M0 at z_top;
self-weight (pipe with insulation and cladding as an equivalent density, bottom plate and door as nodal loads) is
applied in the model; the wind on the modelled length (about 1.5 kN) is left out. theta in degrees from the inlet side (global x, the X1
plane of drawing 700-001). Units N, mm, t, MPa.

Named groups, shared with Ansys: PIPE (shell elsewhere), SUPB_W1 and SUPB_W2 (shell elements along the gusset roots
of the brackets at theta 0 and 180, inside the pad), PAD (rest of the pad), PAD_EDGE (pipe elements along the pad
edge, within 20 mm of it), GUSSET, PLATE, DOOR and INLET (shell elements along the opening edges),
TOP_RING, MASTER, BOLTS, BOTTOM_RING.

Not calibrated: no reference result; geometry of the openings measured from the drawing (CASES.md).
"""
from __future__ import annotations

import json
import math
import shutil
from pathlib import Path

import numpy as np
from aster_run import Mesh, run, write_mail

from chimney import beam, loads, wind
from chimney.case import Case

COMMAND = Path(__file__).with_name("aster_bottom.py")


def _lines(a, b, h, special, zones=(), hf=None):
    """Grid lines from a to b at spacing h, at spacing hf inside the zones [(lo, hi), ...], through the special
    points (a line closer than 0.35 x the local spacing to a special point is moved onto it)."""
    cuts = sorted({a, b, *[min(max(c, a), b) for z in zones for c in z]})
    pts = []
    for lo, hi in zip(cuts[:-1], cuts[1:]):
        if hi - lo < 1e-9:
            continue
        mid = (lo + hi) / 2
        sp = hf if hf and any(z0 <= mid <= z1 for z0, z1 in zones) else h
        pts += list(np.linspace(lo, hi, max(1, round((hi - lo) / sp)) + 1))

    def local(p):
        return hf if hf and any(z0 <= p <= z1 for z0, z1 in zones) else h

    pts += [s for s in special if a <= s <= b]
    pts = np.unique(np.round(pts, 6))
    out = [pts[0]]
    for p in pts[1:]:
        if p - out[-1] < 0.35 * min(local(p), local(out[-1])):
            if any(abs(p - s) < 1e-6 for s in special):
                out[-1] = p
            continue
        out.append(p)
    return np.array(out)


def ang0(a):
    return ((a + 180) % 360) - 180


def mesh(case: Case) -> tuple[Mesh, dict]:
    B = case.raw["bottom"]
    seg = case.segments[0]
    R = (seg.d_outer - seg.t) / 2.0
    h = B["mesh"]
    br = B["bracket"]
    door, inlet = B["door"], B["inlet"]
    zp, hg = br["z_plate"], br["h_gusset"]
    dth = math.degrees(math.asin(br["y_gusset"] / R))
    # circumferential lines as arc length s = R theta, theta in (-180, 180]
    spec_t = []
    for tb in br["thetas"]:
        for d in (-dth, dth):
            spec_t.append(((tb + d + 180) % 360) - 180)
    dw = math.degrees(door["width"] / 2 / R)
    spec_t += [((door["theta"] + d + 180) % 360) - 180 for d in (-dw, dw)]
    spec_t += [-90.0, 90.0]
    closed = br.get("closed", False)
    hf0 = B.get("mesh_fine") or h
    tt0 = _lines(-br["w_plate"] / 2, br["w_plate"] / 2, hf0, [-br["y_gusset"], br["y_gusset"], *[b[1] for b in br["bolts"]]])
    if closed:  # shell lines where the inner edge of the extended plate meets the shell
        for tb in br["thetas"]:
            spec_t += [ang0(tb + math.degrees(math.asin(t / R))) for t in tt0]
    pad = br.get("pad")
    if pad:
        dpt = math.degrees(math.asin(pad["chord"] / 2 / R))
        for tb in br["thetas"]:
            spec_t += [ang0(tb + d) for d in (-dpt, dpt)]
    hf = B.get("mesh_fine")
    zone = B.get("fine_zone", {"dtheta": 30.0, "z": [2400.0, 2850.0]})
    sz = []
    for tb in br["thetas"]:
        c, d = math.radians(ang0(tb)) * R, math.radians(zone["dtheta"]) * R
        for lo, hi in ((c - d, c + d), (c - d - 2 * math.pi * R, c + d - 2 * math.pi * R),
                       (c - d + 2 * math.pi * R, c + d + 2 * math.pi * R)):
            if hi > -math.pi * R and lo < math.pi * R:
                sz.append((lo, hi))
    s = _lines(-math.pi * R, math.pi * R, h, [math.radians(t) * R for t in spec_t], sz if hf else (), hf)
    th = s[:-1] / R if abs(s[-1] - math.pi * R) < 1e-6 and abs(s[0] + math.pi * R) < 1e-6 else s / R
    zsp = [zp, zp + hg, door["z0"], door["z1"], inlet["z0"]]
    if pad:
        zsp += [pad["z0"], pad["z0"] + pad["length"]]
    zs = _lines(0.0, B["z_top"], h, zsp, [tuple(zone["z"])] if hf else (), hf)
    nt, nz = len(th), len(zs)
    m = Mesh()
    node = np.empty((nt, nz), dtype=int)
    for i, t in enumerate(th):
        for j, z in enumerate(zs):
            node[i, j] = m.add_node(R * math.cos(t), R * math.sin(t), z)

    def ang(a):
        return ((a + 180) % 360) - 180

    def in_door(t, z):
        return abs(ang(math.degrees(t) - door["theta"])) * math.pi / 180 * R < door["width"] / 2 and door["z0"] < z < door["z1"]

    def in_inlet(t, z):
        d = abs(ang(math.degrees(t) - inlet["theta"]))
        if d >= 90:
            return False
        z1 = inlet["z1_side"] + (inlet["z1_axis"] - inlet["z1_side"]) * math.cos(math.radians(d))
        return inlet["z0"] < z < z1

    root = {}  # (bracket index, side) -> shell column index
    for k, tb in enumerate(br["thetas"]):
        for sgn in (-1, 1):
            root[(k, sgn)] = int(np.argmin([abs(ang(math.degrees(t) - (tb + sgn * dth))) for t in th]))
    jz0 = int(np.argmin(abs(zs - zp)))
    jz1 = int(np.argmin(abs(zs - (zp + hg))))
    cells = {}
    for i in range(nt):
        ii = (i + 1) % nt
        tc = th[i] + (((th[ii] - th[i]) % (2 * math.pi)) / 2)
        for j in range(nz - 1):
            zc = (zs[j] + zs[j + 1]) / 2
            if in_door(tc, zc) or in_inlet(tc, zc):
                continue
            cells[(i, j)] = m.add_cell("QUAD4", (node[i, j], node[ii, j], node[ii, j + 1], node[i, j + 1]))
    def in_pad(t, z, margin=0.0):
        dm = math.degrees(margin / R)
        return bool(pad) and pad["z0"] - margin < z < pad["z0"] + pad["length"] + margin and any(
            abs(ang(math.degrees(t) - tb)) < dpt + dm for tb in br["thetas"])

    def centre(i, j):
        ii = (i + 1) % nt
        return th[i] + (((th[ii] - th[i]) % (2 * math.pi)) / 2), (zs[j] + zs[j + 1]) / 2

    names = ("PIPE", "SUPB_W1", "SUPB_W2", "DOOR", "INLET") + (("PAD", "PAD_EDGE") if pad else ())
    groups = {g: [] for g in names}
    for (i, j), c in cells.items():
        g = "PIPE"
        for k in range(len(br["thetas"])):
            cols = {root[(k, -1)], root[(k, 1)]}
            if (i in cols or (i + 1) % nt in cols) and jz0 <= j < jz1:
                g = f"SUPB_W{k + 1}"
        if g == "PIPE":
            near = [(i + di) % nt for di in (-1, 0, 1)]
            nb = [(a, j + dj) for a in near for dj in (-1, 0, 1) if 0 <= j + dj < nz - 1]
            missing = [x for x in nb if x not in cells]
            if missing:
                tm = th[missing[0][0]]
                zm = zs[missing[0][1]]
                g = "DOOR" if abs(ang(math.degrees(tm) - door["theta"])) < 90 and zm < door["z1"] + h else "INLET"
        if pad and g == "PIPE":
            if in_pad(*centre(i, j)):
                g = "PAD"
            elif in_pad(*centre(i, j), margin=20.0):
                g = "PAD_EDGE"
        groups[g].append(("QUAD4", c))
    # brackets
    groups["GUSSET"], groups["PLATE"] = [], []
    bolts = []
    for k, tb in enumerate(br["thetas"]):
        er = np.array([math.cos(math.radians(tb)), math.sin(math.radians(tb)), 0.0])
        et = np.array([-er[1], er[0], 0.0])
        rs = math.sqrt(R ** 2 - br["y_gusset"] ** 2)
        r0, r1 = br["r_plate"]
        hb = hf or h
        rr = _lines(rs, r1, hb, [r0, *[b[0] for b in br["bolts"]]])
        tt = tt0
        pnode = {}
        if closed:
            # proposal A: the plate runs from the shell (mid-surface) to r1 and is welded to the pad; in each
            # column t the part r < r0 is stretched from rs to the shell radius sqrt(R^2 - t^2)
            rp = rr
            for b_, t in enumerate(tt):
                rin = math.sqrt(R ** 2 - t ** 2)
                col = int(np.argmin([abs(ang(math.degrees(x) - (tb + math.degrees(math.asin(t / R))))) for x in th]))
                for a, r in enumerate(rp):
                    if a == 0:
                        pnode[(a, b_)] = node[col, jz0]
                        continue
                    rm = r if r >= r0 - 1e-6 else rin + (r - rs) * (r0 - rin) / (r0 - rs)
                    pnode[(a, b_)] = m.add_node(*(rm * er + t * et + np.array([0, 0, zp])))
        else:
            rp = rr[rr >= r0 - 1e-6]
            for a, r in enumerate(rp):
                for b_, t in enumerate(tt):
                    pnode[(a, b_)] = m.add_node(*(r * er + t * et + np.array([0, 0, zp])))
        for a in range(len(rp) - 1):
            for b_ in range(len(tt) - 1):
                c = m.add_cell("QUAD4", (pnode[(a, b_)], pnode[(a + 1, b_)], pnode[(a + 1, b_ + 1)], pnode[(a, b_ + 1)]))
                groups["PLATE"].append(("QUAD4", c))
        for bx, by in br["bolts"]:
            a = int(np.argmin(abs(rp - bx)))
            b_ = int(np.argmin(abs(tt - by)))
            bolts.append(int(pnode[(a, b_)]))
        for sgn in (-1, 1):
            col = root[(k, sgn)]
            ty = sgn * br["y_gusset"]
            bt = int(np.argmin(abs(tt - ty)))
            rows = list(range(jz0, jz1 + 1))
            gnode = {}
            for a, r in enumerate(rr):
                frac = (r1 - r) / (r1 - rs)
                for b_, j in enumerate(rows):
                    if a == 0:
                        gnode[(a, b_)] = node[col, j]
                    elif b_ == 0 and (closed or r >= r0 - 1e-6):
                        gnode[(a, b_)] = pnode[(int(np.argmin(abs(rp - r))), bt)]
                    elif a == len(rr) - 1:
                        gnode[(a, b_)] = gnode[(a, 0)] if b_ > 0 else m.add_node(*(r * er + ty * et + np.array([0, 0, zp])))
                    else:
                        z = zp + (zs[j] - zp) * frac
                        gnode[(a, b_)] = m.add_node(*(r * er + ty * et + np.array([0, 0, z])))
            for a in range(len(rr) - 1):
                for b_ in range(len(rows) - 1):
                    n1, n2, n3, n4 = gnode[(a, b_)], gnode[(a + 1, b_)], gnode[(a + 1, b_ + 1)], gnode[(a, b_ + 1)]
                    if n2 == n3:
                        if b_ == 0:
                            c = m.add_cell("TRIA3", (n1, n2, n4))
                            groups["GUSSET"].append(("TRIA3", c))
                        else:
                            c = m.add_cell("TRIA3", (n1, n2, n4))
                            groups["GUSSET"].append(("TRIA3", c))
                    else:
                        c = m.add_cell("QUAD4", (n1, n2, n3, n4))
                        groups["GUSSET"].append(("QUAD4", c))
    # fix fan triangles at the tip: cells whose nodes repeat are dropped by Code_Aster checks, so collapse here
    for g, items in groups.items():
        m.cell_groups[g] = items
    top = int(np.argmin(abs(zs - B["z_top"])))
    m.node_groups["TOP_RING"] = [int(n) for n in node[:, top]]
    m.node_groups["BOTTOM_RING"] = [int(n) for n in node[:, 0]]
    m.node_groups["BOLTS"] = bolts
    mid = m.add_node(0.0, 0.0, float(zs[top]))
    m.node_groups["MASTER"] = [mid]
    m.add_cell("POI1", (mid,), group="MASTER")
    door_nodes = sorted({int(n) for (kind, c) in groups["DOOR"] for n in m.cells[kind][c]})
    m.node_groups["DOOR_N"] = door_nodes
    info = {"R": R, "zs": zs.tolist(), "theta": th.tolist(), "z_top": float(zs[top])}
    return m, info


def top_forces(case: Case, z_cut: float) -> dict:
    """Design forces of the upper part on the lower part at z_cut, per R4 combination (1.1 G + 1.4 (W + friction)),
    from M0: the sum of loads and support reactions on the nodes above the cut, moments about the axis point."""
    raw = case.raw
    site = wind.Site(raw["site"]["vb0"], raw["site"]["terrain"])
    r4 = json.load(open("runs/C1-R4.json"))
    model = beam.build(case)
    z = model.z
    above = z > z_cut + 1e-6
    r = np.zeros((len(z), 3))
    r[:, 2] = z - z_cut
    Fg = loads.self_weight(case, model)
    G = beam.solve(model, Fg)
    out = {}
    for d in (0.0, 90.0, 180.0, 270.0):
        Fw = loads.wind_along(case, model, site, d, r4["cscd"], r4["cf"])
        W = beam.solve(model, Fw)
        Ff = loads.guide_friction(case, model, W.reactions)
        Tf = beam.solve(model, Ff)
        tot = np.zeros(6)
        for F, S, gam in ((Fg, G, 1.1), (Fw, W, 1.4), (Ff, Tf, 1.4)):
            P = (F + S.reactions)[above]
            f = P[:, :3].sum(axis=0)
            mo = (np.cross(r[above], P[:, :3]) + P[:, 3:]).sum(axis=0)
            tot += gam * np.concatenate([f, mo])
        out[f"W{int(d):03d}"] = tot.tolist()
    P = (Fg + G.reactions)[above]
    out["G"] = (1.1 * np.concatenate([P[:, :3].sum(axis=0), (np.cross(r[above], P[:, :3]) + P[:, 3:]).sum(axis=0)])).tolist()
    return out


def settings(case: Case, info: dict) -> dict:
    B = case.raw["bottom"]
    seg = case.segments[0]
    raw = case.raw
    site = wind.Site(raw["site"]["vb0"], raw["site"]["terrain"])
    r4 = json.load(open("runs/C1-R4.json"))
    per_mm = case.pipe_mass(1000.0) + case.nonstructural_mass(1000.0)  # kg/mm
    rho = per_mm / (math.pi * (seg.d_outer - seg.t) * seg.t) * 1e-3     # t/mm3
    # wind on the modelled length, per z line, design (1.4), force per ring (N)
    zs = np.array(info["zs"])
    trib = np.zeros(len(zs))
    trib[:-1] += np.diff(zs) / 2
    trib[1:] += np.diff(zs) / 2
    b = case.cladding_diameter(1000.0)
    w = [1.4 * r4["cscd"] * r4["cf"] * site.qp(max(z / 1000, 1.0)) * 1e-6 * b * t for z, t in zip(zs, trib)]
    return {"mail": "bottom.mail", "e": case.material.e, "nu": case.material.nu, "t_pipe": seg.t,
            "t_plate": B["bracket"]["t_plate"], "t_gusset": B["bracket"]["t_gusset"], "rho": rho,
            "rho_steel": case.material.density * 1e-12, "plate_mass": B["plate_mass"], "door_mass": B["door"]["mass"],
            "fy": case.material.fy, "top": top_forces(case, info["z_top"]), "wind_rings": w, "zs": info["zs"],
            "groups": B["result_groups"],
            "t_pad": math.hypot(seg.t, B["bracket"]["pad"]["t"]) if B["bracket"].get("pad") else None}


def solve(case: Case, folder: str | Path) -> dict:
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    m, info = mesh(case)
    write_mail(m, folder / "bottom.mail")
    st = settings(case, info)
    (folder / "settings.json").write_text(json.dumps(st))
    shutil.copy(COMMAND, folder / "bottom.py")
    return run(folder / "bottom.py", timeout=3000)


def ranges(case: Case, folder: str | Path, fine: float | None = None, dump: tuple = ()):
    """Linear runs without gravity for fatigue (C1 K10 at B-B): characteristic wind on the upper part at the
    four directions, (design W - design G) / 1.4, and a unit horizontal force of 1 kN at the B-B level in x and in y
    (applied at the top with the moment that cancels it at B-B, as the pinned B-B of M0 gives for the vortex
    response: shear at B-B, no moment), and a unit moment of 1 kNm about x and y at the top (MX1, MY1), whose
    master rotation gives the rotational stiffness of the support. fine: element size in the zone around the
    brackets (mesh_fine); dump: cases whose surface stresses (local axes SIXX, SIYY, SIXY) in the bracket groups
    are written to sig_<case>.npz for the hot-spot read-out (scripts/bb_hotspot.py)."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    if fine:
        case.raw["bottom"]["mesh_fine"] = fine
    m, info = mesh(case)
    write_mail(m, folder / "bottom.mail")
    st = settings(case, info)
    g = np.array(st["top"]["G"])
    top = {f"K{k[1:]}": ((np.array(v) - g) / 1.4).tolist() for k, v in st["top"].items() if k.startswith("W")}
    dz = info["z_top"] - case.raw["bottom"]["bracket"]["z_plate"]
    top["HX1"] = [1e3, 0, 0, 0, -1e3 * dz, 0]
    top["HY1"] = [0, 1e3, 0, 1e3 * dz, 0, 0]
    top["MX1"] = [0, 0, 0, 1e6, 0, 0]
    top["MY1"] = [0, 0, 0, 0, 1e6, 0]
    st.update(top=top, cases=list(top), gravity=False, lba=False, dump_cases=list(dump), no_singular_check=bool(fine),
              dump_groups=["PAD", "SUPB_W1", "SUPB_W2", "PAD_EDGE", "GUSSET", "PLATE"])
    (folder / "settings.json").write_text(json.dumps(st))
    shutil.copy(COMMAND, folder / "bottom.py")
    return run(folder / "bottom.py", timeout=6000)


COMMAND_MNA = Path(__file__).with_name("aster_bottom_mna.py")


def mna(case: Case, folder: str | Path, name: str = "W090") -> dict:
    """MNA of M2 for one design combination; returns the load factor and master displacement per step."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    m, info = mesh(case)
    write_mail(m, folder / "bottom.mail")
    st = settings(case, info)
    st["mna_case"] = name
    (folder / "settings.json").write_text(json.dumps(st))
    shutil.copy(COMMAND_MNA, folder / "mna.py")
    return run(folder / "mna.py", timeout=7000)
