# Log

Newest first. One entry per session or run: date, what was done, what it gave, where it is written up.

## 2026-12-09, set-up

- Repository created: CLAUDE.md, README, docs (HANDOVER, DECISIONS, CASES, PLAN, this log), an empty
  package and an environment test. Layout taken from Egidiusz/tankjack, because Egidiusz/turning-rolls
  has no commits yet.
- Shared packages installed from Egidiusz/tools (commit of 2026-12-09) in editable mode:
  shell-buckling 0.1.0, aster-run 0.1.0, ansys-readers 0.1.0 with `[rst]` (ansys-mapdl-reader 0.56.0).
- Code_Aster 18.1.11 (conda-forge build `py314_nompi_h013b237_2`) installed with micromamba from
  `aster-run/environment.yml`. The package tests pass: shell-buckling 22, aster-run 8, ansys-readers 13.
  The aster-run test includes a real Code_Aster run (cantilever strip, tip deflection and Euler load
  against beam theory within 1 %).
- Drawings 37348-700-001 and 37348-038-001 read into `docs/CASES.md` as case C1: a flue pipe carried
  in a lattice tower. Design data not supplied yet.
- Decisions D1 to D15 taken with Jan and recorded in `docs/DECISIONS.md`; the vortex spoilers are
  left out of C1.
- Preliminary C1 design data entered in `docs/CASES.md` (wind, seismic, temperatures, insulation,
  flue gas, no corrosion allowance). Checks K13 (toughness) and K14 (seismic screening) added.
  Support and guide levels read from the drawings and confirmed as drawn; design life 50 years,
  importance factor 1.4, ground type C, no duct loads.
- No calculation run. The proposal in `docs/PLAN.md` waits for Jan's agreement.
