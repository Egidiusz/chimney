# Log

Newest first. One entry per session or run: date, what was done, what it gave, where it is written up.


## 2026-12-12 Consolidation of every case branch onto main (Jan agreed the plan; no runs)

- Base: claude/project-thread-jqhrnu (C7; already held main, C2, C3, C6 with the RN-13-089 review, the D56/D58
  reruns). Merged on top: w2dkg4 (Annex G, D57), rjug0r (C5 note LOG), 1qzr2j (DMSM), qjqgsx (C5 original note),
  4codg2 (C4), u1xlq7 (conservatism review), cm6swf (75 m review). Every claude/project-thread-* branch is now
  contained in main.
- Code conflicts resolved by keeping both sides: `vortex_variants` in scripts/selfsupporting.py (Annex G variants
  with the D58 label), `chimney.vortex` and tests/test_vortex.py (DMSM next to the calibration and Annex G code).
- D21 clash: C1 keeps D21, C2's material is D60 (mapping in DECISIONS.md; cases/C2.toml and PLAN updated). D56-D58
  moved to their own "All cases" section. PLAN: C4 renumbered section 12 (C3 also used 9), sections in order.
- LOG sorted newest first by date (main had appended its entries oldest first; no text changed). CASES: one status
  table, C6 added, sections in order. HANDOVER rewritten for the merged state. README notes DMSM as not calibrated.
- pytest: 38 passed, 1 skipped (Code_Aster not installed in this container). Tracked files checked: no drawings,
  PDFs, spreadsheets or run output; the only data file is validation/vortex_fullscale.csv (published values).

## 2026-12-12 C5 calculation note (vortex, code-literal)

Jan asked for a short step-by-step note with the Eurocode equations showing that C5 is unsafe. Written as the Claude
Doc "C5 stack: vortex-induced vibration calculation note" (not in git; no client names). No new run: the numbers are
the C5-S1 code rows (D58), reproduced with `selfsupporting.py cases/C5.toml --no-variants` (unchanged) and checked
by hand in scratch Python: F.3 frequency 0.96 Hz (model 1.009); upper-third me 406 kg/m (F.14 424); approach 2
c1 0.0574, c2 6.83e-5, sigma_y 685 mm, kp 1.42, y_max 974 mm; N 8.4e7; vortex base moment amplitude 10 565 kNm
(model, from the anchor range) against 9 580 by hand with phi = (z/h)^2; buckling at +3.2 m 429 / 158 = 2.72;
anchors 591 / 145 kN = 4.07; Miner cone-top weld 1.8e5 (25 mm amplitude for D = 1), base weld 5.7e3 (79 mm),
anchors 2.3e6 (11 mm). The note states that 20+ years of service shows the code amplitude is conservative here
(lock-in at the code amplitude would end the cone-top weld in minutes) and recommends inspection, measured
frequency and damping, and strakes or a damper if the recalculation still fails.

## 2026-12-12, Annex G (EN 1991-1-4:2026) validation and C3-C7 reruns (agreed by Jan)

- `chimney.vortex.annex_g_2026` (G.5.5.2, figure G.5 St(Re), table G.4, le = int(phi^2)) and `iu_annex_g` (our
  reading of G.5.4: Iu = 0 below vcrit 10 m/s, site Iu above 15 m/s); two hand calculations in tests/test_vortex.py.
  29 tests pass.
- Validation (scripts/validate_annex_g.py, validation/vortex_annex_g_results.md), 23 chimneys: with the G.5.4
  reading geo. mean bias 3.06, 1 under-predicted (ANB approach 2: 2.43, 4); with Iu 0.15 throughout 1.85, 5 under,
  0.61 at Sc 5-20.
- Reruns (scripts/vortex_reruns.py, variants G2026, G2026+A+B, G2026 site Iu in docs/vortex-reruns.md; code rows
  unchanged): C5 fails under both; C7 passes without ribs under Annex G (buckling 0.74, vcrit 26.6 m/s);
  C3 light and C6 (vcrit 5-10 m/s) fail even with ribs if Iu = 0 below 10 m/s, and are no worse than D56 with the
  site Iu. Write-up: docs/EN1991-1-4-2026-annexG.md. Jan: stay with the first generation (D57); D1 unchanged; D56 withdrawn by D58 (other thread).

## 2026-12-12, second-generation EN 1991-1-4 (desk study, no run)

- EN 1991-1-4:2026 is published by CEN (formal vote ended 10 Dec 2025; national versions such as SS-EN
  1991-1-4:2026 approved 25 Mar 2026). EN 1991-1-4:2005 is to be withdrawn by 30 Mar 2028 at the latest.
  An amendment prA1:2026 was at enquiry from 16 Aug to 15 Oct 2026, and it covers the across-wind annex.
- Vortex shedding has moved to informative Annex G (across-wind dynamic and aeroelastic response of slender
  structures). The 2024 draft called it Annex H. Its symbol list still has Sc, Ka, aerodynamic damping,
  y_max at v_crit, the number of vortex cycles N and the ovalling frequency.
- Annex G then read from NEN-EN 1991-1-4:2026 in NEN Connect on Jan's screen (G.1-G.5.8, E.10, table H.4).
  Comparison in docs/EN1991-1-4-2026-annexG.md. One spectral method (approach 2 form); St 0.20 to 0.25
  (was 0.18); Cc halved; h replaced by l_e (equivalent to the ANB gamma_c); Iu tied to vcrit (low
  turbulence below ~10 m/s); N, kp, Ka(Iu), aL, damping unchanged; no credit for devices.
  Inferred: amplitude about 0.4 x ANB at high Sc, little change in lock-in. No run; the Belgian
  NBN 2026 version and ANB were not found, so D1 stands. prA1 not read.

## 2026-12-12 D58: back to code-literal vortex verdicts (supersedes D56)

Jan: stay with first-generation EN 1991-1-4:2005 + ANB (D57, branch claude/project-thread-w2dkg4) and take the
calibration out as well. Verdicts are approach 2 as written; calibration, Rayleigh and direction factor are reported
sensitivity variants (selfsupporting.py prints them, labelled; `--no-variants` leaves them out). No rerun needed: the
code rows of 2026-12-11 are the verdicts. Against what Jan was told on 2026-12-11, no verdict changes (C3 strakes
or damper; C5 not acceptable; C6 passes with ribs, without them nominal unpreloaded bolts 50.8 and corroded fails;
C7 passes with ribs 0.72, fails without 2.15). Numbers that change back to code: no-rib fatigue C3 1.7e3 (was 142
best), C6c 20.6 (3.3), C7 2.2 (0.23, so C7 without ribs also fails in fatigue); C5 with ribs amplitude 1.61,
buckling 0.92, anchors 1.33 (calibrated 1.25, 0.72, 1.02); C3 heavy lining with ribs 11.6 (0.10).

## 2026-12-12 D56: calibration and fatigue relaxations agreed

Jan agreed the calibrated amplitude and fatigue variants A and B as the standard method (D56). selfsupporting.py
now reports the variants by default (`--no-variants` for the code rows only). No rerun needed: the verdicts of
2026-12-11 below stand.

## 2026-12-12 DMSM (Lupi, Niemann & Hoeffer 2017) added to the vortex validation (Jan asked to try it)

- `chimney.vortex.dmsm`: eq. (18) with (11) and (17), solved for sigma_y. Reconstructed from the paper (pages
  358-362 rendered) and checked against its table 3: 88 of 108 values digit for digit, 101 within 0.001, the
  rest (chimneys 9 and 19, Re 2.6-2.8e5) within 0.002. What table 3 needs, beyond the printed equations: B = 0.1
  + Iv on C, Kv = 1 - 3 Iv on Ka, sigma_cL linear in Re between 1e5 and 5e5, lock-in 1.25^2 for Sc <= 10, and
  kp = sqrt 2 (the paper names eq. (13), which does not reproduce the table). Mn = me h / 5 equals Lupi's M1.
  Tests: five chimneys of table 3 at four Iv each.
- Validation table regenerated (validation/vortex_fullscale_results.md). Predicted / measured, 23 measured
  chimneys, geometric mean (range): DMSM Iv 0 1.77 (0.43-11.55), 4 below 1 (5 TNO mod, 15 column, 19
  Recklinghausen, 27 Varberg); Iv 0.15 0.97 (0.20-6.12), 9 below 1. For Sc < 5: 2.10 (Iv 0) and 1.30 (Iv 0.15),
  against 3.76 and 3.31 for approach 2 with the ANB changes.
- Reading: at equal Iv the DMSM roughly halves the approach 2 over-prediction at low Scruton. With Iv 0 it is
  still conservative for 19 of 23; at Iv 0.15 it is not a design method (unsafe for 9). Not in EN 1991-1-4 or
  the ANB; any use for C3-C7 is a decision for Jan.

## 2026-12-12: C7-R4a and R4b (agreed by Jan)

R4a (`scripts/c7_frame.py`, runs/C7-R4a.json): guide levels B-B / C-C (TOP taken the same) as a plane frame in the
horizontal plane: legs at 2500 c/c hold the corners; perimeter UPN 140, inner members at y 1400 and x 1300; pipe axis
(1900, 1900); guides on the members at x 1300 (west) and x 2500 (east), three bolt nodes each. UPN taken flat (the two
bolt rows 60 apart fit the 140 web, not a 60 flange: inferred, to confirm). Stiffness kx east / west, ky (N/mm):
flat, pinned joints 13 733 / 17 806 / 30 850; flat, rigid 43 255 / 54 558 / 90 404; web vertical, pinned 1 435 /
1 867 / 3 241; web vertical, rigid 4 598 / 5 869 / 9 775. Hand check of the weak, pinned east case: simply supported
2500 span with the load at 1900 gives 760 N/mm without the support of the y 1400 member, so 1435 is plausible. Not
calibrated. Case: k_link_x 13 700, k_link_y 30 900 (beam.py links per direction).
R3 rerun with them (runs/C7-R4a-R3.json): modes 2.65 / 7.06 / 10.94 Hz; free end vcrit 23.9 m/s, y 51 / 17 mm,
buckling at the top guide 1.00 / 0.34, girth weld 23.99 Miner 0.19 / 0.007 (no ribs / ribs /3). Web-vertical variant
(1.4 / 3.2 kN/mm): modes 2.47 / 4.86 / 8.04 Hz; the free end locks in at 16.5 m/s with 1.1e7 cycles: flange A bolts
Miner 12 and shell 11 without ribs, 0.15 with ribs; buckling at most 0.59.

R4b (`scripts/c7_vortex_th.py`, after vortex_th.py; runs/C7-R4b-*.json): pipe and tower modal basis to 150 Hz, guides
as gap springs (R4a stiffness) with diametral play 0.4, 2 and 4 mm, friction 0.3, no rib credit, 60 s per speed,
6-28 m/s by 1 and 7.5-10.5 by 0.1, lift fully correlated over the pipe or over 6 b below the top.
- Full correlation, play 0.4 (practically closed): the sway mode locks in over about 8.9-9.1 m/s, top up to 173 mm
  at one speed step, guide 3 force range up to 120 kN, girth weld 23.99 range up to 109 MPa: Miner 83 (girth weld
  11.99: 4.4). Play 2 and 4 mm: the drag holds the pipe on one face, no impacts, no lock-in: ranges at most 16 MPa,
  Miner 0. Free-end mode (22-28 m/s): no lock-in in any run.
- 6 b correlation: no lock-in at any play; ranges at most 6 MPa, Miner 0.
- Method 2 (the D58 verdict) gives 14 mm for the sway mode. The time history is a sensitivity (not calibrated): the
  lock-in at 9 m/s needs full correlation over 30 m and a closed guide.

2026-12-12: Jan confirms the guide-frame UPN 140 lie flat: R4a base values (13.7 / 30.9 kN/mm) stand; the web-vertical
variant is dropped. C7 verdict (D58, method 2): buckling at the top guide 1.00 without and 0.34 with the ANB rib factor 3.

2026-12-12: C7 closed by Jan ("leave it there"). Verdict: acceptable as built with the ANB rib credit (buckling 0.34,
fatigue 0.007); without it at the limit (1.00). Damping above 0.012 (bolted tower) discussed, not computed.

2026-12-12: C7 top mass corrected to 54.3 kg, the top flange pos 34 only (Jan: the detail G items are for erection only).
R4a rerun (runs/C7-R4a-top54.json): free end 7.28 Hz, vcrit 24.6 m/s, y 63 / 21 mm, buckling at the top guide 1.18 /
0.40, girth weld Miner 0.31 / 0.011 (no ribs / ribs /3). Verdict unchanged: acceptable with the rib credit only.

