"""M1: the beam model of the pipe in Code_Aster, written from the same case file and node levels as M0.

POU_D_T elements (Timoshenko, CERCLE section) on the same nodes as M0, the insulation and cladding as an equivalent
density, point masses as M_T_D_N discrete elements and the elbow as an M_TR_D_N mass with its eccentricity.
Code_Aster units: N, mm, tonne, s, so frequencies come out in Hz. Node groups carry the names of the case file
(supports, point masses, stations, TOP) so that an Ansys model can use the same names.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from aster_run import Mesh, run, write_mail

from chimney import beam
from chimney.case import Case

COMMAND = Path(__file__).with_name("aster_modes.py")


def mesh(case: Case, max_element: float = beam.MAX_ELEMENT) -> tuple[Mesh, dict]:
    z = beam.node_levels(case, max_element)
    m = Mesh()
    ids = [m.add_node(0.0, 0.0, float(v)) for v in z]
    for k, (a, b) in enumerate(zip(ids[:-1], ids[1:])):
        mid = 0.5 * (z[k] + z[k + 1])
        j = next(i for i, s in enumerate(case.segments) if s.z_bottom <= mid <= s.z_top)
        m.add_cell("SEG2", (a, b), group=f"SEG_{j}")

    def at(level):
        return ids[min(range(len(z)), key=lambda k: abs(z[k] - level))]

    for s in case.supports:
        m.node_groups[s.name] = [at(s.z)]
    for name, level in case.stations.items():
        m.node_groups.setdefault(name, [at(level)])
    m.node_groups["TOP"] = [ids[-1]]
    m.node_groups["ALLN"] = list(ids)
    masses = []
    for p in case.point_masses:
        k = m.add_cell("POI1", (at(p.z),), group=f"PM_{p.name}"[:24])
        m.node_groups.setdefault(p.name[:24], [at(p.z)])
        masses.append({"group": f"PM_{p.name}"[:24], "mass": p.mass * 1e-3})
    settings = {"mail": "beam.mail", "z": [float(v) for v in z], "masses": masses,
                "supports": [{"group": s.name, "restrains": list(s.restrains)} for s in case.supports]}
    if case.elbow is not None:
        mass, h, off = case.elbow_mass()
        m.add_cell("POI1", (ids[-1],), group="ELBOW")
        ex, ey = (off, 0.0) if case.elbow.direction == "x" else (0.0, off)
        settings["elbow"] = {"mass": mass * 1e-3, "ex": ex, "ey": ey, "ez": h}
    # one CERCLE section per segment, insulation and cladding as an equivalent density (groups SEG_0, SEG_1, ...)
    sections = []
    for j, seg in enumerate(case.segments):
        mid = 0.5 * (seg.z_bottom + seg.z_top)
        per_mm = case.pipe_mass(mid) + case.nonstructural_mass(mid)
        sections.append({"group": f"SEG_{j}", "r": seg.d_outer / 2.0, "ep": seg.t, "rho": per_mm / seg.area * 1e-3})
    settings["sections"] = sections
    return m, settings


def modes(case: Case, folder: str | Path, cold: bool = False, fmax: float = 100.0):
    """Write M1 into folder, run the modal analysis and return the run result (frequencies, effective masses and
    DX, DY of every mode at the nodes)."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    m, settings = mesh(case)
    write_mail(m, folder / "beam.mail")
    mat = case.material
    settings.update({"e": mat.e_cold if cold else mat.e, "nu": mat.nu, "fmax": fmax,
                     "veri_mode_seuil": case.raw.get("aster", {}).get("veri_mode_seuil", 1e-6)})
    (folder / "settings.json").write_text(json.dumps(settings))
    shutil.copy(COMMAND, folder / "modes.py")
    return run(folder / "modes.py", timeout=600)
