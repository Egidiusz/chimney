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
- C1 case file, M0 (`chimney.beam`) and M1 (`chimney.aster`) written and tested; runs R1 and R2 done
  (`docs/LOG.md`): f1 of the free top 10.36 Hz (M1). M0 is planar and misses the torsion coupling of the
  eccentric elbow (1.35 % in the y plane).

## Environment notes

- Code_Aster: `micromamba create -f <tools>/aster-run/environment.yml`, then
  `export CODE_ASTER_RUN=$(micromamba run -n code-aster which run_aster)`. In the cloud container the
  micromamba installer host (micro.mamba.pm) is blocked; the binary from the GitHub release
  `mamba-org/micromamba-releases` works, and conda-forge is reachable.

## Open points

Needed from Jan:

- the elbow geometry (centreline radius, outlet mass; assumed R = 1000 mm, 40 kg), which governs f1;
- the 1 470 kg of the 700-001 BOM total that is not in the itemised list;
- D6: confirm 0.020 (table F.2, external insulation) as the design damping;
- for C1 (preliminary data are in `docs/CASES.md`): final design data. The spring variant (D9,
  C1-R3) is deferred; it will need the tower drawing 37348-038-002.

Next steps: make M0 a 3D beam (torsion and axial) or take frequencies from M1; then R4 (static load cases
and hand checks: wind actions to EN 1991-1-4 with the Belgian annex, vortex approach 2, section, buckling,
flanges, guides, fatigue, toughness, seismic screening), then R5 and R6 (M2 shell model).
