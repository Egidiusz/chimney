"""The shared packages import and Code_Aster is found. The real Code_Aster run is tested in aster-run itself."""
import aster_run
import shell_buckling
from ansys_readers import dsdat


def test_shared_packages_import():
    assert aster_run.run and shell_buckling and dsdat.read


def test_code_aster_found_or_reported():
    # not a failure without Code_Aster: the FEA runs are skipped then, the hand checks still run
    solver = aster_run.find_solver()
    assert solver is None or solver.endswith("run_aster")
