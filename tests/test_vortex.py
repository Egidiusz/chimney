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


# Lupi, Niemann & Hoeffer 2017: table 1 inputs (f1, d, me, delta_s, h, M1) and table 3 DMSM y_max/d for
# Iv = 0, 0.05, 0.10, 0.15, for chimneys reproduced digit for digit
LUPI = {
    16: ((0.802, 2.0, 340, 0.012, 60, 4080), (0.367, 0.333, 0.296, 0.252)),  # Pirna
    25: ((0.55, 2.62, 535, 0.015, 76.2, 8151), (0.341, 0.308, 0.272, 0.229)),  # Pittsburg
    24: ((0.51, 6.0, 1440, 0.030, 140, 40320), (0.347, 0.312, 0.275, 0.233)),  # Duisburg
    1: ((0.75, 5.1, 2090, 0.0314, 90, 37620), (0.208, 0.179, 0.149, 0.118)),  # Mitzuschima
    10: ((0.61, 2.2, 834, 0.059, 54, 9007), (0.034, 0.025, 0.019, 0.014)),  # Brovst, Sc > 10
}


@pytest.mark.parametrize("cid", sorted(LUPI))
def test_dmsm_reproduces_lupi_table_3(cid):
    (f, d, me, ds, h, m1), ref = LUPI[cid]
    for iv, y_d in zip((0.0, 0.05, 0.10, 0.15), ref):
        got = vortex.dmsm(f, d, me, ds, h, iv, mn=m1)["y_max"] / d
        assert round(got, 3) == pytest.approx(y_d, abs=1e-9)


def test_dmsm_default_modal_mass_is_lupi_m1():
    assert vortex.dmsm(0.75, 5.1, 2090, 0.0314, 90, 0.0)["y_max"] == pytest.approx(
        vortex.dmsm(0.75, 5.1, 2090, 0.0314, 90, 0.0, mn=37620)["y_max"])
