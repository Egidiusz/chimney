"""M0 against closed-form beam frequencies, and the C1 case file."""
import math
from pathlib import Path

import numpy as np
import pytest

from chimney import beam
from chimney.case import Case, Material, PointMass, Segment, Support, load

STEEL = Material("S235", 235.0, 210000.0, 210000.0, 0.3, 7850.0, 12e-6)
CASES = Path(__file__).parent.parent / "cases"


def tube(length, supports, masses=(), d=711.2, t=8.0, insulation=(0.0, 0.0)):
    return Case("T", STEEL, (Segment(0.0, length, d, t),), tuple(supports), tuple(masses), insulation, (0.0, 0.0), None)


def bending(case, count):
    """The lowest bending frequencies in the x-z plane."""
    return [m.frequency for m in beam.modes(beam.build(case), 4 * count + 4) if m.kind == "x"][:count]


def euler(beta_l, length, case):
    """Euler-Bernoulli frequency in Hz for a uniform beam: beta_l^2 / (2 pi L^2) sqrt(EI / m), units N, mm, kg."""
    s = case.segments[0]
    m = case.pipe_mass(0.0) + case.nonstructural_mass(0.0)
    return beta_l**2 / (2 * math.pi * length**2) * math.sqrt(1000.0 * STEEL.e * s.inertia / m)


def test_cantilever_matches_euler_bernoulli():
    # 40 m: slender (L/r = 160), so shear and rotary inertia lower f1 by well under 0.5 %
    L = 40000.0
    c = tube(L, [Support("BASE", 0.0, ("lateral", "vertical", "rotation"))])
    f = bending(c, 2)
    assert f[0] == pytest.approx(euler(1.875104, L, c), rel=0.005)
    assert f[1] == pytest.approx(euler(4.694091, L, c), rel=0.01)
    assert f[0] < euler(1.875104, L, c)  # Timoshenko and rotary inertia only lower it


def test_simply_supported_span_matches_euler_bernoulli():
    L = 20000.0
    c = tube(L, [Support("A", 0.0, ("lateral", "vertical")), Support("B", L, ("lateral",))])
    f = bending(c, 1)[0]
    assert f == pytest.approx(euler(math.pi, L, c), rel=0.005)


def test_short_span_shows_shear_deformation():
    # L/d = 5: the Timoshenko frequency sits clearly below Euler-Bernoulli
    L = 3556.0
    c = tube(L, [Support("A", 0.0, ("lateral", "vertical")), Support("B", L, ("lateral",))])
    f = bending(c, 1)[0]
    assert 0.80 < f / euler(math.pi, L, c) < 0.98


def test_tip_mass_cantilever_rayleigh():
    # a heavy tip mass dominates: f ~ sqrt(k / (M + 0.2357 m L)) / 2 pi with k = 3 EI / L^3
    L, M = 10000.0, 5000.0
    c = tube(L, [Support("BASE", 0.0, ("lateral", "vertical", "rotation"))], [PointMass("TIP", L, M)])
    s = c.segments[0]
    k = 3.0 * STEEL.e * s.inertia / L**3
    f_ref = math.sqrt(1000.0 * k / (M + 0.2357 * c.pipe_mass(0.0) * L)) / (2 * math.pi)
    assert bending(c, 1)[0] == pytest.approx(f_ref, rel=0.01)


def test_c1_case_file_loads_and_masses_add_up():
    c = load(CASES / "C1.toml")
    assert c.cladding_diameter(10000.0) == pytest.approx(912.6)
    assert c.nonstructural_mass(0.0) * 1000 == pytest.approx(41.1, abs=0.1)  # kg/m: 35.7 insulation + 5.4 sheet
    assert c.pipe_mass(0.0) * 1000 == pytest.approx(138.7, abs=0.1)
    model = beam.build(c)
    assert model.total_mass == pytest.approx(29029 * (0.1387 + 0.0411) + 483.8 + c.elbow_mass()[0], rel=0.005)


def test_cantilever_static_section_forces():
    L, P, W = 10000.0, 1000.0, 5000.0
    c = tube(L, [Support("BASE", 0.0, ("lateral", "vertical", "rotation"))])
    model = beam.build(c)
    loads = np.zeros((len(model.z), 6))
    loads[-1, 0] = P  # lateral tip load in x
    loads[-1, 2] = -W  # downward tip load
    r = beam.solve(model, loads)
    s = c.segments[0]
    assert r.u[-1, 0] == pytest.approx(P * L**3 / (3 * STEEL.e * s.inertia), rel=0.02)  # shear adds a little
    assert r.M[0] == pytest.approx(P * L, rel=1e-6)
    assert r.N[0] == pytest.approx(-W, rel=1e-6)  # compression negative
    assert r.V[0] == pytest.approx(P, rel=1e-6)
    assert r.reactions[0, 0] == pytest.approx(-P, rel=1e-6)



def test_c1_loads_add_up():
    from chimney import loads, wind
    c = load(CASES / "C1.toml")
    model = beam.build(c)
    g = loads.self_weight(c, model)
    assert -g[:, 2].sum() == pytest.approx(model.total_mass * 9.81, rel=1e-9)
    r = beam.solve(model, g)
    assert r.reactions[:, 2].sum() == pytest.approx(model.total_mass * 9.81, rel=1e-9)
    site = wind.Site(25.0, "II")
    w = loads.wind_along(c, model, site, 0.0, 1.0, 1.0)
    # pipe: integral of qp b over the height, by the trapezoidal sum at element tops
    pipe = sum(site.qp(model.z[i + 1] / 1000) * 0.9126 * (model.z[i + 1] - model.z[i]) / 1000
               for i in range(len(model.z) - 1))
    elbow = site.qp((c.z_top + model.elbow[1][2]) / 1000) * (1.087 + 0.9126 / 2) * 0.9126
    assert w[:, 0].sum() == pytest.approx(pipe + elbow, rel=1e-9)
    rw = beam.solve(model, w)
    assert -rw.reactions[:, 0].sum() == pytest.approx(w[:, 0].sum(), rel=1e-9)
