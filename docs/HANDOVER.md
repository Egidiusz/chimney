# Handover

State of the project on 2026-12-12, after the consolidation of every case branch onto main, so that a new
session can continue without the chat history.

## Goal

A calculation tool for steel chimneys: wind actions (EN 1991-1-4), natural frequencies, shell
resistance and buckling (EN 1993-3-2, EN 1993-1-6), fatigue (EN 1993-1-9), flanges, openings, and the
base or the supports, with EN 13084-1 and -7 where they govern. Hand checks on a beam model; FEA in
Code_Aster for openings and local details, built so each case can be checked in Ansys later.

## State of the repository

- Everything is on main since 2026-12-12 (LOG, "Consolidation"): cases C1 to C7, the vortex validation,
  calibration, DMSM and Annex G comparison, and the reviews. The old `claude/project-thread-*` branches are
  contained in main and can be deleted; no work lives only on a branch.
- Shared packages from Egidiusz/tools install and pass their tests; Code_Aster 18.1.11 runs (`docs/LOG.md`).
  pytest: 38 passed, 1 skipped where Code_Aster is not installed (2026-12-12).
- `docs/PLAN.md`: problem statement, load cases, checks, case parameters, models M0 to M5, the Code_Aster/Ansys
  correspondence, run lists, shared code for Egidiusz/tools; per case sections 7 (C1), 8 (C2), 9 (C3),
  10 (C5), 11 (C7), 12 (C4, numbered 9 on its branch).
- `docs/DECISIONS.md`: D1 to D60. D21 is C1's B-B support; C2's material is D60 (renumbered at the
  consolidation, mapping at the top of the file). Next free number D61.
- Vortex basis (all cases): **D58**, code-literal EN 1991-1-4:2005 approach 2 with NBN ANB:2010, all N cycles at
  y_max in one plane. The calibration (/1.285 for Sc 1.5-2.5), Rayleigh amplitudes (kp > 2), wind-direction
  factor 0.7, Annex G 2026 (D57: first generation kept) and DMSM are reported comparisons only
  (`scripts/selfsupporting.py --variants`, `docs/vortex-reruns.md`). The ANB E.1.6 rib factor 3 is reported
  beside every verdict (D52); Jan's view after C2: method 2 divided by 3 is a conservative procedure, so check the
  rib geometry rather than doubting the credit. gamma_Q 1.4 on the vortex peak at ULS stays (EN 1993-3-2).
- Code: `chimney.beam` (M0, 3D, with the tower as an equivalent cantilever, D59), `chimney.aster` and the
  `aster_*` shell models (M1-M3), `chimney.wind`, `chimney.vortex` (approaches 1 and 2, calibration, Rayleigh
  blocks, `annex_g_2026`, `dmsm`), `chimney.shell`, `chimney.bottom`, `chimney.chair`, `chimney.lug`;
  self-supporting cases run through `scripts/selfsupporting.py`.

## Cases

**C1** (flue pipe Ø711 in a lattice tower, 37348-700-001 and 37348-038-001). R1, R2, R4-R6 done: f1 9.69 Hz;
global checks far below 1. K13 toughness screened out (accidental combination below 0.05 fy; recheck with
EN 1993-1-10 table 2.1 if a part over about 30 mm or a JR grade in tension appears). K9'' guides: D16 (play at
most 5 mm), D17 (two guides per level, no PTFE, pad under lug 21), lug 21 20 mm, D18 (gamma_Mf 1.25, root 36,
toe 63 level C), D19 (toe 80 with lug welds ISO 5817 B90): seeds 1-20 at mu 0.15 give toe Miner at most 0.68,
root 0.32; impact peaks 0.87 static (0.94 on the MNA lower bound). M2 bottom part (D20, pad pos 20): MNA beyond
2.2, LBA 18.1. K10 door and inlet screened out (below B-B; no cyclic duct loads, Jan). B-B: proposal A, base plate
closed to the pad with a double fillet a = 8 (D21): every hot spot passes under the vortex bursts (Miner 0.38 at
the root), MNA beyond 2.5, bolts and welds at most 0.12. Closed. Open: B90 to go on the drawing; R3 spring variant
(D9; needs tower drawing 37348-038-002); the tower (D13); final design data; outlet mass beyond the bend (40 kg
assumed).

**C2** (55 m stainless stack Ø2600, BR 16174 AA; Jan calls it 16174), blind validation. R1-R4 done: f1 1.146 Hz;
strength passes with the F.18 aerodynamic damping (buckling 0.88; D25 decided); vortex method 2 fails with and
without the rib factor 3; the verdict (failure) matches the known outcome, collapse by base fatigue after about
24 years. R4 (base chair shell model) puts the hot spot at the top-ring weld toe over the gussets (SCF 1.6-2.4).
Rib back-calculation from the 24-year life logged. Open: crack location, rib calibration, ovalling, flange plates.

