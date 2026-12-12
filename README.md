# chimney

Calculation checks for self-supporting steel chimneys: wind actions to EN 1991-1-4 (gust response,
vortex shedding, ovalling), natural frequencies, shell resistance and buckling (EN 1993-3-2,
EN 1993-1-6), fatigue (EN 1993-1-9), flange joints, openings and the base plate with anchor bolts,
with EN 13084-1 and -7 where they govern. The standards basis is in `docs/DECISIONS.md`.

Hand checks run on a beam model; openings, the base detail and other local shell checks run as FEA in
Code_Aster, built so that the same case can be rebuilt and compared in Ansys.

The plan in `docs/PLAN.md` is agreed. Done so far: the case file, the 3D beam model M0 (`chimney.beam`,
tested against closed-form beam results and against its Code_Aster twin M1, `chimney.aster`, within
0.35 % on all C1 modes), the wind actions (`chimney.wind`, tested against ANB table 4.8) and run C1-R4
with the global hand checks. The vortex, flange, guide and fatigue checks (also `scripts/selfsupporting.py` for
C2) are not calibrated against a
reference yet; see `docs/DECISIONS.md`, "Working assumptions in R4".
`chimney.vortex` (approaches 1 and 2) is not calibrated: it is compared with 28 measured chimneys in
`validation/vortex_fullscale_results.md` (approach 2 over-predicts about 2.4 to 3.6 times on average).
Its calibration (`vortex.calibration_factor`, `validation/vortex_calibration.md`) is a reported sensitivity only (D58; D56 withdrawn) and rests on those 23
chimneys only (characteristic bias by Scruton band, EN 1990 D.7.2); it gives credit (divide by 1.285) only for Sc 1.5
to 2.5. The fatigue relaxations of `selfsupporting.py --variants` (Rayleigh amplitudes, wind directions) are review
assumptions, not EN 1991-1-4. `vortex.annex_g_2026` (EN 1991-1-4:2026 Annex G, comparison only) is not calibrated;
its turbulence below vcrit 10 m/s (`iu_annex_g`) is our reading of G.5.4, and it is compared with the same chimneys
in `validation/vortex_annex_g_results.md`.
`vortex.dmsm` (Damping Modified Spectral Method of Lupi, Niemann & Hoeffer 2017, comparison only) is not in
any standard and not calibrated: it is checked only against the authors' own table 3.

## Layout

- `src/chimney/`: the package (inputs as data classes, every check a pure function).
- `tests/`: regression tests against reference values.
- `cases/`: case files by their parameters only, no client documents.
- `docs/HANDOVER.md`: state of the work, for the next session.
- `docs/DECISIONS.md`: standards basis and decisions, with what is still open.
- `docs/CASES.md`: the cases, by document number and parameters.
- `docs/PLAN.md`: problem statement, checks, models and run list (proposed).
- `docs/LOG.md`: dated log of sessions and runs.

## Shared packages

From [Egidiusz/tools](https://github.com/Egidiusz/tools): `shell-buckling` (EN 1993-1-6 formulas),
`aster-run` (Code_Aster 18.1.11 environment and launcher) and `ansys-readers` (`ds.dat`, `file.rst`).

```
pip install -e ".[dev]"          # installs the three packages from Egidiusz/tools
micromamba create -f <tools>/aster-run/environment.yml
export CODE_ASTER_RUN=$(micromamba run -n code-aster which run_aster)
pytest
```

## Conventions

- Units N, mm, MPa; density kg/m3; levels in m above the top of the foundation where a level is
  quoted in prose, mm in the package.
- z upwards along the chimney axis, origin at the underside of the base plate.
- Angles in degrees about the axis, measured from the windward meridian (0) towards +y; the case file
  gives the angle of every opening and attachment in the same system.
- Shell segments are listed from the bottom up.
