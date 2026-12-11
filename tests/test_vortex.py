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


def test_calibration_bands_match_the_validation_table():
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
    import calibrate_vortex
    _, res = calibrate_vortex.bands(str(Path(__file__).parents[1] / "validation" / "vortex_fullscale.csv"))
    for (lo, hi, n, gm, lk), (_, _, sel, gm2, _, lk2) in zip(vortex.CALIBRATION_BANDS, res):
        assert len(sel) == n
        assert gm2 == pytest.approx(gm, abs=0.0006)
        assert lk2 == pytest.approx(lk, abs=0.0006)


def test_characteristic_bias_against_en1990_table_d1():
    # EN 1990 table D1, Vx unknown, n = 20: k_n = 1.77 (the Student form gives 1.770)
    import math
    xs = [math.exp(v) for v in (-1.0, 1.0) * 10]
    gm, s, lk = vortex.characteristic_bias(xs)
    assert math.log(lk) == pytest.approx(-1.77 * s, abs=0.01)


def test_rayleigh_blocks_hold_all_cycles_and_reduce_damage():
    blocks = vortex.rayleigh_blocks(100.0, 3.0, 1e6)
    assert sum(n for _, n in blocks) == pytest.approx(1e6, rel=1e-4)
    # slope 3: sum (S/Speak)^3 n / N = 2^1.5 Gamma(2.5) / kp^3 (sens.py ray())
    import math
    d = sum(n * (s / 100.0) ** 3 for s, n in blocks) / 1e6
    assert d == pytest.approx(2**1.5 * math.gamma(2.5) / 27.0, rel=1e-3)
