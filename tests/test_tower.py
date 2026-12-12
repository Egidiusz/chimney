"""Tower coupling of M0 (case [tower], C7): rigid-tower limit and a closed-form Timoshenko cantilever."""
import dataclasses
from pathlib import Path

import numpy as np

from chimney import beam
from chimney.case import load

CASE = Path(__file__).parent.parent / "cases" / "C7.toml"


def _with_tower(case, **kw):
    raw = dict(case.raw)
    raw["tower"] = {"z_top": 23670.0, "ei": 4.7e15, "gas": 1.7e8, "mass_per_mm": 0.21,
                    "links": ["GUIDE_1", "GUIDE_2", "GUIDE_3"], **kw}
    return dataclasses.replace(case, raw=raw)


def test_rigid_tower_gives_rigid_guides():
    case = load(CASE)
    raw = dict(case.raw)
    raw.pop("tower", None)
    f_rigid = beam.modes(beam.build(dataclasses.replace(case, raw=raw)), 4)[0].frequency
    stiff = _with_tower(case, ei=1e20, gas=1e15, k_link=1e9)
    f = beam.modes(beam.build(stiff), 4)[0].frequency
    assert abs(f / f_rigid - 1) < 2e-3


def test_tower_top_deflection_closed_form():
    """Unit lateral load on the pipe at the top guide; pipe very soft, so the tower carries it:
    delta = P L^3 / (3 EI) + P L / GAs at the tower top."""
    case = load(CASE)
    seg = dataclasses.replace(case.segments[0], t=0.01)
    c = _with_tower(dataclasses.replace(case, segments=(seg,)), links=["GUIDE_3"], k_link=1e12)
    m = beam.build(c)
    k3 = int(np.argmin(abs(m.z - 23670.0)))
    F = np.zeros((len(m.z), beam.NDOF))
    F[k3, 0] = 1000.0
    st = beam.solve(m, F)
    L, ei, gas = 23670.0, 4.7e15, 1.7e8
    expect = 1000.0 * L**3 / (3 * ei) + 1000.0 * L / gas
    assert abs(st.u[k3, 0] / expect - 1) < 2e-2
    assert abs(abs(st.reactions[k3, 0]) - 1000.0) < 20.0


def test_tower_base_below_pipe_base():
    """Tower base 310 mm below the pipe base: the cantilever length is z_top - z_base."""
    case = load(CASE)
    seg = dataclasses.replace(case.segments[0], t=0.01)
    c = _with_tower(dataclasses.replace(case, segments=(seg,)), links=["GUIDE_3"], k_link=1e12, z_base=-310.0)
    m = beam.build(c)
    k3 = int(np.argmin(abs(m.z - 23670.0)))
    F = np.zeros((len(m.z), beam.NDOF))
    F[k3, 0] = 1000.0
    st = beam.solve(m, F)
    L, ei, gas = 23980.0, 4.7e15, 1.7e8
    expect = 1000.0 * L**3 / (3 * ei) + 1000.0 * L / gas
    assert abs(st.u[k3, 0] / expect - 1) < 2e-2
