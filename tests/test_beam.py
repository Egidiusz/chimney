"""M0 against closed-form beam frequencies, and the C1 case file."""
import math
from pathlib import Path

import pytest

from chimney import beam
from chimney.case import Case, Material, PointMass, Segment, Support, load

STEEL = Material("S235", 235.0, 210000.0, 210000.0, 0.3, 7850.0, 12e-6)
CASES = Path(__file__).parent.parent / "cases"


def tube(length, supports, masses=(), d=711.2, t=8.0, insulation=(0.0, 0.0)):
    return Case("T", STEEL, (Segment(0.0, length, d, t),), tuple(supports), tuple(masses), insulation, (0.0, 0.0), None)


def euler(beta_l, length, case):
    """Euler-Bernoulli frequency in Hz for a uniform beam: beta_l^2 / (2 pi L^2) sqrt(EI / m), units N, mm, kg."""
    s = case.segments[0]
    m = case.pipe_mass(0.0) + case.nonstructural_mass(0.0)
    return beta_l**2 / (2 * math.pi * length**2) * math.sqrt(1000.0 * STEEL.e * s.inertia / m)


def test_cantilever_matches_euler_bernoulli():
    # 40 m: slender (L/r = 160), so shear and rotary inertia lower f1 by well under 0.5 %
    L = 40000.0
    c = tube(L, [Support("BASE", 0.0, ("lateral", "rotation"))])
    f = beam.modes(beam.build(c), 2)
    assert f[0].frequency == pytest.approx(euler(1.875104, L, c), rel=0.005)
    assert f[1].frequency == pytest.approx(euler(4.694091, L, c), rel=0.01)
    assert f[0].frequency < euler(1.875104, L, c)  # Timoshenko and rotary inertia only lower it


def test_simply_supported_span_matches_euler_bernoulli():
    L = 20000.0
    c = tube(L, [Support("A", 0.0, ("lateral",)), Support("B", L, ("lateral",))])
    f = beam.modes(beam.build(c), 1)[0].frequency
    assert f == pytest.approx(euler(math.pi, L, c), rel=0.005)


def test_short_span_shows_shear_deformation():
    # L/d = 5: the Timoshenko frequency sits clearly below Euler-Bernoulli
    L = 3556.0
    c = tube(L, [Support("A", 0.0, ("lateral",)), Support("B", L, ("lateral",))])
    f = beam.modes(beam.build(c), 1)[0].frequency
    assert 0.80 < f / euler(math.pi, L, c) < 0.98


def test_tip_mass_cantilever_rayleigh():
    # a heavy tip mass dominates: f ~ sqrt(k / (M + 0.2357 m L)) / 2 pi with k = 3 EI / L^3
    L, M = 10000.0, 5000.0
    c = tube(L, [Support("BASE", 0.0, ("lateral", "rotation"))], [PointMass("TIP", L, M)])
    s = c.segments[0]
    k = 3.0 * STEEL.e * s.inertia / L**3
    f_ref = math.sqrt(1000.0 * k / (M + 0.2357 * c.pipe_mass(0.0) * L)) / (2 * math.pi)
    assert beam.modes(beam.build(c), 1)[0].frequency == pytest.approx(f_ref, rel=0.01)


def test_c1_case_file_loads_and_masses_add_up():
    c = load(CASES / "C1.toml")
    assert c.cladding_diameter(10000.0) == pytest.approx(912.6)
    assert c.nonstructural_mass(0.0) * 1000 == pytest.approx(41.1, abs=0.1)  # kg/m: 35.7 insulation + 5.4 sheet
    assert c.pipe_mass(0.0) * 1000 == pytest.approx(138.7, abs=0.1)
    model = beam.build(c)
    assert model.total_mass == pytest.approx(29029 * (0.1387 + 0.0411) + 483.8 + c.elbow_mass()[0], rel=0.005)
