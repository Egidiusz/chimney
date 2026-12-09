"""Wind actions against the Belgian annex tables."""
import pytest

from chimney import wind

# NBN EN 1991-1-4 ANB:2010 table 4.8 (vb,0 = 25 m/s, co = 1), Pa: (z, terrain I, II, III, IV)
TABLE_4_8 = [(200, 1884, 1789, 1550, 1278), (100, 1681, 1565, 1312, 1043), (30, 1352, 1208, 939, 682),
             (28, 1335, 1189, 920, 663), (20, 1249, 1098, 826, 575), (10, 1081, 919, 645, 408),
             (5, 924, 754, 482, 408), (2, 733, 556, 482, 408)]


@pytest.mark.parametrize("row", TABLE_4_8)
def test_peak_pressure_matches_anb_table_4_8(row):
    z, *values = row
    for terrain, q in zip(("I", "II", "III", "IV"), values):
        assert wind.Site(25.0, terrain).qp(z) == pytest.approx(q, abs=1.0)


def test_cf0_branches():
    # smooth cylinder, supercritical: about 0.6 to 0.8 on figure 7.28; subcritical: 1.2
    assert 0.5 < wind.cf0_cylinder(3e6, 1e-5) < 0.8
    assert wind.cf0_cylinder(1e5, 1e-5) == 1.2


def test_structural_factor_stiff_short_structure_is_below_one():
    s = wind.Site(25.0, "II")
    r = wind.structural_factor(s, h=29.0, b=0.913, n1=9.7, delta=0.03)
    assert r["R2"] < 0.1 and 0.8 < r["cscd"] < 1.0