## 2026-12-12: C7-R3, tower flexibility (Jan: "Yes" to the rerun with the tower stiffness)

Base: this branch fast-forwarded to claude/project-thread-6uj88t (D58 code-literal vortex verdict). New: M0 takes an
optional [tower] (beam.py `_append_tower`, tests/test_tower.py: rigid-tower limit and closed-form cantilever pass);
selfsupporting.py bounds a vortex loop only by guides the mode barely moves (|phi| < 0.1) and takes [vortex] modes
(C7: 3). C2, C5, C6 outputs identical before and after; 29 tests pass. Tower per D59 (EI 4.70e15 N mm2, GAs 1.74e8 N,
0.210 kg/mm; top flexibility 1.12 mm/kN, of which shear 0.14).

Results (`scripts/selfsupporting.py cases/C7.toml runs/C7-R3.json`), code-literal, no ribs / ribs /3:
- New mode 1, tower sway with the pipe: 2.71 Hz, vcrit 9.2 m/s, N 3.0e8; Sc 10.7 (the tower mass counts in me):
  pipe top 13 / 4 mm, pipe stresses below the cut-off, guide forces 1.4V 6 / 2 kN at the top guide.
- Mode 2, free end: 8.27 Hz (8.79 rigid), vcrit 28.0 m/s, N 1e4, Sc 9.3: y 52 / 17 mm; buckling at the top guide
  1.25 / 0.42 (rigid guides 2.15 / 0.72); girth weld at 23.99 m Miner 0.43 / 0.016.
- Mode 3 (12.2 Hz) above 1.25 vm.
Variants (temporary copies): legs 2350 c/c 1.20 / 0.40; bracing half 0.98 / 0.33; links 5 kN/mm: free end 6.49 Hz,
N 8.5e4, buckling 0.83 / 0.28 but girth weld Miner 1.05 / 0.04; links 1 kN/mm: modes 2.45, 4.55, 7.34 Hz, buckling
at most 0.46, flange A bolts Miner 1.31 without ribs (mode 2, 2.3e7 cycles); top 55 kg 1.40 / 0.47; terrain III
1.08 / 0.36; delta_s 0.018 0.86 / 0.29.
Not covered: tower members, guides and anchors in fatigue under the sway mode (3e8 cycles at 9 m/s), guide play.

2026-12-12: guide drawing 37466-032-160 rev 00 read (CASES.md C7): saddle R305 on a 600 x 581 x 8 plate with 6 M16 8.8,
nominal diametral play 0.4 mm plus tolerances and bolt hole slip; local stiffness set by the frame member, not the
guide. Flange A (OD 780) cannot pass the R305 saddle: guide 2 level to confirm. Runs C7-R4a and R4b proposed; nothing run.

2026-12-12: C7 levels corrected: pipe BOS is 310 mm above tower BOS (Jan). Guides at 11.67, 17.65, 23.67 m in pipe
levels; flange A at 17.99 sits 338 mm above guide 2 (clear of the saddle); free end 6.34 m; girth welds 320 mm above
guides 1 and 3; tower modelled from -310 (beam.py z_base, test added); z_ground -310. R3 rerun (runs/C7-R3b): modes
2.68 / 7.89 / 12.45 Hz; free end y 50 / 17 mm, buckling at the top guide 1.19 / 0.40, girth weld Miner 0.32 / 0.012
(no ribs / ribs /3). Rigid guides with the new levels: 8.13 Hz, 80 / 27 mm, buckling 2.04 / 0.68, Miner 1.6 / 0.06.

## 2026-12-11 C3, C5, C6, C7 rerun with the calibrated vortex amplitude (run list agreed by Jan)

Branch claude/project-thread-6uj88t = C7 branch (C5, C6, C7 tooling) + C3 branch + vortex validation branch.
Hand calculations on M0 only, no FEA. Commands: `python scripts/calibrate_vortex.py`, `python scripts/vortex_reruns.py`
(runs selfsupporting.py with `--variants` on C3, C3 heavy lining, C5, C6, C6c, C7). Output
`validation/vortex_calibration.md`, `docs/vortex-reruns.md`; full text in runs/ (not in git). The code-literal rows
reproduce every logged original (C3 183 mm / Miner 1.7e3, C5 974 mm, C6c mode 2 Miner 0.764, C7 buckling 2.15 / 0.72).

- Calibration (proposal, not agreed): bias = approach 2 (ANB, Iv 0.15) / measured peak over the 23 measured
  chimneys, lognormal, characteristic = 5 % lower fractile with Vx unknown (EN 1990 D.7.2), by Scruton band.
  Sc 1.5-2.5 (n 7): mean 2.11, lambda_k 1.285, so the amplitude may be divided by 1.285. Sc 2.5-5 (n 8): mean 4.9 but
  lambda_k 0.70 (Nykobing widens the scatter). Sc 5-20 (n 8): mean 1.37, lambda_k 0.24 (Iv 0: 0.49); three of eight
  under-predicted (RWTH Aachen 2 0.37, distillation column 0.51, Recklinghausen 0.92). Credit only where lambda_k > 1,
  so the calibration changes C5 (Sc 2.0) and nothing else; C3 (Sc 9.7 / 13.5), C6 (6.8-8.6) and C7 (7.6) sit in the
  band where approach 2 is not reliably conservative. Variant char95 (amplitude / lambda_k, 4.2 x) is reported as a
  warning, not as a verdict.
- Fatigue variants from the conservatism review: A = Rayleigh amplitudes (rms y_max / kp) where kp > 2, B = Miner x
  0.7 (prevailing wind; 0.4 for uniform). A does nothing at lock-in (C5).
- Static checks added per variant: section LS1, buckling LS3, bolt and anchor tension under 1.1 G + 1.4 V (G
  favourable), design lateral support reactions 1.4 V.

Verdicts, no ribs / ANB rib factor 3 (largest utilisation or Miner; original = code row):
- C3 light lining (192 kg/m, delta 0.030): code amplitude 1.02 / 0.34, base Miner 1.7e3 / 63; cal+A+B Miner 142 / 4.1;
  buckling 0.75 / 0.27. Strakes or a damper still needed (with or without a rib-type credit). Heavy lining (450 kg/m):
  code 433 / 11.6, cal+A+B 19 / 0.10: needs strakes unless a device worth factor 3 is fitted.
- C5: cal amplitude 758 mm (3.76 / 1.25 of 0.10 b), buckling 2.12 / 0.72, anchors (36 M30 alone) under 1.4 V 3.15 / 1.02,
  flange C-C bolts 1.64 / 0.54, fatigue cal+A+B 1.2e6 / 4.4e4 (bolts, unpreloaded), shell 6.1e4 / 2.2e3. Unchanged: not
  acceptable as drawn (C5 has no ribs; the /3 column is what ribs to the ANB would give).
- C6 nominal: mode 1 unpreloaded flange bolts 50.8 (code) / 1.6 (A+B) without ribs, 0 with; mode 2 1.13 / 0.09 without,
  0.04 / 0.003 with; shell details at most 0.36; buckling 0.59 / 0.20. Passes with ribs; without ribs only the
  unpreloaded bolts fail (preload them).
- C6 corroded: mode 2 girth weld 9/7 Miner 20.6 (code) / 3.3 (A+B) without ribs, 0.764 / 0.12 with; buckling 1.69 /
  0.57 (A and B do not touch it); mode 1 bolts 73.7 / 4.9 without ribs. Passes with ribs, fails without.
- C7: girth weld at the top guide Miner 2.2 (code) / 0.23 (A+B) without ribs, 0.08 / 0.008 with; buckling at the top
  guide 2.15 / 0.72; amplitude 1.28 / 0.43; design guide 3 force 225 / 75 kN, guide 2 140 / 47 kN. Passes with ribs;
  without ribs buckling and amplitude fail whatever the fatigue variant.
- char95 warning (Sc 5-20, amplitude x 4.2): with ribs C7 buckling 3.0, C6c 2.35, C3 base Miner 4.6e3, C6 nominal 0.81.
  If the transition-band data are taken at face value, the rib-credit passes of C6c and C7 are not secured by
  approach 2 at the 95 % level. Only 8 chimneys, Iv unknown at their sites: rough.

## 2026-12-11 C3: Jan's vortex notebook compared (file not in git)

Jan's own notebook (method 1 and 2, cycles; n1 1.10 Hz from Ansys, me 620 kg/m, delta_s 0.012, b 1.75 m) reproduced
in Python: vcrit 10.69 m/s, Re 1.25e6, Sc 3.887, Ka 0.630, y_max 747 mm, N 1.12e8. The repository formulas with the
same inputs give 746 mm (Iv at h above the base instead of at z_top - L1/2: Ka 0.634) and N 1.16e8 (v0 at h). His c2 uses
b/L1 where E.1.5.3 has b/h (recalled); no effect here because c1 > 0 (Sc < 4 pi Ka) makes c2 negligible. Method 1:
the c_lat elseif repeats "< 0.83" (should be < 1.25); no effect here, vcrit / vm(L1) = 0.31. L1 = 18 m is not iterated
with table E.4: iterated L1 = 11.3 m, y_F 244 mm instead of 316 (method 1 is not applicable under the ANB anyway).
Open input differences: b 1.75 against OD 1.80 (ID 1780 + 2 x 10), wind heights from datum (ground 5.75 m below the
base?) against base at grade, delta_s 0.012 against 0.030 for a lined stack (D29).

## 2026-12-11 C3 strake question (scripts/c3_strakes.py, cases/C3.toml)

Jan: quotation for a new stack like the sketch, not blind; only question whether strakes are needed; shell 10 mm over the
full height, lining 80 mm at "450 kg/m" (read as kg/m3, 192 kg/m; 450 kg/m per metre run as a variant), no strakes
assumed. Ladder 20 kg/m and design life 50 years assumed; base rigid; fatigue at the shell to base plate weld and a girth
weld at 2 m, both category 71. selfsupporting.py run on 8 variants (t 10 / 8.5 corroded, lining kg/m3 / kg/m, delta_s
0.030 / 0.012). Case mass now includes [lining] and [attachments] (case.py).

| t | lining | f1 (Hz) | vcrit (m/s) | Sc (0.030) | y_max 0.030 / 0.012 (mm) | limit | vortex Miner at the base, 0.030 |
|---|---|---|---|---|---|---|---|
| 10 | 192 kg/m | 1.147 | 11.5 | 9.7 | 183 / 768 | 180 | 1.7e3 |
| 8.5 | 192 kg/m | 1.116 | 11.2 | 8.7 | 245 / 791 | 180 | 4.4e3 |
| 10 | 450 kg/m | 0.971 | 9.7 | 13.5 | 106 / 690 | 180 | 433 |
| 8.5 | 450 kg/m | 0.931 | 9.3 | 12.5 | 118 / 710 | 180 | 620 |

Answer: strakes (or a damper) are needed in every variant. The amplitude limit 0.10 b fails except with the heavy
lining at delta 0.030, and vortex fatigue fails everywhere by a factor 400 or more (about 1e8 cycles at vcrit 9-12 m/s;
the range must stay under the cut-off, about 23 MPa with gamma_Mf 1.25, i.e. a tip amplitude of about 20 mm). Strength
and buckling under wind pass (buckling 0.39-0.51); buckling with the vortex inertia load fails at delta 0.012. Ovalling:
vcrit,ov 41 m/s (35 corroded) below 1.25 vm(h) 43.5 m/s, so ovalling has to be looked at (lining stiffness not credited).
Not calibrated: method 2 amplitude near Sc / (4 pi Ka) = 1 is very sensitive to Sc; table F.2 values recalled.

## 2026-12-11 C3 set up (no runs)

Case C3 read from an elevation sketch and Jan's design data (CASES C3). Check list and run list proposed
(PLAN section 9), open choices D28-D35. Branch claude/project-thread-vemunj from claude/project-thread-v7abpw (C2),
because C3 uses the cantilever and Annex B code from C2. Note: D21 has two meanings across branches (main: B-B
support; C2 branch: material).

## 2026-12-11 Vortex approaches 1 and 2 against 28 measured chimneys (validation, agreed by Jan)

