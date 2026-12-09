"""M1 (Code_Aster beam) against M0 on C1 without the elbow, where both are the same planar beam theory."""
import dataclasses
from pathlib import Path

import pytest
from aster_run import find_solver

from chimney import aster, beam
from chimney.case import load

CASES = Path(__file__).parent.parent / "cases"


@pytest.mark.skipif(find_solver() is None, reason="Code_Aster is not installed")
def test_m1_matches_m0_without_elbow(tmp_path):
    case = dataclasses.replace(load(CASES / "C1.toml"), elbow=None)
    r = aster.modes(case, tmp_path, fmax=60.0)
    assert r.ok, r.log.read_text()[-3000:]
    m1 = sorted(r.results["freq"])
    m0 = [m.frequency for m in beam.modes(beam.build(case, "x"), 4)]
    # bending modes come in x/y pairs in M1, with an axial/torsion mode (about 42 Hz) among them
    for f in m0[:3]:
        pair = [g for g in m1 if abs(g / f - 1.0) < 0.005]
        assert len(pair) == 2, (f, m1)
