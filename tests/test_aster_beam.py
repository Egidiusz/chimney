"""M1 (Code_Aster beam) against M0 (3D Python beam) on C1, elbow included: every mode below 100 Hz."""
import importlib.util
from pathlib import Path

import pytest
from aster_run import find_solver

from chimney.case import load

ROOT = Path(__file__).parent.parent
spec = importlib.util.spec_from_file_location("compare_modes", ROOT / "scripts" / "compare_modes.py")
compare_modes = importlib.util.module_from_spec(spec)
spec.loader.exec_module(compare_modes)


@pytest.mark.skipif(find_solver() is None, reason="Code_Aster is not installed")
def test_m1_matches_m0_with_eccentric_elbow(tmp_path):
    rows, m1 = compare_modes.compare(load(ROOT / "cases" / "C1.toml"), tmp_path)
    assert len(rows) == len(m1)  # the same modes below 100 Hz, coupled torsion and axial modes included
    for row in rows:
        assert row["ratio"] == pytest.approx(1.0, abs=0.005), row
        assert row["mac"] > 0.999, row