- Sources: Lupi, Niemann & Hoeffer, JWEIA 171 (2017), table 1 (27 chimneys: h, d, me, delta_s, Sc, f1, measured
  ymax/d); Galemann & Ruscheweyh, JWEIA 41-44 (1992), table 1 (Aachen test stack, delta 0.012, Sc 2.1, y/d 0.14),
  carried as row 18G beside Lupi's row 18 (delta 0.015, Sc 2.56). Lupi row 16 (Pirna): printed ymax 0.049 m
  contradicts ymax/d 0.28; ymax/d used. All Scruton numbers recompute within 0.3 % (rho 1.25).
- New `src/chimney/vortex.py` (approach_1, approach_2, pure functions, not calibrated), `tests/test_vortex.py`
  (approach 2 reproduces the logged C2 1368 mm and C5 974 mm within 0.5 %), `scripts/validate_vortex.py`,
  `validation/vortex_fullscale.csv`, output `validation/vortex_fullscale_results.md`.
- Assumptions, same for all: cantilever (z/h)^2, K 0.13, gamma_c 2.24, St 0.18, constant d, approach 1 with full
  clat,0, approach 2 with Iv 0 and 0.15 (site turbulence not published).
- Predicted / measured, 23 measured chimneys (by-eye 11-14 and row 18 excluded), geometric mean (range):
  approach 1 1.31 (0.18-6.88), 7 below 1; approach 2 Iv 0 3.55 (0.47-28.95), 1 below 1 (RWTH Aachen 2, Sc 8.6);
  Iv 0.15 2.43 (0.37-24.64), 4 below 1. For Sc < 5 (15 chimneys) approach 2 gives 3.8 (Iv 0) and 3.3 (Iv 0.15).
- Reading: approach 2 with the ANB changes over-predicts low-Scruton steel stacks about 3 to 4 times, the same
  order as the C2 yardstick (method 2 / 3 still 3 to 5 times too high in terrain II). The ANB rib factor 3 does
  not enter here. Approach 1 is close on average but unsafe for a third of the cases, in line with Lupi.
  Nykøbing (Sc 4.4, measured y/d 0.016) is the outlier at 25-29 times.

## 2026-12-11: C7-S1 and C7-R2 (agreed by Jan)

Inputs from Jan: no insulation, terrain II, vb,0 25, 20 C. `scripts/selfsupporting.py` extended for a guided pipe
(amplitude at the largest deflection, h = loop length, gamma_c 1.41 for a loop, checks at the largest moment of each
course, `girth_weld` list, support reactions); C2, C5 and C6 outputs unchanged apart from the added print lines.
`scripts/vortex_free.py` keeps every non-guide support (was SUPPORT_B only). Case: segment from z 0, `girth_weld`
11.99 and 23.99 m, flange bolt circle 725.

C7-R2 (M1, `scripts/compare_modes.py cases/C7.toml runs/C7-R2`): f 8.792 / 13.304 / 25.999 Hz against M0 8.791 /
13.303 / 25.999 (within 0.01 %; MAC 0.95 on the double first mode, as C2).

C7-S1 (`scripts/selfsupporting.py cases/C7.toml runs/C7-S1.json`, M0 with rigid guides at 12, 18, 24 m):
- f1 8.79 Hz, free-end mode above the top guide; vcrit 29.8 m/s < 1.25 vm 38.0: vortex to check. Mode 2 (13.3 Hz)
  vcrit 45 m/s and ovalling (vcrit,ov 75 m/s) need no check.
- Along-wind: section 0.07, buckling 0.09 (both at the top guide), flange bolts 0.002; characteristic guide
  reactions 5.1 / 1.6 / 8.8 kN, base 1.3 kN.
- Vortex method 2 (h 6.0 m, gamma_c 2.24, me 147 kg/m with the top flange and ribs, Sc 7.6, Ka 0.53, kp 2.95,
  N 1e4 from the ANB minimum): y_max 78 mm without rib credit: amplitude 1.28 x 0.1 b, buckling 1.1G+1.4V at the top
  guide 2.15, girth weld at 23.99 m Miner 2.2. With the ANB factor 3: 26 mm (0.43), buckling 0.72, Miner 0.08,
  flange A bolts 0.004. Guide 3 force under the vortex load 54 kN with ribs (161 without), guide 2 33 kN (100).
- Sensitivity (temporary case copies): delta_s 0.018 gives buckling 1.29 without and 0.43 with ribs; 0.024 gives
  1.01 and 0.34. Top mass 55 kg instead of 80: f 9.25 Hz, y_max 114 mm, buckling with ribs 1.06. Without the top and
  rib masses: f 10.9 Hz, Sc 4.9, y_max 227 mm, fails with ribs (2.1). Method 2 sits at Sc / (4 pi Ka) about 1, where
  the amplitude changes fast; the top mass and the damping decide.
- Not covered: guide play (with play at the top guide the free length becomes 12 m, 2.8 Hz, vcrit 9.5 m/s per
  `vortex_free.py`), the guide and lug details, flange A at the middle guide level, the base anchors in detail.

