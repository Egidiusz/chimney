# Handover

State of the project on 2026-12-09, at the end of the set-up session, so that a new session can
continue without the chat history.

## Goal

A calculation tool for steel chimneys: wind actions (EN 1991-1-4), natural frequencies, shell
resistance and buckling (EN 1993-3-2, EN 1993-1-6), fatigue (EN 1993-1-9), flanges, openings, and the
base or the supports, with EN 13084-1 and -7 where they govern. Hand checks on a beam model; FEA in
Code_Aster for openings and local details, built so each case can be checked in Ansys later.

## State

- Repository set up (layout after Egidiusz/tankjack; Egidiusz/turning-rolls was empty on 2026-12-09).
- Shared packages from Egidiusz/tools install and pass their tests; Code_Aster 18.1.11 runs
  (`docs/LOG.md`).
- `docs/PLAN.md` holds the proposal: problem statement, load cases, checks (hand or FEA), case
  parameters, models M0 to M5, the Code_Aster/Ansys correspondence, run lists, and shared code for
  Egidiusz/tools. **Not agreed yet.**
- `docs/DECISIONS.md`: choices D1 to D15 decided with Jan on 2026-12-09 (D9 only for C1; the base
  rule for self-supporting chimneys stays open). To verify: ANB on the vortex method (D5), the table
  F.2 damping value (D6), the class 2 partial factors (D4).
- First case C1 read from drawings 37348-700-001 and 37348-038-001 (`docs/CASES.md`). It is a flue pipe
  carried in a lattice tower, not a self-supporting chimney.
- No code beyond an environment test; no calculation run.

## Environment notes

- Code_Aster: `micromamba create -f <tools>/aster-run/environment.yml`, then
  `export CODE_ASTER_RUN=$(micromamba run -n code-aster which run_aster)`. In the cloud container the
  micromamba installer host (micro.mamba.pm) is blocked; the binary from the GitHub release
  `mamba-org/micromamba-releases` works, and conda-forge is reachable.

## Open points

Needed from Jan:

- agreement on `docs/PLAN.md` (checks and run list);
- the design data for C1 (site and wind, flue gas temperature and pressure, insulation, design life,
  corrosion allowance, site seismic zone), the tower drawing 37348-038-002 if the tower is in scope, the guide levels on
  one datum, and whether the guides allow vertical sliding.

Next steps once agreed: case file format and C1 case file, M0 beam engine with its tests, then the runs
of `docs/PLAN.md` section 7 in order.
