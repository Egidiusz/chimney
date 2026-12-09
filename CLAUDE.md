# chimney

Calculation checks for self-supporting steel chimneys. Read `docs/HANDOVER.md` before starting work:
it holds the state of the work and the open points. The standards basis is in `docs/DECISIONS.md`;
do not assume an edition, a national annex or whether EN 13084 applies.

## Working rules for this repository

- Propose the check list and the run list and get Jan's agreement before running any calculation.
  Installation checks of the tools are not calculations.
- The repository is the authority on the state of the work. Update `docs/HANDOVER.md` and add an
  entry to `docs/LOG.md` at the end of every session and after every run.
- Units are N, mm and MPa throughout; density in kg/m3; angles in degrees from the windward
  meridian. Wind pressures are in MPa inside the package (1 kPa = 0.001 MPa).
- Every check is a pure function returning a `Check` (demand, capacity). Front ends and reports are
  thin layers on top; no calculation logic goes into them.
- Regression first: a check is tested against a reference (a hand calculation, a published example,
  a Code_Aster or Ansys result) before it is used. Compare digit for digit where the source allows.
- Formulas from standards carry their clause, table or equation number in the docstring. No text of
  a standard is copied into the repository.
- A check or model that is not calibrated says so in its docstring and in the README.
- Client files stay out of git: drawings, design data, calculation notes, Ansys files. Cases go in
  `docs/CASES.md` and `cases/` by document number and parameters only, without client or site names.
- Shared code comes from Egidiusz/tools (shell-buckling, aster-run, ansys-readers). Change shared code
  there, not by copying it here. Code that other projects could use (wind actions, beam dynamics,
  flange and anchor checks) belongs in Egidiusz/tools: propose the package and its scope to Jan
  before moving anything.
- Every FEA model is built from the case file alone, with its result locations named in the case
  file, so that the same case can be rebuilt in Ansys and compared location by location
  (`docs/PLAN.md`, "Code_Aster and Ansys side by side").
- Egidiusz/tankjack and Egidiusz/turning-rolls are read-only references.

## Commands

```
pip install -e ".[dev]"
export CODE_ASTER_RUN=$(micromamba run -n code-aster which run_aster)
pytest
```