**C3** (lined 36 m stack, ID 1780, P265GH, strakes on the top 5.67 m; quotation). D28-D35 proposed, D33 replaced
by Jan (no strakes assumed). Strakes or a damper needed in every variant (vortex Miner 400+ at the base; under
D58 the light lining still fails). Jan's vortex notebook compared (file not in git). Next if Jan wants: strake
design, lining density, ovalling.

**C4** (stainless ID 3000, 29 m, in a structure; data sheet C2RO-FEL3-255-DS-034 rev 2). Past quotation (Jan): his
answer then (no strakes, top ring) agrees with the screening. Closed; D36-D40, PLAN section 12, nothing run.

**C5** (48 m S235 stack ID 2000, RF 19344 AA rev 1; existing, 20+ years in service). D41-D47. S1: f1 1.01 Hz, vcrit
11.3 m/s, Sc 2.0, amplitude 974 mm against 202, fatigue Miner 1e3-1e6; along-wind strength passes. Not acceptable
as drawn under D58. Original note rev 0 (2002) compared: NBN B 03-002, linear vortex formula 171 mm; with EN
1993-1-9 even that gives Miner 30-1000. Ovalling open (rings ignored in S1). Client calculation note written
2026-12-12 (Claude Doc "C5 stack: vortex-induced vibration calculation note", not in git): inspection, measured
frequency and damping recommended. Waiting for Jan: inspection, mitigation; runs C5-R2 to R6 proposed (PLAN
section 10); anchors with both rings under V.

**C6** (flare stack 42.4 m, built from note RN-13-089-001 rev 0 only; drawing TC29286AA not in hand). R1-R3: modes
within 2 % of the note. With the rib factor 3 mode 2 passes new and corroded (`cases/C6c.toml`); flange bolts need
preload; without rib credit the corroded stack fails in mode 2 (buckling 1.69). Open: eps0 for method 2, actual wall
thickness after 13 years, the drawing for levels and ribs.

**C7** (Ø609.6 x 6.35 TP304L pipe, 30 m, in a 24 m lattice tower; 37466-700-001 rev D, 37466-032-002 rev 02).
D48-D55, D59. R3 adds the tower as an equivalent cantilever, R4a the guide frames (UPN flat, confirmed by Jan),
R4b the time history with play. Closed 2026-12-12 (Jan): acceptable with the rib credit; top mass 54.3 kg (top
flange only): buckling at the top guide 0.40 with ribs, 1.18 without. Jan prefers to stop refining once the
verdict is clear.

## Reviews (no case files)

- 75 m stack, note LB-1500-1-0003 rev 1 (2014, handwritten): not OK as it stands, the vortex amplitude (50 mm, from
  an outside document) is about 20 x below a method 1 screening; unverified rather than failed after the
  conservatism review. Waiting for Jan: the vortex document, and whether to open it as a case.
- Note RN-13-089-001 rev 0: not OK as it stands (mode 2 not checked, flange bolt fatigue understated, flange plate
  net section 1.17). Findings in the Claude Doc "Review of RN-13-089-001 rev 0"; C6 is built from it.
- Conservatism review of the C3-C7 and 75 m vortex verdicts (report in the project files,
  reviews/vortex-conservatism-review.md). Its proposals became D56, now withdrawn by D58: sensitivity variants only.

## Vortex validation

`scripts/validate_vortex.py` on `validation/vortex_fullscale.csv` (Lupi et al. 2017 table 1, 27 chimneys, plus the
Aachen stack): approach 2 over-predicts the 23 measured chimneys by a geometric mean of 3.6 (Iv 0) or 2.4 (Iv 0.15),
3.3-3.8 for Sc < 5; approach 1 1.3 on average but 7 of 23 under. DMSM: 1.77 (Iv 0), 0.97 (Iv 0.15, 9 of 23 under).
Annex G 2026 (`scripts/validate_annex_g.py`): 3.06 with the G.5.4 reading, 1.85 with Iu 0.15. Calibration bands in
`validation/vortex_calibration.md`.

## Environment notes

- Code_Aster: `micromamba create -f <tools>/aster-run/environment.yml`, then
  `export CODE_ASTER_RUN=$(micromamba run -n code-aster which run_aster)`. In the cloud container the
  micromamba installer host (micro.mamba.pm) is blocked; the binary from the GitHub release
  `mamba-org/micromamba-releases` works, and conda-forge is reachable.

## Open points

Needed from Jan:

- C5: inspection results, mitigation choice, whether to run C5-R2 to R6.
- 75 m note: the vortex document, and whether to open a case.
- C1: final design data, B90 on the drawing, the tower drawing 37348-038-002 for the spring variant.
- Shared code: whether `chimney.wind` and `chimney.vortex` move to a wind-actions package in Egidiusz/tools
  (PLAN section 6; to propose before moving anything).
- Annex G: revisit D57 when the Belgian annex to EN 1991-1-4:2026 appears (first generation withdrawn by 2028-03);
  prA1:2026 not read.

Other open work: method 1 regression against Rakočević & Popović 2018; the char95 warning for Sc 5-20 (C6c and C7
rib passes not secured at the 95 % level, reported only under D58).
