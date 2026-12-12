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

- Annex G (EN 1991-1-4:2026) runs done (LOG 2026-12-12, docs/EN1991-1-4-2026-annexG.md): the C3 and C6 verdicts
  hinge on the low-turbulence clause G.5.4 (3) for vcrit < 10 m/s. D57: first generation kept, Annex G reported
  as a comparison only; revisit when the Belgian annex to the 2026 edition appears. prA1:2026 not read;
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

Next steps: R3 spring variant, the tower (D13). B-B, door and inlet are closed (see below).

K10 door and inlet (2026-12-11): screened out. Both sit below the fixed support B-B, so the vortex and gust
response of the pipe above does not pass through them; the only varying load there is the wind on the hanging
2.5 m below B-B. Characteristic wind moment at the door top 0.08 kNm (0.025 MPa nominal, 0.1 MPa with an
opening factor 4), at the inlet top 0.34 kNm (0.44 MPa with factor 4), against the class 36 cut-off 11.7 MPa
(gamma_Mf 1.25). Jan agrees for the door; no cyclic duct loads to consider (Jan, 2026-12-11), so the inlet is closed too.

B-B support (2026-12-11, LOG): bolts M16 8.8 and fillet welds pass by a wide margin (largest 0.12). Wind fatigue
passes with the EN 1991-1-4 B.3 gust spectrum. Vortex fatigue at the gusset ends is open: guide impacts in
bursts at 16-18 m/s give B-B force ranges of 28-38 kN, and the M2 peaks at the gusset corners are singular.
Sensitivity (LOG 2026-12-11): the bursts appear with modes to 150 Hz and stiff contact, and more often with the
bracket rotational stiffness at B-B; without the modes above 50 Hz they vanish. Hot spots on the refined M2
(Jan chose to design B-B for the bursts): the brackets fail in fatigue under any guide contact (Miner 18 for
taps at 5 m/s, up to 3300 with bursts), at the gusset free edge and base plate inner edge, because they bend
out of plane under tangential force. Proposal A (Jan's choice, 2026-12-11): base plate extended to the pad and
welded, gussets welded to it over their length. With A every hot spot passes under the bursts (Miner at most
0.24 with the bracket springs), wind is below the cut-off, static peaks drop by about two thirds, LBA 27.6.
Jan adopted A with a double fillet a = 8 (D21, Miner 0.38 at the root); in the case file. MNA with the closed
bracket passes (beyond 2.5); bolts and welds at most 0.12. B-B is closed.

Review of a third-party note (2026-12-11, LOG): 75 m stack, LB-1500-1-0003 rev 1. Not a case; verdict not OK as it
stands because the vortex amplitude (50 mm, from an outside document) is about 20 x below a method 1 screening.
Waiting for Jan: the vortex document, and whether to open it as a case with a C5-S1 style screening.

Conservatism review (2026-12-11, LOG): the vortex verdicts of C3-C7 and the 75 m note were re-examined against
their assumptions (report reviews/vortex-conservatism-review.md in the project files). C6 now passes for vortex with
the rib credit, C7 passes with ribs, the 75 m note is unverified rather than failed; C3, C4, C5 unchanged. Proposed
to Jan, not agreed: report Rayleigh-amplitude and wind-direction-spread fatigue variants in selfsupporting.py. The
case branches themselves were not changed.

C4 (2026-12-11, thread "Decide whether new stack needs strakes"): stainless stack ID 3000, 29 m, in a structure
(support brackets, one guide, 22.5 m free top), from data sheet C2RO-FEL3-255-DS-034 rev 2. Only question: are
strakes required. Case read, checks K1-K4 and runs C4-R1 to R3 proposed (`docs/PLAN.md` section 9, D36-D40); not to be run:
Jan (2026-12-11) says it is a past quotation that was not won; he only wanted to know if his answer then was right. His answer (no strakes, top ring) agrees with the screening; closed. Screening (LOG): bending vortex out of range with rigid supports (vcrit 77 m/s); depends on the
structure's lateral stiffness at the guide; ovalling criterion fails for every thickness, so rings (or strakes).

C2 (2026-12-11): 55 m self-supporting stainless stack Ø2600 (BR 16174 AA), a blind validation case: Jan knows
the verdict; do not ask for it before the checks are done. Case read, check list and run list agreed (PLAN
section 8, D21-D27). R1-R3 done (LOG 2026-12-11): f1 1.146 Hz; strength passes with the F.18 aerodynamic damping
(buckling 0.88) but not without (1.19, D25 open); vortex by method 2 fails with or without the ANB E.1.6 rib factor 3; the verdict (failure) matches the known outcome (Jan, 2026-12-11)
(amplitude 1.75 x limit with ribs, fatigue Miner in the hundreds). D25 decided (aerodynamic damping in, D.3 as bound). R4 (base chair
shell model) puts the fatigue hot spot at the top-ring weld toe on the shell, over the gussets: SCF 1.6-2.4 on the
base nominal stress, governing or close to it (LOG). The stack collapsed by fatigue at the base (crack not found; Jan thinks the ring upper toe). Open: crack location to confirm, time to collapse (rib calibration), rib credit, ovalling,
flange plates. Work on branch claude/project-thread-v7abpw (not merged to main).

C5 (2026-12-11, thread "Assess stack design 19344AA"): 48 m self-supporting S235 stack ID 2000 (RF 19344 AA rev 1,
2003), 15/10/8 mm, cone base, two bolted flanges, no strakes or damper. Case read (`docs/CASES.md`, `cases/C5.toml`,
assumptions D41-D47). Screening S1 (LOG): f1 1.01 Hz, vcrit 11.3 m/s, Sc 2.0: vortex amplitude 974 mm against 202
(4.8x), fatigue Miner 1e3-1e6 at every detail; ovalling open; along-wind strength passes (buckling 0.57, 0.81
without delta_a; anchors 0.50-0.73 with both rings). Verdict: not acceptable as drawn; strakes or a damper needed.
Existing stack (Jan); original note rev 0 2002-12-17 compared (LOG): it used NBN B 03-002, a linear vortex formula
(171 mm) and an allowable fatigue stress of 66.8 MPa; with EN 1993-1-9 even 171 mm gives Miner 30-1000. Ovalling
in S1 ignored the rings (7-10 m apart): open, not failed. Proposed: inspection of the base chair, the cone weld at
+3.2 m, the C-C flange (bolts, gusset ends) and thickness gauging. Waiting for Jan: inspection, site, mitigation;
runs C5-R2 to R6 proposed (PLAN section 10).

Waiting for Jan: new or existing stack, site, mitigation choice; runs C5-R2 to R6 proposed (PLAN section 10).
Calculation note for the client written 2026-12-12 (Claude Doc "C5 stack: vortex-induced vibration calculation
note", code-literal D58 numbers, LOG): existing stack, 20+ years in service; inspection and measured damping
recommended.
Branch claude/project-thread-qjqgsx (main + C2 branch merged).

External review (2026-12-11, LOG): calculation note RN-13-089-001 rev 0 (flare stack, 44.5 m, drawing TC29286AA, not C5)
reviewed for Jan: not OK as it stands (mode 2 not checked, flange bolt
fatigue understated, flange plate net section 1.17; rib credit accepted on the C2 indication if the rib geometry meets the ANB). Findings in the project's Claude Doc; no case file made.
C6 (case built from that note, LOG C6-R1 to R3): modes match the note within 2 %. With the rib factor 3 mode 2 passes
new and corroded (worst: corroded, girth weld 9/7 at 28.1 m, Miner 0.76 with eps0 0.15, about 1.5 with the note's 0.3);
the flange bolts need preload. Without rib credit the corroded stack fails in mode 2. Open: eps0 for method 2, actual
wall thickness after 13 years, drawing TC29286AA for levels and ribs.

C7 (2026-12-11, thread "Assess stack drawings 37466"): Ø609.6 x 6.35 TP304L flue pipe, 30.0 m, standing on its base
in a 24 m lattice tower (37466-700-001 rev D as built, 37466-032-002 rev 02), guides at about 12, 18, 24 m, free end
6.03 m with ANB-type ribs (60 x 5 x 490) on the top 3 m. Same family as C1. Case file and docs written (D48-D55,
PLAN section 11). Site, insulation and temperature given by Jan (D49-D51). S1 and R2 done (LOG): f1 8.79 Hz (M1 agrees),
vcrit 29.8 m/s; passes only with the ANB rib factor 3 (buckling at the top guide 0.72, 2.15 without), and the result
hangs on the top mass and damping (top 55 kg instead of 80: 1.06 with ribs). R3 (2026-12-12, D59) adds the tower as an
equivalent cantilever: tower sway 2.71 Hz (vcrit 9.2 m/s, harmless for the pipe), free end 8.27 Hz; buckling at the top
guide 1.19 without and 0.40 with rib credit (levels corrected: pipe BOS 310 above tower BOS); soft guide frames shift
the problem to fatigue (LOG). R4a (guide frame stiffness, UPN taken flat: 13.7 / 30.9 kN/mm): buckling 1.00 / 0.34,
Miner 0.19 / 0.007 (no ribs / ribs); with the UPN web vertical (1.4 kN/mm) fatigue fails without ribs (12). R4b time
history: lock-in of the sway mode at 9 m/s only with full correlation and closed guides (Miner 83), none with 6 b
correlation or 2-4 mm play. UPN flat confirmed by Jan. Closed 2026-12-12 (Jan): acceptable with the rib credit (top mass 54.3 kg per Jan: buckling 0.40 with, 1.18 without). Assumed: delta_s 0.012. Branch
claude/project-thread-jqhrnu (C6 branch as base).
C3 (2026-12-11, thread "Check lined 36 m stack"): self-supporting refractory-lined stack, ID 1780, 36.15 m, P265GH,
two parts with a bolted flange, helical strakes on the top 5.67 m (raised part). Case read (`docs/CASES.md`), checks
and runs proposed (PLAN section 9, D28-D35), not agreed. Waiting for Jan: blind or not, shell thicknesses, lining,
flange, base, strakes, inlet. Work on branch claude/project-thread-vemunj, started from the C2 branch (v7abpw).
Strake question answered 2026-12-11 (LOG): strakes or a damper needed in every variant (vortex fatigue Miner 400+
at the base even in the best case); ovalling to be looked at. D33 replaced by Jan: no strakes assumed, to see whether
they are needed. Next if Jan wants: strake design (height, pitch, drag), lining density confirmed, ovalling.
Vortex validation against full-scale chimneys (2026-12-11, branch claude/project-thread-1qzr2j, LOG): Jan agreed
a validation table of approaches 1 and 2 against measured chimneys. `chimney.vortex` holds both approaches as pure
functions (approach 2 as in scripts/selfsupporting.py, reproduces the logged C2 and C5 amplitudes;
selfsupporting.py itself is not yet switched over). `scripts/validate_vortex.py` runs them on
`validation/vortex_fullscale.csv` (Lupi et al. 2017 table 1, 27 chimneys, plus the Aachen stack from Galemann &
Ruscheweyh 1992); table in `validation/vortex_fullscale_results.md`. Result: approach 2 over-predicts the 23
measured chimneys by a geometric mean of 3.6 (Iv 0) or 2.4 (Iv 0.15), and by 3.3 to 3.8 for Sc < 5; one (Iv 0)
or four (Iv 0.15) of 23 under-predict. Approach 1: 1.3 on average but 7 of 23 under-predict. Open: switch
selfsupporting.py to chimney.vortex; method 1 regression against Rakočević & Popović 2018; whether
chimney.vortex goes to a wind-actions package in Egidiusz/tools (to propose to Jan).

Calibrated vortex reruns (2026-12-11, branch claude/project-thread-6uj88t = C7 + C3 + validation branches, LOG):
run list agreed by Jan. `chimney.vortex.calibration_factor` (D56 agreed it as the standard method with A and B; withdrawn by D58, 2026-12-12: verdicts are code-literal, the three are sensitivity variants only): characteristic bias of approach 2
by Scruton band (EN 1990 D.7.2, 5 %): credit 1.285 only for Sc 1.5-2.5; none for Sc 2.5-20, where lambda_k is 0.70 and
0.24 (approach 2 under-predicts 3 of 8 measured chimneys with Sc >= 5). `scripts/selfsupporting.py --variants` reports
code / cal / cal+A (Rayleigh where kp > 2) / cal+A+B (directions x 0.7) / char95 (warning), each without and with the
rib factor 3; `scripts/vortex_reruns.py` writes `docs/vortex-reruns.md`. Verdicts: C3 strakes or damper still needed
(light lining Miner 142 / 4.1 at best); C5 not acceptable (calibration /1.285 only; anchors under 1.4 V 3.15 / 1.02);
C6 passes with ribs, without ribs only unpreloaded bolts fail (nominal) or mode 2 fails (corroded, buckling 1.69);
C7 passes with ribs (0.72), fails without (buckling 2.15). Open: the
char95 warning for Sc 5-20 (C6c and C7 rib passes not secured at the 95 % level); C5 anchors with both rings under V.

Merge note (2026-12-12): claude/project-thread-w2dkg4 (Annex G comparison, D57, which refers to D58) extends
`vortex_variants` in scripts/selfsupporting.py with G2026 variants (vlist tuples carry N and kp) and adds rows to
docs/vortex-reruns.md. Merging it with claude/project-thread-6uj88t (D58 wording in the same function) will need a
hand merge there.

DMSM added 2026-12-12 (`chimney.vortex.dmsm`, reproduces Lupi's table 3; LOG): Iv 0 gives 1.77 x the measured
amplitude on average (2.10 for Sc < 5, 4 of 23 below), Iv 0.15 gives 0.97 (9 of 23 below). Not applied to C3-C7.
