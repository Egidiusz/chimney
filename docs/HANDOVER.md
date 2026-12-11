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
- C1 case file, M0 (`chimney.beam`, 3D) and M1 (`chimney.aster`) written and tested; runs R1, R2 and R4
  done (`docs/LOG.md`): f1 = 9.69 Hz; every global check far below 1 (largest: vortex criterion 0.77,
  fatigue cut-off 0.46). Working assumptions of R4 are listed at the end of `docs/DECISIONS.md`.

## Environment notes

- Code_Aster: `micromamba create -f <tools>/aster-run/environment.yml`, then
  `export CODE_ASTER_RUN=$(micromamba run -n code-aster which run_aster)`. In the cloud container the
  micromamba installer host (micro.mamba.pm) is blocked; the binary from the GitHub release
  `mamba-org/micromamba-releases` works, and conda-forge is reachable.

## Open points

Needed from Jan:

- the outlet mass beyond the bend (assumed 40 kg);
- for C1 (preliminary data are in `docs/CASES.md`): final design data. The spring variant (D9,
  C1-R3) is deferred; it will need the tower drawing 37348-038-002.

K13 (toughness) is closed as a screening, agreed not to govern: the nominal stress in the accidental
combination of EN 1993-1-10 (2.1) stays below 0.05 fy (R4 section utilisation 0.047 at ULS), far under
the 0.25 fy column of table 2.1, and the parts are thin (shell 8 mm, flanges P265GH, brackets S235JR).
Not checked digit for digit: table 2.1 is not in the repository's sources (the JRC commentary explains
its background but does not reproduce it). Recheck with table 2.1 if a part thicker than about 30 mm or
a JR grade in tension appears.

K9'' guides: D16 (play at most 5 mm) and D17 (two guides per level, no PTFE, pad under lug 21). R5b done:
without pad the shell at the lug root fails (0.52); pad 10 x 300 x 400 with a 20 mm lug passes (1.3).
Vortex inside the play: settled by friction on the lean faces (see LOG, time-history entries). Lug 21 20 mm
(Jan). To confirm with Jan: fatigue detail categories at the lug root. Categories checked 2026-12-10 against EN 1993-1-9
+ AC:2009 and the NBN ANB (LOG): root 36* confirmed (table 8.5 detail 3); lug toe table 8.5 detail 1, l about
30 mm, category 80 (63 was low). ANB table 3.1 ANB gives gamma_Mf 1.00-1.25, not 1.35. D18 (Jan, most conservative):
gamma_Mf 1.25, root 36, toe 63 with level C; scripts updated. Seed study rerun at mu 0.15 (Jan; mu 0 dropped):
seeds 1-5 give lug toe Miner 0 to 1.42 (seed 2, burst at 18 m/s), root at most 0.32; the earlier quiet result at
mu 0.15 is not reproduced (LOG). R4 fatigue cut-off 0.424 with 1.25. D19 (Jan): toe category 80 with lug welds to
ISO 5817 B90; seeds 1-20 at mu 0.15: toe Miner at most 0.68, root 0.32 (LOG). Impact peaks up to 33 kN pair (16.5 kN per
lug) checked statically against R5b: 0.87 (0.94 on the MNA lower bound), passes (LOG). Open: B90 to go on the drawing.

R5 and R6 (M2 shell model of the bottom part, z 0-4.5 m, src/chimney/bottom.py): linear static for
1.1G + 1.4(W + friction) at four wind directions, MNA of W090 (fy 169), LBA of W000. Geometry per D20, with
pad pos 20 (envelope 322 x 276, 8 mm = t_pipe, from 36 mm below the plate to 36 mm above the gusset tops, all Jan 2026-12-10;
) as a thicker shell sqrt(8^2 + 8^2). With the pad: pipe outside the pad at most 74 MPa surface
(35 membrane) at the pad edge; pad at the gusset roots about 200 MPa surface, 80 membrane; door and inlet
edges about 24 MPa; surface peaks 360-440 MPa only at the gusset and plate corners (singular). MNA
converged beyond load factor 2.2 (needs 1.0; stopped there), LS1 passes. LBA lowest factor 18.1 (13.4
without pad). Bolts held at single nodes: tension at most 2.4 kN (outer), inner bolts bear about 21 kN.

Next steps: the bolt and weld checks at B-B (EN 1993-1-8) from the M2 reactions, fatigue screening of the
B-B details (door and inlet screened out), R3 spring variant, the tower.

K10 door and inlet (2026-12-11): screened out. Both sit below the fixed support B-B, so the vortex and gust
response of the pipe above does not pass through them; the only varying load there is the wind on the hanging
2.5 m below B-B. Characteristic wind moment at the door top 0.08 kNm (0.025 MPa nominal, 0.1 MPa with an
opening factor 4), at the inlet top 0.34 kNm (0.44 MPa with factor 4), against the class 36 cut-off 11.7 MPa
(gamma_Mf 1.25). Jan agrees for the door; no cyclic duct loads to consider (Jan, 2026-12-11), so the inlet is closed too.

B-B support (2026-12-11, LOG): bolts M16 8.8 and fillet welds pass by a wide margin (largest 0.12). Wind fatigue
passes with the EN 1991-1-4 B.3 gust spectrum. Vortex fatigue at the gusset ends is open: guide impacts in
bursts at 16-18 m/s give B-B force ranges of 28-38 kN, and the M2 peaks at the gusset corners are singular.
Sensitivity (LOG 2026-12-11): the bursts appear with modes to 150 Hz and stiff contact, and more often with the
bracket rotational stiffness at B-B; without the modes above 50 Hz they vanish. The model cannot decide whether
impacts occur; next step to agree with Jan.

C2 (2026-12-11): 55 m self-supporting stainless stack Ø2600 (BR 16174 AA), a blind validation case: Jan knows
the verdict; do not ask for it before the checks are done. Case read, check list and run list agreed (PLAN
section 8, D21-D27). R1-R3 done (LOG 2026-12-11): f1 1.146 Hz; strength passes with the F.18 aerodynamic damping
(buckling 0.88) but not without (1.19, D25 open); vortex by method 2 fails with or without the ANB E.1.6 rib factor 3; the verdict (failure) matches the known outcome (Jan, 2026-12-11)
(amplitude 1.75 x limit with ribs, fatigue Miner in the hundreds). D25 decided (aerodynamic damping in, D.3 as bound). R4 (base chair
shell model) puts the fatigue hot spot at the top-ring weld toe on the shell, over the gussets: SCF 1.6-2.4 on the
base nominal stress, governing or close to it (LOG). The stack collapsed by fatigue at the base (crack not found; Jan thinks the ring upper toe). Open: crack location to confirm, time to collapse (rib calibration), rib credit, ovalling,
flange plates. Work on branch claude/project-thread-v7abpw (not merged to main).

C3 (2026-12-11, thread "Check lined 36 m stack"): self-supporting refractory-lined stack, ID 1780, 36.15 m, P265GH,
two parts with a bolted flange, helical strakes on the top 5.67 m (raised part). Case read (`docs/CASES.md`), checks
and runs proposed (PLAN section 9, D28-D35), not agreed. Waiting for Jan: blind or not, shell thicknesses, lining,
flange, base, strakes, inlet. Work on branch claude/project-thread-vemunj, started from the C2 branch (v7abpw).
Strake question answered 2026-12-11 (LOG): strakes or a damper needed in every variant (vortex fatigue Miner 400+
at the base even in the best case); ovalling to be looked at. D33 replaced by Jan: no strakes assumed, to see whether
they are needed. Next if Jan wants: strake design (height, pitch, drag), lining density confirmed, ovalling.
