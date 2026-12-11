"""chimney.vortex against the amplitudes logged for C2 and C5 by scripts/selfsupporting.py (same formulas,
inputs rounded as in reviews/vortex-sensitivity/m2.py), and basic properties. Not a calibration: see the module
docstring."""
import pytest

from chimney import vortex, wind


@pytest.mark.parametrize("f,b,me,h,z,logged", [(1.146, 2.607, 384, 55.0, 60.0, 1.368),  # C2
                                                (1.009, 2.016, 424, 48.0, 48.0, 0.974)])  # C5
def test_approach_2_reproduces_logged_cases(f, b, me, h, z, logged):
    iv = wind.Site(26.0, "II").iv(z)
    assert vortex.approach_2(f, b, me, 0.012, h, iv)["y_max"] == pytest.approx(logged, rel=0.005)


def test_scruton_matches_lupi_table_1():
    # Lupi, Niemann & Hoeffer 2017, table 1, row 4 (TNO): delta 0.015, me 233 kg/m, d 1.58 m, Sc 2.24
    assert vortex.scruton(0.015, 233.0, 1.58) == pytest.approx(2.24, abs=0.01)


def test_turbulence_and_damping_reduce_the_amplitude():
    base = vortex.approach_2(0.6, 2.0, 400.0, 0.012, 50.0, iv=0.0)["y_max"]
    assert vortex.approach_2(0.6, 2.0, 400.0, 0.012, 50.0, iv=0.15)["y_max"] < base
    assert vortex.approach_2(0.6, 2.0, 400.0, 0.05, 50.0, iv=0.0)["y_max"] < base
    assert vortex.approach_1(0.6, 2.0, 400.0, 0.05, 50.0)["y_max"] < vortex.approach_1(0.6, 2.0, 400.0, 0.012, 50.0)["y_max"]