2026-12-11: C7-S1 with terrain III (Jan's question, temporary case copy): 1.25 vm(30 m) 31.0 m/s, Kv lower (Ka 0.38).
Top 80 kg: y_max 59 mm; without rib credit buckling 1.63 (amplitude 0.97, Miner 0.95); with ribs 0.55. Top 55 kg:
vcrit 31.3 m/s just above 1.25 vm, so E.1.2 (2) asks no vortex check (margin 1 %).

## 2026-12-11: C7 read (drawings 37466-700-001 rev D, 37466-032-002 rev 02)

Jan sent the two drawings without text; taken as "does this look acceptable". Read the pipe and tower drawings:
Ø609.6 x 6.35 TP304L pipe, 30.0 m, standing on its base in a 24 m lattice tower with guides at about 12, 18 and
24 m, free end 6.03 m with ANB-type ribs over the top 3 m, flanges DN600 PN10 at about 6 and 18 m. Same family as
C1, not self-supporting. Case file `cases/C7.toml` (loads with `chimney.case.load`), CASES.md entry, PLAN section 11
(checks K1-K8, runs C7-S1 to R4), assumptions D48-D55 proposed. Nothing run: waiting for Jan's agreement to S1 and R2
(working rule). Branch claude/project-thread-jqhrnu, built on the C6 branch (claude/project-thread-jt8fwx).

2026-12-11 (later): Jan gave the C7 inputs: no insulation, terrain II, vb,0 25 m/s, room temperature for now.
D49 and D51 recorded as his; D50 (delta_s 0.012) follows from no insulation. Still nothing run.

## 2026-12-11 C6-R1 to R3: mode 1 and mode 2 of the RN-13-089-001 stack (Jan agreed the list)

`python scripts/selfsupporting.py cases/C6.toml runs/C6-R2.json` (and `cases/C6c.toml`, corroded). selfsupporting.py:
M42 and grade 4.6 added; case key [vortex] b overrides the top diameter as reference width (1020 here, as the note).
- R1 (M0): mass 26.3 t (note's mass table 26.0 t); f1 0.968, f2 4.391 Hz against the note's 0.948 and 4.313 (+2 %).
  Corroded: 21.8 t, 0.947 / 4.234 Hz.
- Method 2 (ANB), h = stack height (the note used 12.3 m), eps0 0.15, gamma_Mf 1.25, 30 years:
  nominal: mode 1 35 mm (N 9.6e7), mode 2 51 mm at vcrit 24.9 m/s (N 1.9e4);
  corroded: mode 1 51 mm (N 9.2e7), mode 2 131 mm at 24.0 m/s (N 4.4e4; Sc 7.1, kp 2.54).
- With the rib factor 3: every shell and anchor detail passes in both states; largest is mode 2, corroded, girth
  weld 9/7 at 28.1 m (category 71, SCF 1.35): range 186 MPa, Miner 0.76; flange bolts (not preloaded, no prying)
  0.67; buckling under 1.1 G + 1.4 vortex 0.57. Mode 1 below the cut-off everywhere (bolts 13.6 MPa nominal).
- Without rib credit: nominal passes the shell (mode 2 girth weld 0.36, buckling 0.59) but not the unpreloaded flange
  bolts (mode 1 Miner 51, mode 2 1.13); corroded fails (mode 2 buckling 1.69, girth weld Miner 21; mode 1 girth weld 7).
- Sensitivities not run: eps0 0.3 (the note's value) doubles N, so the corroded mode-2 Miner with ribs becomes about
  1.5; detail category 56 instead of 71 for the girth welds; the bolt lever factor 2.46 of the note (bolts need
  preload in any case). Not calibrated: method 2 amplitude, rib credit for mode 2, recalled categories, levels +-0.5 m.

## 2026-12-11 Review of calculation note RN-13-089-001 rev 0 (external note, 2013; no case run)

Jan asked whether the note is OK. Self-supporting flare stack, 42.4 m on a 2.15 m plinth, cone D3436 at the base,
D1530 to about 16 m, D1030/1020 above, D920 tip, S235JR 15/12/10 mm with 3 mm corrosion allowance, bolted flange at
+22580 (28 M30 8.8, flange 35 mm), 36 M42 4.6 anchors on D3800, vertical ribs on part of the upper shell; drawing
TC29286AA. Not the C5 stack (RF 19344 AA). Spot checks in scratch Python from the note's own inputs, not with the
case tooling. Full review in the project's Claude Doc "Review of RN-13-089-001 rev 0".

- Verdict: not OK as it stands. Vortex fatigue passes only through the ANB E.1.6 rib factor 3 (66 -> 22 mm, range
  12 MPa against the category 56 cut-off 22.6); without it range 36 MPa, Miner about 19 (gamma_Mf 1.0) to 48 (1.25)
  at N 1.9e8, more with a cone-junction SCF. C2 lesson applies (factor 3 not reliable). Rib zone 27.9-38.9 m per the
  wind table, so the top 3.5 m has no ribs.
- Mode 2 (4.313 Hz, vcrit 24.4 m/s < 1.25 vm 42) not investigated; method 2 (ANB) 48 mm (h 44.5) to 90 mm (h 12.3),
  N about 4e4.
- Flange bolts: fatigue with the amplitude and without the ULS lever factor 2.46; with both, 93 MPa against 20.2
  (preload not stated). Flange plate ULS on the net width at the bolt line: 6.94 against 8.12 kNm (1.17).
- Method 2 inputs reproduce (Ka = Ka,max Kv, Cc x 2.24 correctly applied); h = 12.30 m and N 7.0e8 (1.86e8 from its
  own inputs) are conservative. Annex B: printed R2 0.235 is a typo; cs cd 1.201 matches R2 1.076. Without delta_a
  (figure D.3 ANB) cs cd 1.60. gamma_Mf 1.0 used; cf 0.57 implies psi_lambda about 0.7, not stated.
- Revised after discussion (Jan, 2026-12-11): C2 is a strong indication that method 2 / 3 (ANB rib factor) is
  conservative as a procedure (it predicted 0.2-0.6 yr for a stack that stood 24 yr), whether the ribs did more than 3
  or method 2 overestimates. Rib-credit finding downgraded to moderate, open only on the ANB rib geometry up to the
  tip. Caveats: one case; terrain IV would have matched 3 with no margin; crack location unconfirmed.

## 2026-12-11 C5: original calculation note (rev 0, 2002-12-17) compared with S1

Jan: the stack is existing (built about 2003). Note: old Belgian wind code NBN B 03-002, allowable stresses.
Its inputs: S235, E 206 800; corrosion allowance 2 mm, one corroded thickness 6 mm for the whole beam; 1 t added mass;
wind zone 3, vm(top) 28-29 m/s; delta_s 0.02 (S1: 0.012); St 0.2; f1 0.932 Hz (ESA-Prima beam; S1 1.009 with
8/10/15 mm uncorroded). Along-wind base moment 1607 kNm (S1: 2216 characteristic). Vortex: vcrit 9.32 m/s,
Sc 2.41, a linear resonance formula (lateral coefficient 0.06, no lock-in limit) gives 171 mm at the top
(S1 method 2: 974 mm); base moment 1503 kNm, N 1.4e8. Fatigue: the vortex moment is checked against an
"admissible fatigue stress" of 66.8 MPa (0.5 x 133.5), which sizes the courses (minimum 9.5 mm at the base, 5.8 mm at
+17 m). Ovalling: NBN rule n_ov = 2530 e / d^2, rings 80 x 10 at most 11 m apart for 8 mm; the drawing has rings or
flanges every 7.0-10.0 m (80 x 8). Anchors: the old 24 M36 alone did not pass ("voldoet niet meer"), hence the 36 new
M30 chemical anchors (supplier data in the note); base chair by the AD-Merkblatt S3/1 method.

The note's verdict differs from S1 on two counts: (1) the vortex amplitude (171 mm against 974 mm by method 2; method 1
of EN 1991-1-4 would give about 480 mm, not run); (2) fatigue: 66.8 MPa for 1.4e8 cycles is far above EN 1993-1-9,
where the range must stay below about 24 MPa at 8e7 cycles for category 71 with gamma_Mf 1.25. Even with the note's
171 mm, S1's fatigue Miner (one plane, gamma_Mf 1.25) is 31 at the base butt weld, 150 at the C-C gusset ends, 230
at the 10/8 step, 200 at the chair ring toe (C2-R4 SCF 2.4) and 1000 at the cone junction 15/10. So the stack fails
EN 1993-1-9 on either amplitude. Correction to S1: the ovalling check ignored the rings; with rings or flanges every
7-10 m the F.5 criterion is not decisive (open). After about 23 years in service, the condition of the stack is the
best evidence: inspection proposed (C2 failed after 24 years at the base chair top-ring toe).

## 2026-12-11 C5-S1: screening of the 48 m stack RF 19344 AA

`python scripts/selfsupporting.py cases/C5.toml runs/C5-S1.json` (and `--no-delta-a`). M0 23.3 t; bending modes
1.009, 5.67, 14.7 Hz. Wind (D42): qp(top) 1452 Pa, cf0 0.71, delta_a 0.066, cs cd 1.03 (1.48 without delta_a); base
moment W 2216 kNm (3183). Along-wind ULS: section 0.38 (0.54), meridional buckling 0.57 (0.81) at the 10 mm course
above the cone (+3.2 m, chi 0.74); deflection 0.19; flange bolts C-C 0.37 (0.54), B-B 0.15. Anchors: 36 M30 S235
alone 0.82 (1.20 without delta_a); with the 24 existing M36 on a rigid plate, M30 73 kN (106) against 145 kN, so
0.50 (0.73); concrete not checked. Gust fatigue: anchors 0.14 (0.42).

Vortex, method 2 (D47): vcrit 11.3 m/s (mode 2 63.5 m/s, out of range), Re 1.5e6, me 424 kg/m, Sc 2.0, Ka 0.56,
y_max 974 mm = 4.8 x the 0.10 b limit (202 mm). N 8.4e7 in 50 years (terrain II; 9e6 in IV). Buckling under
1.1 G + 1.4 vortex inertia 2.7. Fatigue Miner (nominal, one plane): flange C-C bolts 3.6e6 (unpreloaded), anchors
2.3e6, girth weld 15/10 at the cone top 1.8e5 (SCF 1.53), 10/8 4.3e4, C-C gusset ends 2.7e4, base chair 5.6e3-1.1e4.
Amplitude at which Miner = 1 (constant range, gamma_Mf 1.25): about 25 mm (cone junction), 40-60 mm (chair ring toe
with the C2-R4 SCF 1.6-2.4), 80 mm (base butt weld nominal): 12 to 40 times below y_max. Method 2 amplitude against
delta_s: 0.05 -> 290 mm, 0.10 -> 143 mm, 0.15 -> 106 mm (the turbulence term keeps a floor), so damping alone
needs to reach well above delta 0.15 or be combined with strakes. Ovalling: vcrit,ov 29.4 m/s for the 8 mm shell
(F.5, unstiffened) against 1.25 vm 42.4: fails; rings 80 x 8 at 16 m spacing do not count.
Verdict: not acceptable as drawn. Not calibrated: method 2 amplitude (C2 suggests it is of the right order), the
fatigue categories (recalled), the step SCF.

## 2026-12-11 C2 back-calculation of the rib reduction from the 24-year life (Jan: collapse after about 24 years)

Ring upper toe hot spot (R4), mean values (gamma_Mf 1.0, S-N 1.4 x category 90), method 2 amplitude and E.10 cycles
per terrain category (vb0 26, z_top 60 m above the terrain). Reduction factor on the no-credit amplitude that gives
Miner 1 in 24 years, anchors-only / bedded bound (top amplitude in brackets):
0: 19 / 13 (73 / 109 mm); I: 18 / 12; II: 15 / 10 (90 / 135 mm); III: 8 / 5 (167 / 250 mm); IV: 3 / 2 (441 / 660 mm).
The method 2 amplitude hardly changes with terrain (lock-in at Sc 1.1, 1309-1387 mm); the cycle count does
(N50 3.3e7 in 0, 1.1e7 in II, 9e4 in IV) through vcrit / v0 in (E.10). The ANB factor 3 is reproduced only in
terrain IV; in II the ribs would have had to reduce the amplitude about 10 to 15 times. Several assumptions sit on
this (mean S-N, gusset layout, E.10 counting, method 2 not calibrated), so it is an indication, not a calibration.

Wind direction (Jan's question): the figures above put every vortex cycle in one plane through the hot spot. With
the oscillation plane spread over directions, the stress at a point scales with |cos| of the angle (a gusset sits
every 3.2 deg, so the hot spot follows any direction). Required rib reduction for 24 years, anchors / bedded:
II: one direction 15 / 10, prevailing (half the cycles within +-30 deg) 13 / 9, uniform 11 / 7.5;
III: 8 / 5.4, 6.9 / 4.6, 6.0 / 4.0. The R3/R4 design Miner sums are likewise for one direction (conservative).

## 2026-12-11 C2 failure mode (Jan)

The stack collapsed; the fatigue crack was not found beforehand. Jan believes it ran in the shell at the upper
toe of the top-ring weld of the base chair (to be confirmed), which is the hot spot R4 finds. Best-estimate life
from R4 (gamma_Mf 1.0, mean S-N taken as 1.4 x characteristic stress, N per E.10): rib factor 3: 0.2-0.6 yr;
5: 0.8-2.8 yr; 10: 6.7-23 yr (anchors-only / bedded). The time from erection to collapse, if known, calibrates the
effective rib reduction.

## 2026-12-11 C2-R4: base chair shell model M3 (src/chimney/chair.py, aster_chair.py, scripts/chair_fatigue.py)

Jan agreed the run (failure was at the stack-to-base-plate connection). Model from the case file ([chair], [base]):
bottom course 15 mm from the base plate mid-plane to z 2.0 m, base plate 35, top ring 30 (mid-plane z 200 above
the plate top), 112 gussets 15 mm equally spaced (assumed, D26), DKT, 26.2k nodes, 448 columns. Unit M (1000 kNm)
and V (100 kN) at the top through LIAISON_SOLIDE; two plate support bounds: ANCHORS (vertical hold at 56 anchor
patches only) and BEDDED (whole plate held vertically). Run 21 s. Hot spot IIW type a (1.67 s(0.4t) - 0.67 s(1.0t)),
meridional surface stress; toes taken at the plate and ring faces (weld legs ignored).

Hot-spot range as a multiple of the nominal range at the base (vortex): shell to base plate 0.29 (ANCHORS) / 0.57
(BEDDED); top ring lower toe 0.85 / 0.93; top ring upper toe 2.44 / 1.63, peaking at the gusset positions. The chair
carries the moment into the ring and gussets, so the weld at the base plate itself is shielded; the hot spot is the
shell at the upper toe of the top ring fillet weld, over the gussets.

Miner, vortex with ribs / 3 (N 1.1e7, gamma_Mf 1.25, hot-spot categories recalled: 90 fillet toe, 100 T toe):
ring upper toe 1485 (ANCHORS) / 442 (BEDDED), ring lower toe 63 / 82, shell to base plate 1.6 / 14. Against the
girth weld 15/12 on nominal stress (730), the chair top governs in the ANCHORS bound and comes close in the BEDDED
bound. No rib credit: ring upper toe 4.0e4 / 1.2e4. Not calibrated: no reference, gusset layout assumed, toe position
without weld legs, categories recalled.

## 2026-12-11 C2 failure location against the tool's fatigue ranking

Jan: the stack failed by fatigue at the shell-to-bottom-flange (base) weld. R3 rerun with two base details added
(shell to base plate, full-penetration T, 71; top ring 30 to shell, fillet toe, 71). Ranking of the shell details,
vortex with the rib factor 3, Miner (beam nominal stresses): girth weld 15/12 at 2.9 m 730 (SCF 1.31), 12/10 525,
10/8 442, base chair gusset end 417, flange 1-2 gusset ends 348/329, shell to base plate 208, top ring toe 204.
So the base fails by a wide margin but is not ranked first: the beam model gives only nominal stresses at the base,
while the real hot spot (plate and ring bending, gusset ends, weld root) needs the M3 chair model; and the girth-weld
category and SCF are on the conservative side (recalled, visual-only welds). Bolts left out of the ranking: their
result depends on preload, which is unknown.

## 2026-12-11 C2 blind verdict confirmed (Jan)

The blind verdict of R3 (failure, governed by vortex shedding: method 2 amplitude above the 0.10 b limit and
vortex fatigue at the girth welds, with or without the ANB E.1.6 rib factor 3) matches the known outcome of
the existing stack (Jan: "The verdict should be failure yes"). Recorded as a first validation of the tool at
the level of the verdict; Jan did not say which mechanism failed in reality, so the governing check itself is
not yet validated.

## 2026-12-11 Figure D.3 ANB reproduced (hand, wind.structural_factor)

Terrain II, vb 26 m/s, points read off the curves at h = 100 m and b = 10 m. Annex B procedure 1, zs = 0.6 h,
n1 = 1000 b / h^2 (F.3, eps1 1000, Ws/Wt 1), delta = 0.012:

| chart | b (m) | h (m) | n1 (Hz) | delta 0.012 | + delta_a (b/t 200) | + delta_a (b/t 400) |
|---|---|---|---|---|---|---|
| 2.00 | 2.85 | 100 | 0.285 | 2.018 | 0.986 | 0.922 |
| 1.60 | 4.54 | 100 | 0.454 | 1.603 | 1.016 | 0.949 |
| 1.30 | 6.91 | 100 | 0.691 | 1.300 | 1.013 | 0.957 |
| 1.10 | 10.0 | 100 | 1.000 | 1.101 | 0.983 | 0.946 |
| 1.00 | 10.0 | 77.8 | 1.652 | 1.007 | 0.957 | 0.936 |
| 0.95 | 10.0 | 58.6 | 2.912 | 0.953 | 0.937 | 0.928 |

(all 11 points within 0.01 without delta_a; delta_a by F.18 with cf 1.0 and a steel shell of b/t 200 or 400.)
This also validates wind.structural_factor against the chart for these points.

## 2026-12-11 C2-R1, R2, R3 (Jan agreed the list; rib credit open, D23)

Case file `cases/C2.toml` (28 courses, flanges, ribs as point masses; base taken rigid). M0 mass 30.1 t above the
base (drawing 31.7 t with the base chair).

- R1 (M0, `scripts/modes.py`, runs/C2-R1.json): f1 = 1.146 Hz, f2 = 5.451 Hz, f3 = 13.83 Hz (bending, x = y).
- R2 (M1, `scripts/compare_modes.py`, runs/C2-R2-compare.json): M1 now takes one CERCLE section per segment. f1
  1.14605 vs 1.14604 (1e-5), f2 within 2e-4, f3 within 1.3e-3. Code_Aster's VERI_MODE error norm on the double
  first mode varies from run to run (2e-5 to 2e-4; QZ worse), so the case file sets `[aster] veri_mode_seuil = 1e-3`.
  Higher modes (above 25 Hz) differ up to 4.5 % and MAC of the x/y pairs is low (arbitrary orientation of the
  double modes); not used. C1 tests pass unchanged.
- R3 (`scripts/selfsupporting.py`, runs/C2-R3.txt/.json; sensitivity runs/C2-R3-nodelta_a.*): qp(60 m) 1524 Pa,
  Re 8.6e6, cf0 0.713 (k 0.05 mm), cf 1.4 in the rib zone, me 384 kg/m, delta_a 0.087, cs cd 0.973.
  Characteristic base moment 6122 kNm, top deflection 353 mm (h/50: 0.32).
  - Section LS1 0.63, meridional buckling 0.88 (z 2.92 m, t 12, chi 0.79). Without delta_a: cs cd 1.33, LS1 0.85,
    buckling 1.19.
  - Bolt tension (no prying, no preload, grades assumed): flanges 0.28, 0.23, 0.07; anchors 0.24 (0.38 / 0.33
    without delta_a).
  - Vortex mode 1, method 2: vcrit 16.6 m/s, Sc 1.08, Ka 0.577, y_max 1368 mm = 0.52 b (limit 0.10 b: 5.2);
    with the rib factor 3: 456 mm (1.75). Mode 2 vcrit 79 m/s, not investigated.
  - 1.1 G + 1.4 vortex inertia: buckling 3.25 (no credit), 1.10 (ribs / 3).
  - Fatigue, vortex (N = 1.1e7 at y_max, E.10): girth welds at the thickness steps (71, SCF 1.26-1.31) Miner 2e4
    (no credit), 730 (ribs / 3); passing needs about 24 times less than the no-credit amplitude (56 mm at the top).
    Bolts not preloaded fail further. Gust fatigue (B.3): at most 0.05 (0.13 without delta_a).
  - Ovalling criterion: 5 mm courses n0 1.90 Hz, vcrit,ov 13.8 m/s < 1.25 vm 43.8: ovalling has to be checked; not
    done yet.
- Not done: ovalling stresses and rings (K11), flange plate and prying (K8), base chair plates (K9), thickness steps
  as shell junctions (K6). Not calibrated: method 2 amplitude, detail categories (recalled), B.3 spectrum (recalled).

## 2026-12-11 C2 read in (no runs)

Layout BR 16174 AA rev 4 read (rendered at 150 dpi, no text layer). Shell weights per part from the read
thicknesses agree with the drawing weights once flanges, base and ribs are added. Case in `docs/CASES.md`,
proposal in `docs/PLAN.md` section 8, open choices D21-D27. Blind check: expected verdict not asked.

## 2026-12-11 C4 read in (no runs; screening only)

Data sheet C2RO-FEL3-255-DS-034 rev 2 read (`docs/CASES.md`, `cases/C4.toml`); check list, run list (`docs/PLAN.md`
section 9) and D36-D40 proposed. A screening on M0 with the case file (rigid supports, flange 1500 kg, no GRP, E 194
GPa) to choose the checks, not a run: f1 4.62 Hz for t 5 to 10 (bending f1 of a thin tube does not depend on t),
f2 27.2 Hz; vcrit 77 m/s against 1.25 vm(60 m) 48 / 46 / 42 / 36 m/s in terrain 0 / I / II / III, so bending vortex
shedding need not be investigated with rigid supports. A rigid-bar estimate (Dunkerley with the bending f1) puts the
guide stiffness below which the criterion fails at about 40-65 kN/mm in terrain II and 25-40 kN/mm in III (t 6 to 10).
Ovalling (F.5) n0 1.4 / 1.7 / 2.3 / 2.8 Hz for t 5 / 6 / 8 / 10, vcrit,ov 12 / 14 / 19 / 24 m/s: ovalling to be
investigated for every thickness. The data sheet already lists "spiral protrusions or rings for vortices".

Jan (same day): C4 is a past quotation, not won; no runs. The screening above is the answer to compare with his.

Jan's quotation answer: no strakes, a top ring fitted anyway. Agrees with the screening for bending; one top ring alone was not checked against ovalling of the 22.5 m free length.

## 2026-12-11 Conservatism review of the vortex verdicts C3-C7 and the 75 m note (analysis only, no runs)

Jan asked whether the assessments are too conservative. Scratch Python (method 2 and method 1 closed forms with
`chimney.wind.Site`, from a checkout of claude/project-thread-jqhrnu; kept in the project files under
reviews/vortex-sensitivity/, not in git) reproduces the logged amplitudes C2 1368, C5 974, C3 183/106, C6 corroded
mode 2 131, C7 78 mm. Report in the project files: reviews/vortex-conservatism-review.md. Findings:
- Fatigue at y_max for all N cycles is the largest conservatism where kp > 2 (random regime): Miner x 0.06-0.15 (C3),
  0.09-0.15 (C7), 0.18-0.23 (C6 mode 2) with Rayleigh amplitudes; none at lock-in (C2, C5, 75 m). One-plane cycles:
  x 0.4-0.7. Method 2 / method 1: 2-3 in the transition (C3, C6, C7), 1.2-2 at lock-in (C2, C5).
- C7: (E.10) gives 4 cycles in 50 years (ANB minimum 1e4); y_max 79 / 57 / 36 mm for h 6 / 12 / 30 m.
- Verdicts: C3 unchanged (strakes or damper; margin 2-80, not 400+), C4 unchanged (ovalling open, not failed),
  C5 unchanged (C2-scaled life 1-20 yr at the cone junction), C6 now passes for vortex with the rib credit (bolt
  preload, flange plate 1.17 and ribs to the tip remain), C7 passes with ribs (top 55 kg case 0.9 at h 12 m),
  75 m note "unverified" instead of "not OK" (C2-scaled amplitude 55-120 mm against the note's 50 mm).
- Proposed, not agreed: Rayleigh and direction-spread variants in selfsupporting.py beside the code-literal result.

## 2026-12-11 Review of a third-party note: 75 m self-supporting stack (LB-1500-1-0003 rev 1, 2014)

Review only, no case file and no repository run. Handwritten note, 96 pages: Ø2700 (cone to Ø4000), 75 m,
10/12/15/18/20 mm with 2 mm allowance, wind EN 1991-1-4:2005 (vb 25, cat II, cscd 1.10), ULS 1.35 G + 1.40 W,
30 anchors M39 8.8 preloaded, bolted flange at +6 m, five duct openings up to Ø1600 between 6 and 20 m.
- Arithmetic: about thirty values recomputed, all correct to rounding.
- Basis: vortex not calculated; fatigue stress = 2 x sigma_wind,char x 0.12 x 1.35, with 0.12 = 50 mm vortex
  amplitude (from an outside document) / 418 mm gust deflection. Screening by hand (beam, corroded steel, mass of
  the note 641 kN, delta_s 0.012, St 0.18): f1 0.72 Hz, vcrit 11 m/s, Sc 1.5, method 1 yF 0.8-1.2 m: the C5
  pattern. Ovalling vcrit 22-27 m/s, not checked. Buckling by 90/(d/t) x 235 (conservative; EN 1993-1-6 class C
  about 1.8-2.2 x higher). Base toe fatigue (C2 lesson) not checked; fatigue correction of p104 not carried back
  to the base ring and flange ring; model mass is bare steel (lifted weight 830-848 kN).
- Verdict to Jan: not OK as it stands; ask for the vortex document. Findings by severity in the project files
  (reviews/stack-75m-handwritten-review.md).

## 2026-12-11 D21 adopted: B-B closed to the pad, plate-to-pad double fillet a = 8 (Jan)

- Case file: [bottom] bracket closed = true, a_plate_pad = 8; CASES.md and DECISIONS.md D21. runs/C1-R5-pad.json and
  runs/C1-R5-ranges.json now hold the closed-bracket results.
- MNA W090 with the closed bracket: converged beyond load factor 2.5 (stopped there for time); LS1 passes.
- bb_checks (closed): bolts tension 0.042, shear 0.077, interaction 0.077; welds gusset-pad 0.12, gusset-plate 0.02,
  pad-pipe 0.04, plate-pad (a 8, whole bracket force) 0.04; weld throats under wind below the category 36 cut-off
  (largest 0.17). The von Mises screening of coarse-mesh peaks is dropped (superseded by bb_hotspot).

## 2026-12-11 C1 B-B proposal A: base plate extended to the pad and welded (bottom.py [bracket] closed)

- Jan chose proposal A (sketch /mnt/project-files/c1/bb_proposal_A.png, outside git). M2 option bracket.closed:
  the 12 mm plate runs from the shell (mid-surface) to r 680, its inner edge on the shell nodes at z_plate,
  gussets welded to it over their full length. Runs with case.raw override closed = true (the case file keeps
  the drawn bracket until Jan adopts A).
- Static (coarse, design W000-W270): surface peaks gusset 135-144 MPa (was 357-436), plate 293-310 at the bolt
  nodes (was 368-443), pad 164-173, pad edge 122-130 (was 69-74), pipe 53-56; bolts tension at most 3.8 kN, shear
  4.6 kN; LBA 27.6 (was 18.1). MNA not rerun.
- Fine mesh (MUMPS residual 4.9e-5 on one case: iterative refinement forced, RESI_RELA 1e-4; bolt reactions
  balance the unit loads). B-B stiffness: 1 kN tangential moves the top 0.0031 mm (was 0.049); rotational
  1251 kNm/rad about x (was 865), 35 284 about y (was 25 070).
- Hot spots (category 90, gamma_Mf 1.25): largest per unit load plate beside the gusset near the inner bolt
  (31 MPa/kNm about x); tangential force at most 4.7 MPa/kN (was 38). Wind: 25.6 MPa characteristic, below the
  cut-off 29.2 even as a full range. Vortex, five seeds each: pinned B-B Miner at most 0.0009; with the new
  rotational springs (bursts of 7-37 kN range at B-B) at most 0.24 (PLATE_ROOT next to the inner bolt).
- New plate-to-pad weld, root (throat) on category 36: double fillet a 5.6 fails with the springs (Miner up to
  2.4); a 7: 0.74; a 8: 0.38 (throat stress taken as 1.1 x the plate hot-spot stress). Full penetration removes
  the root as a fatigue site; then the toe (0.24) governs.

## 2026-12-11 C1 B-B hot spots under the vortex bursts (scripts/bb_hotspot.py, bottom.ranges fine=4)

- M2 refined to 4 mm in theta +-30 deg around each bracket and z 2400-2850 (600k dof); MUMPS singularity check
  off and RESI_RELA 1e-5 (residual 1.04e-6); bolt reactions balance the unit loads exactly. B-B stiffness: 1 kN
  tangential (HY1) moves the top 0.049 mm (about 20 kN/mm); 1 kNm about x rotates 0.00115 rad.
- Hot-spot stress per unit load (type a 1.5 s(0.5t) - 0.5 s(1.5t); type b 3 s4 - 3 s8 + s12): largest at the base
  plate inner edge beside the gusset (64 MPa/kNm about x, 35 MPa/kN tangential), gusset free bottom edge at the
  plate end (38 MPa/kN tangential), pad beyond the gusset ends (27 MPa/kNm), pipe at the pad edge (13 MPa/kNm).
  The brackets are weak against tangential force and moment about x: the gussets and plate bend out of plane.
- Fatigue, category 90 (table B.1, assumed for every hot spot), gamma_Mf 1.25, five seeds each:
  pinned B-B: Miner 0 (seed without contact), 18 (taps of 3-5 kN at 5 m/s), 50-240 (bursts); with the bracket
  rotational springs: 1500-3300 (contacts at 5-10 m/s in every seed). Largest at the gusset free edge GUS_EDGE.
- Wind on the fine model: hot spot 104 MPa characteristic (K090, gusset free edge) above the cut-off of 90
  (29.2 MPa), Miner 0.004 on the EN 1991-1-4 B.3 gust spectrum.
- Result: the B-B brackets do not survive guide impacts of any size that the model produces; they pass only if
  the pipe never touches the guides. Hot-spot ranges of the bursts exceed 2 fy, so the numbers only rank.

## 2026-12-11 C1 B-B impact force sensitivity (scripts/bb_vortex.py --krot/--kscale/--fmax)

- Rotational stiffness of the B-B brackets from M2 (unit moments MX1, MY1 at the top, master rotation less the
  2 m pipe): 865 kNm/rad about x (brackets bent out of plane), 25 070 kNm/rad about y. Pipe 3EI/L about 68 000.
- Lateral force range at B-B, five seeds each, mu 0.15, D17 layout, near-lock-in, E.5 correlation:
  - pinned B-B (as M0), contact 10.2/23.6 kN/mm per lug, modes to 150 Hz: bursts of 28-38 kN range at 16-18 m/s
    in 3 of 5 seeds, taps of 3-5 kN at 5 m/s in 2;
  - rotational springs at B-B: contacts in all 5 seeds, 5-10 kN ranges at 5-10 m/s and bursts of 14-52 kN at
    13-20 m/s (lift calibration not redone for the stiffer support);
  - modes to 50 Hz only: no contact in 5 seeds (largest range 1.0 kN);
  - contact stiffness halved: one contact of 9.8 kN range in 5 seeds;
  - both: no contact in 5 seeds.
- The bursts depend on the modes between 50 and 150 Hz and on the contact stiffness; with the narrow margin
  inside the 5 mm play (2.1-2.7 mm amplitude against 2.5 mm), whether impacts occur is not decided by this model.
- Moments in the rotational springs were not recorded in these runs (fixed afterwards: k_rot times rotation).

## 2026-12-11 C1 B-B support checks (scripts/bb_checks.py, scripts/bb_vortex.py, bottom.ranges)

- Assumptions (Jan agreed): bolts M16 8.8; fillet welds a = 0.7 t_min (gusset-pad 5.6, gusset-plate 7.0, pad-pipe
  5.6); S235JR. Forces: bolt reactions of M2 with pad (design, four wind directions).
- Strength (EN 1993-1-8): bolt tension 0.026, shear 0.067, bearing 0.061, interaction 0.067; welds gusset-pad
  0.12, gusset-plate 0.04, pad-pipe 0.04 (simplified method, elastic weld groups, pad bearing ignored).
- M2 without gravity (runs/C1-R5-ranges.json): characteristic wind K000-K270 and 1 kN lateral at B-B (HX1, HY1).
  Surface von Mises per kN at B-B: pipe at pad edge 1.56, pad at gusset root 7.9, gusset peak 32, plate peak 23
  (the last two at singular corners). Wind: pipe at pad edge 9.4 MPa, pad at gusset root 26, gusset 99, plate 85.
- Fatigue, wind, full characteristic as range against the cut-off of category 36 (11.7 MPa): weld throats
  0.06-0.17 and pipe at pad edge 0.80 pass; pad, gusset and plate peaks exceed it. With the gust spectrum of
  EN 1991-1-4 B.3 (1e5 gusts in 50 years) Miner at most 0.1 even on the gusset peak with category 36.
- Fatigue, vortex: lateral force at B-B recorded in the near-lock-in time-history (mu 0.15, D17 layout), three
  seeds: below 0.25 kN except during guide impacts, 4.8 kN at 5 m/s and bursts of 28-38 kN range at 16-18 m/s in
  every seed. Miner (category 36): weld throats 0, pipe at pad edge 0.14; pad at gusset root 31, gusset and plate
  peaks several hundred (singular corners). Not conclusive: the peaks are mesh-dependent, and the B-B force
  during impacts comes from a beam with B-B pinned and stiff contact springs (modes up to 150 Hz).

## 2026-12-11 K10 screening of the door and inlet (hand)

- Below B-B only the wind on the hanging part varies: characteristic 0.24 N/mm (1.5 kN design on 4.5 m / 1.4).
  Moment at z 0.8 m 0.08 kNm, at 1.69 m 0.34 kNm, at 2.49 m 0.74 kNm; W = pi R^2 t = 3.1e6 mm3; ranges with an
  opening factor 4 at most 0.95 MPa against the class 36 cut-off 11.7 MPa (gamma_Mf 1.25). Door and inlet
  screened out; duct loads on the inlet not known (Jan: door below the supports, no fatigue expected).

- 2026-12-11: Jan: no cyclic duct loads to consider; inlet closed. Only the B-B details remain for K10.

## 2026-12-10 Pad pos 20 position confirmed

- Jan confirmed the pad from 36 mm below the base plate to 36 mm above the gusset tops (D20).

## 2026-12-10 C1 R5 and R6 rerun with pad pos 20 (src/chimney/bottom.py)

- Pad pos 20 per Jan: envelope 322 x 276 (chord), 8 mm; modelled as shell sqrt(8^2 + 8^2) = 11.3 mm over the
  envelope (groups PAD, SUPB_W1/2 inside it, PAD_EDGE around it); vertical position assumed z 2452-2774.
- Linear static, four directions: pipe outside the pad 74 MPa surface, 35 membrane (PAD_EDGE); pad at the
  gusset roots 181-200 surface, 61-82 membrane; door and inlet 23-25; gusset and plate corners 357-443
  surface (singular). Bolt Z reactions -2.4 to +21.3 kN.
- MNA W090: converged to load factor 2.2 and beyond (stopped there for time); LS1 passes.
- LBA W000: 18.1, 39.6, 39.8, ... (13.4 without the pad).

## 2026-12-10 D20 recorded

- Jan agreed the M2 door opening 400 x 600, the measured inlet outline and the unmodelled duct and door
  frame. Recorded as D20; pad pos 20 still open.

## 2026-12-10 C1 static check of the guide impact peaks on lug 21 and the pad (Jan; no new run)

- Largest impact in seeds 1-20 at mu 0.15: pair peak 33.0 kN (seed 17, 20 m/s; seeds 2, 14, 16 at 29.6-31.9 kN),
  half per lug: 16.5 kN characteristic. Design value with gamma_Q 1.4: 23.1 kN (1.5 would give 24.8 kN).
- Resistance: R5b MNA, pad 10 x 300 x 400 with 20 mm lug, tangential, fy 169 MPa: load factor about 1.3 on
  20.4 kN = 26.5 kN (converged with 2.6 mm at 1.2, runaway by 1.4; gamma_M0 1.0, R4 assumption). The MNA carried
  0.3 F friction along the axis, more than the 0.15 here.
- Utilisation 23.1 / 26.5 = 0.87 (0.94 on the lower bound 1.2 x 20.4 = 24.5 kN; 0.93 with gamma_Q 1.5). Passes.
- Simplifications: the impact peak is treated as a static force (the time-history already gives the contact
  force, so no extra dynamic factor); the MNA factor is known only between 1.2 and 1.4.

## 2026-12-10 D19 recorded; seed study mu 0.15, seeds 1-20, toe category 80 (Jan)

- vortex_seeds.py: lug toe on category 80 (D19); the --out file now keeps the contact peaks (runs/, not in git).
- Command: `python scripts/vortex_seeds.py cases/C1.toml SEED --mu 0.15 --out runs/seeds-mu015-sSEED.json`,
  SEED 1 to 20 (rng seed 100 x SEED); 300 s per speed, 5-20 m/s; gamma_Mf 1.25. Seeds 1-5 repeat the previous
  entry exactly (same contacts and amplitudes).

  | seed | max at guides (mm) | contacts (v m/s: peak pair kN, events/s if >= 0.01) | Miner root (36) | Miner toe (80) |
  |---|---|---|---|---|
  | 1 | 3.21 | 5: 0.2; 13: 14.5, 0.3; 18: 6.5 | 0.116 | 0.298 |
  | 2 | 4.06 | 5: 4.5, 0.28; 18: 31.9, 8.28 | 0.315 | 0.683 |
  | 3 | 2.82 | 5: 6.6, 0.09 | 0 | 0.0389 |
  | 4 | 2.04 | none | 0 | 0 |
  | 5 | 2.76 | 5: 5.3, 0.14 | 0 | 0 |
  | 6 | 2.46 | none | 0 | 0 |
  | 7 | 2.22 | none | 0 | 0 |
  | 8 | 2.61 | 6: 2.2, 0.02 | 0 | 0 |
  | 9 | 2.31 | none | 0 | 0 |
  | 10 | 2.32 | none | 0 | 0 |
  | 11 | 3.05 | 5: 0.1; 13: 11.2, 0.29; 18: 0.0, 0.02 | 0.0245 | 0.0941 |
  | 12 | 2.45 | none | 0 | 0 |
  | 13 | 2.34 | none | 0 | 0 |
  | 14 | 4.05 | 18: 31.6, 1.9 | 0.0668 | 0.145 |
  | 15 | 2.17 | none | 0 | 0 |
  | 16 | 3.95 | 18: 29.6, 2.28 | 0.0838 | 0.182 |
  | 17 | 4.12 | 5: 4.0, 0.05; 20: 33.0, 1.0 | 0.00799 | 0.0171 |
  | 18 | 1.91 | none | 0 | 0 |
  | 19 | 2.30 | none | 0 | 0 |
  | 20 | 3.12 | 18: 12.7, 0.05 | 0.00023 | 0.000639 |

- Lug toe (80): mean 0.073, median 0, largest 0.68 (seed 2), none above 1. Weld root: mean 0.031, largest 0.32.
- 8 of 20 seeds have bursts at 13-20 m/s with pair peaks up to 33 kN (16.5 kN per lug), so the layout is not
  quiet at mu 0.15; the impact peaks are still to be set against the lug and pad static check (R5b).

## 2026-12-10 C1 seed study rerun with D18 (gamma_Mf 1.25, root 36, toe 63), mu 0.15 (Jan)

- Fresh container: R4 rerun first (runs/C1-R4.json; fatigue cut-off now 0.424 with gamma_Mf 1.25, other checks
  unchanged), calibration --corr-e5 from alpha 1.11: sigma_top 29.06 mm (target 29.88), alpha kept 1.11.
- vortex_seeds.py seeds 1-5, mu 0.15, 300 s per speed, 5-20 m/s:

  | seed | max at guides (mm) | contacts (v m/s, peak pair kN, events/s) | Miner root (36) | Miner toe (63) |
  |---|---|---|---|---|
  | 1 | 3.21 | 5: 0.2; 13: 14.5, 0.3; 18: 6.5 | 0.116 | 0.669 |
  | 2 | 4.06 | 5: 4.5, 0.28; 18: 31.9, 8.3 | 0.315 | 1.42 |
  | 3 | 2.82 | 5: 6.6, 0.09 | 0 | 0.129 |
  | 4 | 2.04 | none | 0 | 0 |
  | 5 | 2.76 | 5: 5.3, 0.14 | 0 | 0.031 |

- Check run, mu 0.3, seeds 1-5: no contact, max at guides 1.94-2.46 mm (2026-12-09: 2.16-2.42). Not digit for
  digit the same as the 2026-12-09 runs, so the seeds of those runs were probably other numbers (not recorded).
- The 2026-12-09 mu 0.15 set (toe at most 0.017, taps at 5 m/s only) is not reproduced: with these seeds two of
  five show bursts at 13 and 18 m/s, and the lug toe reaches 1.42 (> 1) at category 63, gamma_Mf 1.25. The
  outcome at mu 0.15 depends on the seed; five seeds do not settle it. The weld root stays below 0.32.

## 2026-12-10 D18 recorded, scripts updated (no run)

- Jan: most conservative assumptions. gamma_Mf 1.25 (table 3.1 ANB maximum), lug root 36 (36*), lug toe 63 with
  ISO 5817 C. scripts/vortex_th.py (GAMMA_MF, default of sn_damage), vortex_rand.py, vortex_seeds.py and r4.py
  updated; pytest 19 passed, 1 skipped (scripts not covered by tests).
- Scaled, not rerun: 13 m/s burst case lug toe 1.40 -> 1.11, root 0.20 -> 0.14. R4 fatigue cut-off 0.46 -> about
  0.43 (ratio 1.25/1.35). Seed study sums (mu 0.15: toe at most 0.017; mu 0: toe up to 11, root up to 2.2) fall by
  roughly 20-35 % but need a rerun for exact values, since the stored outputs keep no peak lists.

## 2026-12-10 Lug fatigue categories checked against EN 1993-1-9:2005 + AC:2009 and NBN ANB:2010 (no run)

Source: Jan's reference folder (EN 1993-1-9:2005 scan, AC:2009, NBN EN 1993-1-9 ANB:2010, EN 1993-3-2:2006).
Lug 21: 20 mm plate, double fillet a = 7 mm to the 10 mm pad, bent by the tangential guide force, so the
lug stress crosses the welds into the pad (load-carrying Tee joint).

- Weld root: table 8.5 detail 3 (root failure, fillet-welded Tee joint; wording per AC:2009), category 36*
  on the throat stress. The repository formula M / ((t + a) a L) is the throat stress of the weld couple.
  Confirmed. The same detail also asks for the weld shear range on category 80: 1.3 MPa per event, below
  the cut-off, no damage. The script uses 36 without the * enhancement (conservative).
- Lug toe: table 8.5 detail 1 (toe failure, Tee joint with partial-penetration or fillet welds; requirement 3
  sends the toe check of a fillet-welded joint there), category by the length l across the intermediate
  plate and welds: l = 10 + 2 x 7 sqrt 2 = 30 mm (38 mm counting the shell under the pad), below 50 mm, so
  category 80, not 63. Table 8.4 does not apply (it covers non-load-carrying attachments).
- EN 1993-3-2 9.3(2): one category lower with a corrosion allowance; C1 has none (D8), so no change.
  EN 1993-3-2 9.5 sends gamma_Mf to EN 1993-1-9 table 3.1.
- NBN ANB 3(7): safe life method required; table 3.1 ANB replaces table 3.1, gamma_Mf 1.00 / 1.20
  (accessible, damage-tolerant / not) and 1.10 / 1.25 (poor access). 1.35 (R4 working assumption) is not
  among them. ANB 7.1(5): no extra detail categories.
- Damage, 13 m/s burst case scaled from the logged ranges (lug toe 42.6 MPa, root 15 MPa, about 3.7e6 events
  in 50 years), no rerun: lug toe 1.40 (63, 1.35) -> 0.65 (80, 1.35), 0.44 (80, 1.25), 0.36 (80, 1.20);
  root 0.20 (1.35), 0.14 (1.25), 0.11 (1.20). The burst was not reproduced in the seed study.
- EN 1090-2 7.6.2: with category 80 at the toe the weld acceptance becomes ISO 5817 B90 if the category is
  claimed through 7.6.2; with level C (C63) on the drawing, category 63 at the toe stays the safe pairing.

## 2026-12-10 Lug fatigue categories: reference search (no run)

- Searched Jan's reference folder for EN 1993-1-9 (any edition) and its national annex: not there. The folder
  holds EN 1993-1-1, -1-5, -1-6, -1-8, -1-14, EN 1090-2:2018 and textbooks; the Stahlbau-Praxis textbook
  (Band 2, ch. 10) shows only a few example details, none of them a load-carrying lug in bending.
- Categories 36* (weld root) and 63 (lug toe) stay unverified; damage sums unchanged.
- EN 1090-2:2018 7.6.2: for detail categories up to 63 the weld acceptance may be set as ISO 5817 level C63
  (Annex C); above 63, level B90. The drawn level C fits the assumed categories only with the Annex C
  additions, and a higher category at the lug toe would need level B on the drawing.

## 2026-12-09 C1 R5 and R6, M2 shell model of the bottom part (src/chimney/bottom.py)

- Mesh 20 mm, 26835 nodes, DKT shells for pipe, gussets and plate; bolts held at single nodes; upper part
  as forces on a master node tied to the top ring (Fz -63.6 kN, M 3.74 kNm, torsion 0.99 kNm). Wind on the
  modelled 4.5 m left out (about 1.5 kN).
- Linear static, four directions: membrane von Mises pipe 113-116 MPa, gussets 158-166, plate 192-205 (at
  the bolt nodes); surface peaks 324-473 MPa at the gusset and plate corners (singular). Door and inlet
  edges 21-22 MPa surface.
- MNA W090, fy 169, VMIS_ISOT_LINE: converged to load factor 2.6 and beyond (run stopped there for time);
  r_Rpl > 2.6, LS1 passes.
- LBA W000: critical factors 13.4, 31.6, 32.9, ...
- First MNA attempt failed (VMIS assigned to the DIS_TR master node); behaviour now per group.

## 2026-12-09 D17 recorded

- Jan: two guides per level with a small gap, no PTFE. Recorded as D17 in DECISIONS.md, CASES.md and HANDOVER.md.

## 2026-12-09 C1 friction sensitivity, two guides 5 mm, pad and 20 mm lug (vortex_seeds.py --mu)

- mu 0.15, five seeds: largest amplitude at a guide 2.1-2.7 mm; light taps at 5 m/s only in 3 seeds
  (peak pair 0.2-4.8 kN); Miner lug toe (63) at most 0.017, weld root 0.
- mu 0: the pipe drifts across the wind and taps the faces at every speed (0.3-4 kN, 0.2-1 per s); in 4 of 5
  seeds bursts at 13-20 m/s with peak pair forces 20-48 kN. Miner lug toe 0 to 11, weld root 0 to 2.2.
- Cross-wind restraint in this layout comes from friction on the faces loaded by the along-wind lean. With
  mu 0.15 or more the layout is quiet; with low-friction faces (PTFE) it is not.

## 2026-12-09 C1 seed study, two guides 5 mm, pad and 20 mm lug (scripts/vortex_seeds.py)

- Near-lock-in variant, table E.5 correlation, tangential guide stiffness 10.2 kN/mm per lug, five seeds,
  300 s per speed, 5-20 m/s: no contact in any seed. Largest amplitude at a guide 2.16 to 2.42 mm against
  2.5 mm free per side (pipe centred), at 10-13 m/s (and 5 m/s for one seed).
- The 13 m/s burst of the single earlier run is not reproduced, but the margin to the faces is small
  (0.1-0.3 mm), so occasional contact over 50 years cannot be excluded.
- If that burst were real (0.34 events/s at 13 m/s, 9.5 kN pair peak): per lug 4.75 kN, lug toe 42.6 MPa
  (category 63 assumed) Miner about 1.4; weld root throat 15 MPa (36*) about 0.2. Categories not verified.

## 2026-12-09 C1 vortex time-history with the table E.5 correlation length (Jan)

- The earlier calibration applied the lift over the full height. Recalibrated with the lift only over the
  table E.5 correlation length below the top (6 b at this amplitude): alpha 1.11, sigma_top 29.1 mm (29.9).
- Calibrated lift at every speed: all layouts still in contact at every speed (two guides 5 mm: peaks up to
  37 kN tangential / 48 kN radial; four guides 0.5 / 1 / 2 mm: 11 / 15 / 24 kN). Miner 42 to 5900.
- Calibrated lift only near lock-in, code lift elsewhere: two guides 5 mm, vortex across the radial direction:
  no contact; across the tangential faces: contact only at 13 m/s (peak 9.5 kN, 0.34 events/s), Miner 5.8
  (lug 15 mm without pad, cat 36). Four guides 0.5 / 1 / 2 mm: contact at a few speeds (peaks 10 / 11 / 16 kN),
  Miner 3.5 / 24 / 4.6.
- One seed per speed; the near-lock-in variant depends on the lock-in switch. Fatigue rests on detail
  category 36 at the lug root (assumed) and on a few events.

## 2026-12-09 C1 vortex time-history with calibrated random lift (scripts/vortex_rand.py; sensitivity)

- Calibration: narrow-band random lift (bandwidth 0.2) fully correlated, alpha 0.83 makes the linear case
  "guides 1 and 2 rigid, guide 3 open" at vcrit 12.6 m/s give sigma_y 29.3 mm at the top (Annex E method 2:
  29.9 mm). Then the gaps back, 300 s per speed, 5-20 m/s.
- Calibrated lift at every speed: all layouts rattle at all speeds. Two guides 5 mm: up to 7.5 mm at guide 3,
  pair peaks to 36 kN (tangential) / 63 kN (radial); four guides 0.5 / 1 / 2 mm: peaks 14 / 17 / 24 kN.
  Miner (lug bending, cat 36) 200 to 5800.
- Calibrated lift only at lock-in, code lift (c_lat / sqrt 2 over 6 b) elsewhere (--off-lock): mostly quiet,
  with tapping at 5-7 m/s for small play and isolated bursts (two guides 5 mm at 11 and 18 m/s, peaks 13 and
  19 kN; four guides 2 mm at 20 m/s, 21 kN). Miner 1.4 / 7 / 14 (four, 0.5 / 1 / 2 mm), 48 (two, 5 mm).
- Not robust: the bursts depend on the lock-in detection (response frequency from zero crossings of a
  piecewise-linear system) and on the random seed. The calibration is one linear case. The study does not
  give an allowable play; it shows that with play the outcome is sensitive and can include impacts of the
  size of the lug resistance. Zero-play guides (linear, E.1.2 (2) met at 0.77) avoid the question.

## 2026-12-09 C1 vortex time-history, original two guides per level, 5 mm play (Jan)

- Same script, --kx/--ky: radial pair 2 x 23.6 kN/mm, tangential pair 2 x 3.5 kN/mm (M3 without pad).
  Two orientations: vortex across the tangential direction, and across the radial direction.
- Full-height lift: amplitudes at the guides up to 2.6 mm (16 m/s, near the 3.23 Hz guides-open mode) and
  2.1 mm at 5 m/s; contact only at guide 1 around 16 m/s (pair force range 1.6 kN tangential, 5.9 kN radial).
  Miner (tangential, lug bending, cat 36) 0.09. The radial figure of the script (11) uses lug bending and does
  not apply to a radial force.
- Lift over 6 b: no contact in either orientation.
- Same caveat as the four-guide run: harmonic lift, not calibrated against Annex E method 2.

## 2026-12-09 C1 vortex time-history, four guides per level (scripts/vortex_th.py; sensitivity, not calibrated)

- Model as in the script docstring: M0 modal basis (B-B only, 25 modes to 150 Hz), gap springs per level in
  x and y (pair stiffness 2 x 6.7 kN/mm), friction 0.3, mean drag, harmonic lift (c_lat table E.2),
  Vickery-Basu negative damping with Ka (table E.9 ANB, Kv 0.53). Sweep 5-20 m/s, play 0.5 / 1 / 2 mm.
- Full-height correlated lift, delta_s 0.020, 90 s: amplitudes at the guides at most 0.3 / 0.6 / 1.2 mm;
  contact only at 5-7 m/s (the pipe moving as a near-mechanism on B-B), pair force range up to 1.7 / 2.8 /
  4.5 kN, lug nominal stress range 14 / 22 / 36 MPa, Miner (cat 36, gamma_Mf 1.35) 12 / 137 / 519.
- Lift over 6 b below the top (E.1.5.2.3): no contact at any speed or play; amplitudes below 0.35 mm.
- delta_s 0.012 and 600 s runs at 15-20 m/s: no growth. Modal aerodynamic damping of the 3.23 Hz mode
  (guides open) zeta_a 0.0023 against zeta_s 0.0032 (0.020) or 0.0019 (0.012): marginal, as Sc = 4 pi Ka
  in Annex E.
- Not conclusive: the harmonic lift is not the narrow-band random lift behind method 2 (Cc term), which
  drives the large Annex E amplitudes when Sc is close to 4 pi Ka. The model has not been calibrated
  against Annex E on a linear case (rigid guides), which should come first. Gravity (lean on B-B) left out.

## 2026-12-09 C1 four guides per level (Jan's proposal), beam only

- Layout: guides at 0, 90, 180, 270 deg; each lateral direction held by the tangential faces of one pair,
  radial play left free. R4c (scripts/r4c.py) with the tangential play as the gap:
  play 0 / 1 / 2 mm: largest level force (char) 10.4 / 11.1 / 11.5 kN at guide 3; M_Ed (1.4 W) 21 / 21 / 24 kNm.
- Lug tangential design resistance (R5b MNA, fy 169): no pad 10.6 kN; pad 10x300x400 with 15 mm lug 17.7 kN;
  with 20 mm lug about 26.5 kN. One lug taking the whole level force at 2 mm play (16.1 kN): no pad 1.52,
  pad + 15 mm lug 0.91, pad + 20 mm lug 0.61. Shared by the pair (play difference 1 mm, lug about 3.5 kN/mm):
  about 9.8 kN, no pad 0.93.
- Vortex: zero play meets E.1.2 (2) (0.77). For 1 to 2 mm the response inside the gap is not settled by
  Annex E (time-history proposed, not run). Tangential growth of the 100 mm head at 170 C is about 0.2 mm,
  so the cold tangential play should not be below about 0.3 mm.

## 2026-12-09 C1 R5b with a pad (Jan: pad plate under the lug)

- Pad 10 x 300 x 400 (as a shell of sqrt(8^2 + 10^2) = 12.8 mm, unbonded lower bound), lug 15 mm: MNA
  tangential factor about 0.87 (runs away between 0.85 and 0.9): the lug itself now governs.
- Pad 10 x 300 x 400 with lug 20 mm: factor about 1.3 on F_Ed 20.4 kN (2.6 mm at 1.2, 52 mm at 1.4). Passes.
- With zero-play guides the design force is the R4 value 14.5 kN, for which the pad with the 15 mm lug
  passes (0.87 x 20.4 = 17.7 kN).

## 2026-12-09 C1 vortex amplitude inside the play (scripts/vortex_free.py)

- Annex E method 2 with the ANB (table E.9 ANB, Ka = Ka,max Kv, kp (E.17) corrected), delta_s 0.020,
  Sc 6.9, for the bending mode with only some guides in contact:
  guide 1 only 1.35 Hz, vcrit 6.9 m/s, y_max 63 mm at the top, 43 mm at guide 3, N 2.3e8;
  guide 2 only 1.90 Hz, 9.6 m/s, 64 mm, 38 mm at guide 3, N 1.8e8;
  guide 3 only 3.13 Hz, 15.9 m/s, 60 mm at 13.9 m, 59 / 56 mm at guides 1 / 2, N 1.9e6;
  guides 1+2 2.49 Hz, 12.6 m/s, 99 mm, 55 mm at guide 3, N 6.6e7.
  Guides 1+3, 2+3 and all three: vcrit 39.6 / 45.3 / 49.1 m/s above 1.25 vm (37.8): no excitation.
- The free amplitudes are 10 to 100 times any play of 1 to 5 mm, so a guide with play would be hit every
  cycle in common winds. Annex E is linear and gives no amplitude for the impacting system, and an energy
  bound on the impact force does not depend on the play: no allowable play follows from it.
- Conclusion (Claude, about 6/10): vortex excitation is excluded only if at least guide 3 and one of
  guides 1 or 2 hold the pipe without play (for example spring-preloaded guides that follow the 0.8 mm
  thermal growth). Guides 2+3 give the larger margin (0.83).

## 2026-12-09 C1 vortex with guide play; R5b radial

- vcrit vs 1.25 vm already uses the ANB wind profile (chimney.wind, regression against ANB table 4.8).
- With play, a guide only acts once its gap closes. First bending frequency for B-B plus only some guides
  in contact: guide 1 only 1.35 Hz, guide 2 only 1.90, guide 3 only 3.13, guides 1+2 2.49, 1+3 7.81,
  2+3 8.94, all three 9.69. vcrit 7 to 16 m/s when guide 3 is not in contact: E.1.2 (2) is not met, so
  cross-wind response at low wind speeds within the play (rattling at the guides) cannot be excluded.
  The rigid-guide conclusion (0.77) holds only for guides in contact.
- R5b radial MNA (no pad): head displacement 3.9 mm at factor 2.7, 9.7 mm at 3.6, runs away near 3.8:
  radial guide force is no issue.

## 2026-12-09 C1 run R5b: guide lug root, M3 shell model (chimney.lug, Code_Aster)

- M3 from the [guide] table of cases/C1.toml: pipe 2 m long clamped at both ends, lug 21 (15 x 255,
  standoff 145) and head 22 (15 x 100) as DKT shells on mid-planes, mesh 10 mm. Design force
  F_Ed = 1.4 x 14.6 = 20.4 kN (D16, 5 mm play) with 0.3 F friction along the axis. fy 169 MPa (170 C)
  for pipe and lug.
- Linear: peak von Mises at the lug-end corners on the shell, about 1100 MPa membrane in the tangential
  case (singular corner, not a design value); radial case about 260 MPa membrane.
- MNA tangential (EN 1993-1-6 8.4, elastic-plastic, 5 layers): head displacement 3.3 mm at factor 0.50,
  runs away above 0.525 (8.6 mm, then 30 mm at 0.537). r_Rpl about 0.52, so the plastic tangential
  resistance is about 10.6 kN (before gamma_M0). Lug 21 alone would carry about 15.5 kN (M_pl at 169 MPa):
  the 8 mm shell at the root governs.
- Result: the drawn guide does not carry the tangential design force, at 5 mm play (20.4 kN) nor with
  rigid guides (R4, 14.5 kN at guide 3). Mesh 10 mm only; a finer mesh would lower the capacity, not
  raise it. Radial case running.

## 2026-12-09 C1 variant without guide 2 (Jan's question; ad hoc, same method as R4c)

- Modes (rigid guides): 7.81 / 7.85 Hz (was 9.69 / 9.80). Vortex criterion 1.25 vm / vcrit 0.95 (was 0.77).
- Play 0 / 5 / 10 mm: guide 1 7.8 / 10.1 / 12.3 kN, guide 3 10.6 / 12.9 / 14.2 kN (char); lug 21 0.67 /
  0.81 / 0.90; M_Ed (1.4 W) 21 / 31 / 51 kNm; top deflection 0.7 / 8.0 / 15.2 mm.
- Not yet redone for this variant: the full R4 check set and R1/R2 in Code_Aster.

## 2026-12-09 C1 run R4c: play at all guides at once (scripts/r4c.py)

- R4b took the guides one at a time (Jan's question). R4c puts two-sided gap springs at all three
  guides together; the gap ahead of each guide takes 0, 1/4, 1/2, 3/4 and all of the play (the gap behind
  is the rest), for the four R4 directions. Play 0 reproduces R4.
- Play 10 mm: guide 2 up to 27.8 kN (char) when guides 1 and 3 each have the full 10 mm ahead and guide 2
  none; M_Ed (wind part, 1.4 W) 91 kNm. Guides 1 and 3 up to 12.5 and 14.2 kN. Lug 21: 1.76.
- Play 5 mm: guide 2 14.6 kN, lug 0.92. Same conclusion as R4b.

## 2026-12-09 C1 run R4b: guide play (scripts/r4b.py, runs/C1-R4b.json)

- Agreed by Jan. M0, R4 wind (cscd, cf from C1-R4.json), each guide level in turn disengaged; where
  the free deflection exceeds the play, the guide engages after the play.
- Guides 1 and 2 disengaged: free deflection 0.6 and 0.1 mm, below any play: no change.
- Guide 3 disengaged: free deflection 12.7 mm. With 10 mm play, guide 2 takes 28.2 kN (char) and
  M_Ed rises to 94 kNm (section still about 0.2). With 5 mm play: guide 2 14.8 kN, M_Ed 48 kNm.
- Lug 21 out of plane (F_Rd 22.1 kN at 152.5 mm): 1.79 at 10 mm play, 0.93 at 5 mm, 0.67 up to 3 mm.
  The lug reaches 1.0 at about 5.4 mm play at guide 3. Friction at the guides left out.

## 2026-12-09 K9'' guides C-C screening (scripts/k9_guides.py)

- Detail from 700-001 (docs/CASES.md). Play: up to 10 mm radially and tangentially (Jan), so one guide
  per level is taken to carry the full lateral load, in the worst direction (tangential, lug bent out
  of plane). Load: R4 characteristic guide reaction x 1.4.
- Guide 3 (governs): F_Ed 14.5 kN; lug 21 bending 0.66, shell-lug welds (a 5.6) 0.36, bolts 0.11.
  Guides 1 and 2 lower (0.43 and 0.08 for the lug).
- Open: local shell stress at the lug root (8 mm shell), and the effect of the play on how the load
  divides between guide levels (R4 assumes rigid guides).

## 2026-12-09 K13 toughness screening

- Source: JRC commentary to EN 1993-1-10 (Jan's copy, not in git), sections 2.2.3 and 2.3. It gives
  the method and the stress range 0.25 fy to 0.75 fy of table 2.1, not the table itself.
- Result: nominal stress below 0.05 fy at -18 °C for all parts of C1, so K13 does not govern. Recorded
  as a screening, not a table 2.1 check.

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

## 2026-12-09, C1 runs R1 and R2 (modes)

- Standards checked (Jan's copies, not in git): D5 settled by NBN EN 1991-1-4 ANB E.1.5.1 (approach 2
  only); D6 table F.2 gives 0.020 for C1 (external insulation); D4 table A.2 class 2 factors 1.1/1.4;
  D7 EN 13084-7 tables 1 to 3 (P235GH not listed, S235JR row used). See `docs/DECISIONS.md`.
- Case file `cases/C1.toml`, package `chimney.case`, M0 `chimney.beam` (planar Timoshenko beam), M1
  `chimney.aster` (Code_Aster POU_D_T on the same nodes, discrete masses, elbow as an eccentric mass).
  Tests: M0 against Euler-Bernoulli cantilever and simply supported span, shear effect, tip-mass Rayleigh;
  M1 against M0 without the elbow (all bending pairs within 0.5 %). 8 tests pass.
- Mass in the model 5 559 kg (pipe 4 027, insulation and cladding 749, point masses 484, elbow and outlet
  298). The drawing BOM gives 6 313 kg for the steel, of which 1 470 kg is not in the itemised list (open).
- **R1 (M0, 170 °C, rigid guides)**, lowest modes per plane, x = plane of the elbow:

  | Mode | x (Hz) | y (Hz) | Where |
  |---|---|---|---|
  | 1 | 10.46 | 10.50 | free top above guide 3, with the elbow |
  | 2 | 19.85 | 19.85 | hanging bottom part below the support |
  | 3 | 40.78 | 40.84 | span guide 2 to guide 3 |
  | 4 | 49.72 | 49.72 | bottom part, second mode |

  Cold (210 GPa): 1.5 % higher. Without the elbow the free top would be at 15.8 Hz: the elbow mass and
  offset (assumed geometry) dominate f1.
- **R2 (M1, Code_Aster)**: x plane within 0.4 % of M0 for all six modes (MAC > 0.999). y plane: mode 1 at
  10.36 Hz, 1.35 % below M0, because the eccentric elbow couples y-bending with torsion, which M0 does
  not model; M1 also finds two coupled modes M0 cannot: 26.25 Hz (y-bending with torsion of the top) and
  39.65 Hz (x-bending with axial motion of the elbow). Without the elbow M0 and M1 agree within 0.35 %.
- Conclusion: the 1 % target is met wherever the two models describe the same physics. For C1 the design
  frequency of the free top is taken from M1: **f1 = 10.36 Hz**. M0 needs torsion and axial freedom
  (a 3D beam) before it replaces M1 for an eccentric top mass.

## 2026-12-09, C1 R1 and R2 rerun with the elbow radius

- Elbow centreline radius 1087 mm (Jan, from 700-001) instead of the assumed 1000 mm: elbow and outlet
  321 kg, centroid 741 mm above and 480 mm off the top flange. Total mass 5 581 kg.
- R1 (M0): free top 10.16 Hz (x) and 10.20 Hz (y); other modes within 0.5 % of the first run.
- R2 (M1): x within 0.5 % of M0 (MAC > 0.999); y mode 1 at **10.04 Hz**, 1.6 % below M0 (torsion
  coupling, as before). Design f1 of the free top: **10.04 Hz** (M1). 8 tests pass.

## 2026-12-09, C1 R1 and R2 rerun with insulation at 140 kg/m3

- Insulation density 140 kg/m3 (Jan: drawing value; it explains about 1 120 kg of the 1 470 kg BOM gap,
  the rest fits the elbow steel and the inlet branch). Insulation and cladding 41.1 kg/m; elbow and outlet
  347 kg; total mass 6 051 kg.
- R1 (M0): free top 9.80 Hz (x), 9.84 Hz (y); hanging bottom 19.10 Hz; span 2-3 38.9 Hz.
- R2 (M1): x within 0.5 % of M0; y mode 1 **9.69 Hz** (1.6 % below M0, torsion coupling).
  Design f1 of the free top: **9.69 Hz**. 8 tests pass.

## 2026-12-09, M0 in 3D and C1 run R4 (static load cases and hand checks)

- M0 is now a 3D beam (6 dof per node, eccentric elbow as a rigid mass, static solver). R2 repeated: all 15
  C1 modes below 100 Hz within 0.35 % of M1, MAC > 0.999, including the coupled modes at 25.0 Hz (y-bending
  with torsion) and 37.9 Hz (x-bending with axial). Design f1 = 9.69 Hz (both models).
- Wind module (`chimney.wind`): qp checked against NBN EN 1991-1-4 ANB table 4.8 for all four terrain
  categories to 1 Pa. C1: qp(29 m) = 1199 Pa, vm = 30.2 m/s, Re = 2.7e6, cf,0 = 0.79 (k = 0.2 mm),
  psi_lambda = 1, cs cd by Annex B = 0.97 (delta 0.027), **cs cd = 1.0 used** (conservative).
- R4 (`scripts/r4.py`), ULS 1.1 G + 1.4 (W + guide friction 0.3), wind from 0/90/180/270 degrees:
  - largest moment 22.1 kNm at guide 3 (wind in the elbow plane); N at the support -67 kN; torsion 1.0 kNm;
  - characteristic reactions: support B-B V = 59.4 kN, H = 3.4 kN; guides H = 6.8, 1.3 and 10.4 kN;
    friction 5.5 kN in all into B-B;
  - checks (utilisation): vortex E.1.2 criterion 0.77 (vcrit 49 m/s against 1.25 vm = 38 m/s: not to be
    investigated), ovalling 0.36, section stress 0.047, meridional buckling 2007 0.056, top deflection
    0.8 mm (reported), seismic screening 0.22 (wind governs), flange bolts never in tension (joint stays
    closed; G at 1.0, friction reversed), along-wind fatigue below the cut-off of class 36 (0.46).
- Not done in R4: guides C-C (geometry and load path to confirm), toughness (EN 1993-1-10 not in hand),
  local shell at B-B and the inlet (FEA, R5/R6). 20 tests pass.
