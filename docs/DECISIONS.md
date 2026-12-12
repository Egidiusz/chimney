# Decisions

The standards basis and the decisions taken, with their date and who took them. Items are open
until Jan has chosen; decided items carry the date. The recommendation is Claude's and is marked
as such. Values quoted from memory are marked and must be checked against the standard before use.

## Numbering at the consolidation (2026-12-12)

The case branches were merged onto main on 2026-12-12. D21 had two meanings: on main (C1) the B-B support closed
to the pad, on the C2 branch the 1.4307 material. C1 keeps D21; C2's material is renumbered D60. Mapping:

| Before (C2 branch, its LOG entries and commits) | After |
|---|---|
| D21 Material (C2) | D60 |

LOG entries and commit messages dated before 2026-12-12 keep the old number. The C2 range D21-D27 in them means
D60 and D22-D27. Every other number is unique across the branches. The next free number is D61.

## Standards basis

### D1. Eurocode generation (decided 2026-12-09, Jan)

**Decision:** first generation with national annexes for design; EN 1993-1-6:2025 buckling reported
alongside as a comparison. The 2007 stress-design formulas are to be added to `shell-buckling`.

Two consistent sets exist at the end of 2026, and they should not be mixed within one check:

- **First generation**: EN 1991-1-4:2005+A1:2010, EN 1993-3-2:2006, EN 1993-1-6:2007+A1:2017,
  EN 1993-1-9:2005, EN 1993-1-8:2005, each with its national annex.
- **Second generation**: EN 1993-1-6:2025 and EN 1993-1-9:2025 are published; a second-generation
  EN 1993-3 (towers, masts and chimneys) and EN 1991-1-4 appear on the national standards bodies'
  lists but their editions and national annexes still have to be confirmed. Until the first
  generation is withdrawn (expected around 2028) either set can be used, if the national annexes
  allow it.

`shell-buckling` implements EN 1993-1-6:2025 and also carries the 2007 imperfection amplitudes, so
either choice can be served; a first-generation basis needs the 2007 stress-design formulas added to
the package.

Recommendation: first generation with the Belgian national annexes for design, because the
second-generation parts that govern here (EN 1993-3, EN 1991-1-4) and their annexes are not settled;
EN 1993-1-6:2025 alongside as a comparison for buckling. Confidence 6/10: it depends on what the
client's specification asks for and on the national annex status, which I have not verified.

### D2. Country and national annexes (decided 2026-12-09, Jan)

**Decision:** Belgium, the NBN EN ... ANB national annexes, for C1.

Belgium (NBN EN ... ANB) or the Netherlands (NEN-EN ... NB). The wind map, terrain categories,
partial factors and some vortex-shedding parameters follow from it. tankjack already holds the Belgian
and Dutch wind parameters (to be moved to shared code, see `docs/PLAN.md`).

### D3. Role of EN 13084 (decided 2026-12-09, Jan)

**Decision:** option (a), gap-filler only: the Eurocodes govern; EN 13084-1 and -7 are used for
temperature, corrosion, flue gas pressure and tolerances.

EN 1993-3-2 covers the steel design of chimneys and refers to EN 13084-1 for general requirements.
EN 13084-1 (general requirements) and EN 13084-7 (product specification for cylindrical steel
fabrications used in single-wall chimneys and liners) add requirements the Eurocodes do not cover:
flue gas temperature and its effect on material properties, internal pressure, corrosion allowance,
foundation rotation, construction tolerances and deflection limits.

Options:

- (a) Eurocodes only, with EN 13084-1 and -7 used only for what the Eurocodes leave out (temperature,
  corrosion, flue gas pressure). Recommended.
- (b) EN 13084 as the governing basis where it is stricter, check by check.
- (c) Eurocodes only, EN 13084 not used.

### D4. Reliability class and partial factors (decided 2026-12-09, Jan)

**Decision:** reliability class 2 for C1. Checked in EN 1993-3-2:2006 Annex A (NBN EN 1993-3-2:2011):
class 2 is "all normal chimneys in industrial areas" (table A.1); recommended factors table A.2:
γG = 1.1 unfavourable, 1.0 favourable, γQ = 1.4 (wind). The Belgian annex NBN EN 1993-3-2 ANB:2011 is
not in hand and may change these: to check. Related recommended values in clause 7.2: top deflection
h/50 (7.1) and cross-wind amplitude 0.10 x outer diameter for class 2 (table 7.1).

EN 1993-3-2 Annex A sets reliability classes 1 to 3 for chimneys by height and consequence, and the
partial factors on actions follow from the class (national annex may change them). Needed from Jan:
the class, or the client's specification that sets it.

### D5. Vortex shedding method (decided 2026-12-09, Jan)

**Decision:** the method the Belgian annex (NBN EN 1991-1-4 ANB) prescribes; if it leaves the choice
open, approach 2 for design with approach 1 alongside. **Checked** in NBN EN 1991-1-4 ANB:2010
E.1.5.1: only approach 2 (E.1.5.3) applies in Belgium; approach 1 is not applicable (E.1.5.2.6 and
E.1.5.2.7 remain normative). The ANB also replaces table E.6 by table E.9 ANB (Ka = Ka,max Kv with
Kv = 1 - 3 Iv), corrects E.17 for kp, and fixes rho = 1.25 kg/m3. So C1 uses approach 2 only.

EN 1991-1-4 Annex E gives two methods for the cross-wind amplitude: approach 1 (E.1.5.2) and approach 2
(E.1.5.3). The national annex may select one. Approach 2 is the usual one for steel chimneys with a low
Scruton number; approach 1 is often conservative at low Scruton number and unconservative at high.
Recommendation: approach 2 for design with approach 1 reported alongside, unless the annex fixes the
choice. Confidence 6/10 on what the Belgian annex says on this.

### D6. Structural damping (decided 2026-12-09, Jan)

**Decision:** design on the EN 1991-1-4 table F.2 value, with the vortex amplitude also reported at 1.5
and 2 times that damping as a sensitivity. **Checked** in table F.2 (the ANB does not change it):
unlined welded steel stack without external insulation 0.012, with external insulation 0.020. C1 has
external insulation, so the table value is 0.020; 0.012 is reported as the lower bound (0.020
confirmed by Jan, 2026-12-09).

Logarithmic decrement from EN 1991-1-4 Annex F table F.2 for the chimney type (welded or bolted, with or
without lining, insulation, liners). From memory and to be checked: about 0.012 for an unlined welded
steel stack, 0.020 with one liner, 0.030 with two or more liners. The value has a large effect on the
vortex-shedding amplitude and on fatigue; a damper or strakes change it. Needed: the chimney type from
the drawing, and whether a damper is fitted.

### D7. Temperature (decided 2026-12-09, Jan)

**Decision:** fy and E reduced with the EN 13084-7 values at the design shell temperature. **Checked**
in EN 13084-7:2012 tables 1 to 3. The pipe steel P235GH (EN 10217-2) is not listed; proposed: the
S235JR row (same strength class): fy = 169 MPa and E = 204 000 MPa at 170 °C (linear between 150 and
200 °C, and 150 and 250 °C), alpha = 12.1e-6 /K up to 200 °C. The flanges (P265GH) have their own row
(208 MPa at 170 °C). Shell temperature taken equal to the flue gas temperature (170 °C), which
is close for an externally insulated single wall.

Reduction of yield strength and modulus at the design shell temperature. Options: EN 13084-7 tables,
or EN 1993-1-2 table 3.1 (meant for fire, conservative at service temperatures). Needed: the flue gas
temperature, insulation and liner from the design data.

### D8. Corrosion allowance (decided 2026-12-09, Jan)

**Decision:** as proposed below. For C1 the allowance is zero (preliminary data), so new and corroded
thickness coincide and one set of runs covers both.

Proposed: strength, buckling and fatigue checks on the corroded thickness; natural frequencies and
vortex response on both the new and the corroded thickness (the frequency moves, and with it the
critical wind speed); masses on the new thickness.

### D9. Foundation (C1 decided 2026-12-09, Jan; general rule open)

**Decision for C1:** first runs with rigid guides and fixed support; a second variant with lateral
springs at each guide level from a simple estimate of the tower stiffness. The rule below for
self-supporting chimneys stays open until such a case comes up.

Proposed: the beam model gets a rotational spring at the base when the foundation stiffness is given
(EN 13084-1 asks for foundation rotation to be considered), otherwise a fixed base and a sensitivity
run with a spring. The anchorage of the bolts in the concrete (EN 1992-4) is out of scope unless Jan
wants it in: the tool gives the bolt forces and the bearing pressure on the grout.

### D10. Shell fabrication quality class (decided 2026-12-09, Jan)

**Decision:** quality class B. The C1 drawing specifies only EN ISO 13920 C/G and ISO 5817 C, so the
report has to state that the class B shell tolerances of EN 1993-1-6 (EN 1090-2) are required.

EN 1993-1-6 quality class A, B or C for the buckling checks. Needed: the class in the specification;
class B is a common default for welded chimneys (assumption, not checked).

### D11. Flange joints (decided 2026-12-09, Jan)

**Decision for C1:** hand check with a segment model including prying; bolts treated as not preloaded,
so bolt fatigue is checked on the full bolt force range. An FEA segment (M4) only if the hand check is
close.

Ring flanges with preloaded bolts: segment model (Petersen, Seidel) as hand check, with an FEA segment
as calibration if Jan wants one. Fatigue of the bolts on the bolt force including prying.

### D12. Seismic actions (decided 2026-12-09, Jan)

**Decision for C1:** screening check: a simple seismic lateral force to NBN EN 1998-1 ANB for the site
zone, compared with the wind forces at the supports; a full check only if it comes close. C1: zone 2, ag = 0.06 g, ground type C,
importance factor 1.4 (Jan, 2026-12-09).

In or out of scope. In Belgium the seismic action on a light steel chimney rarely governs over wind,
but it has to be stated.

## Case C1

### D13. Tower in scope (decided 2026-12-09, Jan)

**Decision:** pipe now, tower later: the pipe is checked first with the tower as stiffness at the
guides; the tower is taken up afterwards as its own block of work.

C1 is carried by a lattice tower (drawing 37348-038-002, not supplied). Options: (a) the pipe only,
with the tower as given lateral stiffness and imposed displacements at the guides; (b) the tower too
(EN 1993-3-1, lattice wind loads, members, connections, base and anchors). The topic of this project
is the chimney; (b) is a separate block of work.

### D14. Wind on the pipe inside the tower (decided 2026-12-09, Jan)

**Decision:** full exposure; no shielding by the lattice.

Full exposure of the pipe inside the lattice (conservative), or a shielding factor from the lattice
solidity. Recommendation: full exposure for the first runs, since the lattice is open (solidity
small) and the effect on the free top, which governs, is nil.

### D15. Spoilers (decided 2026-12-09, Jan)

**Decision:** the vortex spoilers on 37348-700-001 were carried over from another project and sit
inside the insulation, so they have no aerodynamic effect. They are left out of C1 entirely (no
credit, no mass, no drag; 24 plates of about 1.2 kg). The vortex check is for a bare cylinder at the
cladding diameter.

### D16. Guide play (decided 2026-12-09, Jan)

**Decision:** total play at every guide C-C at most 5 mm, radially and tangentially, with at least
1 mm radial clearance outward when cold (the head moves out about 0.8 mm at 170 C). Guide 2 stays.

With the drawn play (25 mm slot, 15 mm head: 10 mm) one guide can carry the load of its neighbours
(R4b, R4c): lug 21 out of plane at 1.76. At 5 mm total play R4c gives 14.6 kN (char) at guide 2 and
lug 21 at 0.92. Removing guide 2 was considered (lug 0.90 with 10 mm play) but drops f1 to 7.8 Hz and
brings the vortex criterion to 0.95. Open: local shell stress at the lug root (C1-R5) and tower
flexibility (C1-R3).

### D17. Guide layout and contact faces (decided 2026-12-09, Jan)

**Decision:** keep two guides per level (as drawn, 180 deg apart) with a small gap (D16: at most 5 mm
total), and no PTFE or other low-friction pads on the guide faces. Pad plate under lug 21 (Jan, decision
card): 10 x 300 x 400 proposed.

Basis: R5b (M3 MNA) shows the 8 mm shell at the lug root fails in tangential load without a pad (0.52); the
pad with a 20 mm lug gives 1.3 at 5 mm play (pad with the 15 mm lug 0.87). Vortex time-histories
(scripts/vortex_rand.py, vortex_seeds.py; calibrated on one Annex E method 2 case, table E.5 correlation):
with two guides and 5 mm play the cross-wind restraint is friction on the faces loaded by the along-wind
lean. Friction 0.3 or 0.15: quiet (fatigue at most 0.02); friction 0: impacts up to 48 kN and fatigue up
to 11. Four guides per level with small tangential play was considered and set aside. Lug 21 thickness 20 mm
(Jan, 2026-12-09). Fatigue categories and gamma_Mf at the lug root: D18.
Open: sizes on the drawing.

### D18. Fatigue partial factor and lug root categories (decided 2026-12-10, Jan)

**Decision:** the most conservative choices (Jan): gamma_Mf = 1.25, the highest value of table 3.1 ANB of
NBN EN 1993-1-9 ANB:2010 (safe life, not damage-tolerant, poor access), for every fatigue check of C1; at the
guide lug root, category 36* for the weld root (table 8.5 detail 3, used as 36) and 63 for the lug toe,
although table 8.5 detail 1 gives 80 (l about 30 mm), so that ISO 5817 level C on the drawing stays valid
(EN 1090-2 7.6.2: up to 63 with C63, above 63 B90).

Basis: LOG 2026-12-10. EN 1993-3-2 9.5 refers gamma_Mf to EN 1993-1-9 table 3.1; 9.3(2) (one category lower
with a corrosion allowance) does not apply to C1 (D8).

### D19. Lug toe category 80 with weld quality B90 (decided 2026-12-10, Jan)

**Decision:** replaces the toe part of D18. The lug 21 toe is checked on category 80 (EN 1993-1-9 table 8.5
detail 1, l about 30 mm), and the lug-to-pad fillet welds are specified to ISO 5817 level B90 on the drawing
(EN 1090-2 7.6.2, categories above 63 up to 90). gamma_Mf 1.25 and the weld root on 36 (36*) stay as in D18.
The seed study at mu 0.15 is extended to seeds 1-20 (LOG 2026-12-10).

### D20. M2 geometry of the bottom part (decided 2026-12-10, Jan)

**Decision:** the M2 shell model (R5, R6) keeps three geometry assumptions, agreed by Jan: door opening
400 x 600 mm (taken from the 520 x 720 cover), inlet outline measured from drawing 37348-700-001, duct and
door frame not modelled. Pad pos 20 under the B-B brackets: envelope 322 mm high by 276 mm chord, at
least the pipe thickness, 8 mm, from 36 mm below the base plate to 36 mm above the gusset tops (Jan,
2026-12-10; the BOM 152 x 130 is superseded).

### D21. Support B-B closed to the pad (decided 2026-12-11, Jan)

**Decision:** the base plate pos 18 of each B-B bracket is extended from r 520 to the pad pos 20, its inner edge
cut to the pad, joined to the pad by a double fillet weld a = 8 mm, and the gussets pos 19 are welded to it over
their full length (proposal A, sketch bb_proposal_A.png in the project files). Plate 12 mm, gussets 10 mm,
bolts 4 x M16 8.8 unchanged.

Basis: LOG 2026-12-11. The drawn bracket fails in fatigue under any guide contact (gusset free edge and plate
inner edge bend out of plane); with A every weld toe passes (Miner at most 0.24, category 90) and the new weld
root passes with a = 8 (0.38, category 36); a 5.6 fails (2.4). The throat equals the pad thickness: welding
procedure to suit.

## Working assumptions in R4 (Claude, 2026-12-09; open to change by Jan)

- cs cd = 1.0, although Annex B gives 0.97 for C1: the pipe does not have the shape of figure 6.1 and the
  free top dominates, so the reduction is not taken.
- cf = cf,0 with psi_lambda = 1 (end effect ignored; table 7.16 ANB not read); roughness k = 0.2 mm for the
  aluminium cladding (galvanised steel in table 7.13). The cf,0 expressions of figure 7.28 are written from
  memory of EN 1991-1-4/A1 and must be checked.
- Ground level at the bottom of the pipe (z_ground = 0) for qp; cdir = 1 for every direction.
- gamma_M0 = 1.0, gamma_M1 = 1.1, gamma_M2 = 1.25, gamma_Mf = 1.35 (recommended values; NBN EN 1993-3-2 ANB
  not in hand). gamma_Mf superseded by D18 (1.25).
- Meridional buckling by EN 1993-1-6:2007 with Cx = 0.6 (long cylinder, Cxb = 1); the 2025 comparison is not
  possible yet because shell-buckling covers medium-length cylinders only.
- DN700 PN10 bolt circle 840 mm, 24 x M27 (EN 1092-1, from memory).

## Case C2 (open, proposed 2026-12-11)

Recommendations are Claude's; nothing is decided until Jan answers.

- **D60 (was D21 on the C2 branch). Material.** 1.4307 to EN 1993-1-4 table 2.1: hot-rolled plate fy 200 MPa (cold-rolled strip
  up to 8 mm 220), E 200 000 MPa, density 7900 kg/m3. Recommended: 200 MPa for every course
  (conservative, product form unknown). EN 1993-1-6:2007 has no rules specific to stainless; the
  buckling checks use fy and E as for carbon steel, which the report states. Confidence 6/10.
- **D22. Damping.** Table F.2 welded stack without lining or insulation, delta_s = 0.012, with the
  1.5 and 2 times sensitivity of D6.
- **D23. Ribs.** NBN EN 1991-1-4 ANB:2010 E.1.6 (1) (non-contradictory addition, figure E.7 ANB) covers them:
  four vertical ribs at 90 deg projecting 0.09 b, on segments 0.75 b to 0.9 b long turned 30 deg from segment to
  segment, on the top third, reduce the vibrations "by about 3 to 1"; along-wind cf = 1.4 in the rib zone. C2 fits
  (235 = 0.09 x 2610, 2000 mm courses = 0.77 b, ribs on the top 20 m of 55). Jan 2026-12-11: start without vortex
  credit. R3 reports both (no credit; amplitude / 3) and uses cf = 1.4 in the rib zone.
- **D24. Ground level.** The base at +5000 is taken 5 m above the terrain, so qp is evaluated from
  z = 5 m to 60 m.
- **D25. Gust factor (decided 2026-12-11, Jan).** Annex B with delta = delta_s + delta_a (F.18) for design; the
  figure D.3 ANB variant (delta_s only) reported alongside as the conservative bound. Background: Annex B procedure 1 (ANB 6.3.1). Was open: with the aerodynamic damping of (F.18)
  (delta_a 0.087, cs cd 0.97) or without it, as figure D.3 ANB was drawn (delta 0.012, cs cd 1.33). R3 is
  run both ways; meridional buckling passes with delta_a (0.88) and fails without (1.19).
  Figure D.3 ANB reproduced (terrain II, 11 points read off the chart, LOG 2026-12-11): Annex B with delta = 0.012
  alone and n1 = 1000 b / h^2 (F.3) gives the chart values within 0.01; with any delta_a the values fall to
  0.92-1.02. So the chart leaves the aerodynamic damping out (it could not include it: no mass per metre is assumed).
- **D26. Bolts and chair.** Grades and gusset count are not on the drawing. Needed from Jan, or
  assumed: flange bolts A2-70, anchors 8.8, two gussets per anchor (112).
- **D27. Seismic.** Left out (not raised by Jan); wind governs a 32 t steel stack in Belgium.

## Case C3 (open, proposed 2026-12-11)

Recommendations are Claude's; nothing is decided until Jan answers. Numbered from D28 because D21 was used
twice; C2's material decision is now D60 (see Numbering at the consolidation).

- **D28. Basis.** As C1 and C2 unless Jan says otherwise: D1 first generation, D2 Belgian annexes, D3 EN 13084
  as gap-filler, D4 class 2, D5 approach 2, D10 class B, D11 bolts not preloaded, gamma_Mf 1.25 (D18), D25
  Annex B with aerodynamic damping (figure D.3 ANB as bound).
- **D29. Damping.** Table F.2 has rows for lined steel stacks (values recalled, to check against the table: brick
  or refractory liner about 0.07, gunite about 0.03, against 0.012 unlined). Recommended: the row for the actual
  lining, with the unlined 0.012 reported as a lower bound, since a cracked or loose lining gives less. Confidence 5/10.
- **D30. Lining.** Mass in, stiffness out (the refractory does not act with the shell). Its mass lowers f1 and
  raises the Scruton number, so both the vortex check and the frequency depend on it.
- **D31. Material and temperature.** P265GH, EN 10028-2, fy by thickness (265 MPa up to 16 mm). Shell at 60 C:
  no reduction of fy or E (EN 13084-7 tables start at 100 C, to check). Strength, buckling and fatigue on the
  corroded thickness, frequency and vortex on both (D8).
- **D32. Pressure and joint factor.** 12.5 kPa gives hoop stress about 0.0125 x 890 / t (2 MPa at 6 mm): small.
  Recommended: check the hoop membrane stress against 0.85 fy (the joint factor applied as in EN 13084-7), and
  leave the pressure out of the buckling checks (its meridional tension helps; a draught can turn it into suction).
  Confidence 5/10 on where the 0.85 applies.
- **D33. Strakes.** Helical strakes on the top 5.67 m only (16 % of the height; Annex E credit assumes the top third,
  recalled). Recommended: no vortex credit, drag on the strake zone with the strake outer diameter.
- **D34. Ladder.** Drag of the ladder added to the shell (cf and area per EN 1991-1-4 7.7 or lattice rules), its
  mass in; no effect on the vortex check assumed.
- **D35. Toughness.** K13 screened at -20 C to EN 1993-1-10 table 2.1 (P265GH is impact tested at -20 C, recalled).

## Case C4 (open, proposed 2026-12-11)

Recommendations are Claude's; nothing is decided until Jan answers. Numbered from D36 because D21-D35 are used on
the C2 and C3 branches.

- **D36. Basis.** As C1 unless Jan says otherwise: D1 first generation, D2 Belgian annexes, D5 approach 2, gamma_Mf
  1.25 (D18). Reliability class 3 (data sheet note 10, not 2 as in C1). The data sheet names EN 13084-7 as the code;
  for the strake question it changes nothing (the vortex and ovalling criteria are those of EN 1991-1-4 Annex E).
  Wind: the client's rule is not in hand; vb0 25 m/s and terrain II assumed, terrain 0 to III reported.
- **D37. Damping.** Table F.2 welded steel stack without lining or insulation, 0.012 (D22). The criterion that decides
  the strake question does not depend on damping; the amplitude would, if the criterion failed.
- **D38. Lateral stiffness of the structure.** Not given. Bending vortex shedding is out of range with rigid supports
  (screening: f1 4.6 Hz), but a soft structure at the guide lowers f1. Recommended: run with rigid supports and with
  lateral springs at the guide and support, and state the minimum guide stiffness for which the criterion holds as a
  requirement on the structure; Jan gives the structure stiffness instead if it is known. Confidence 7/10.
- **D39. Wall thickness.** Vendor's choice. Bending f1 hardly depends on it (thin tube, no added mass); ovalling does.
  Recommended: 5, 6, 8 and 10 mm screened, design on the thickness Jan intends.
- **D40. Ovalling.** The ovalling criterion fails for every thickness from 5 to 10 mm (screening: vcrit,ov 12 to 24
  m/s against 1.25 vm about 42 m/s). EN 1991-1-4 gives only the criterion. Options: (a) stiffening rings (one at the
  open top, more along the free 22.5 m), sized so that ovalling is suppressed; (b) ovalling stresses and fatigue
  without rings; (c) helical strakes, which also stop the shedding that drives ovalling. Recommended: (a), rings are
  the usual answer for a thin open-topped stack and the data sheet allows "rings". The ring sizing rule (source) is
  still to be chosen with Jan (CICIND model code or EN 13084 practice, not in hand). Confidence 5/10.

## Case C5 (working assumptions for the screening, Claude 2026-12-11; none confirmed by Jan)

- **D41. Shell material.** S235JRG2 (fy 235, t <= 16), E 210 000, as every BOM item; shell plates are not in the BOM.
- **D42. Site.** Belgium, NBN ANB; vb,0 26 m/s, terrain II, base at grade (z_ground 0), as C2. Terrain changes the
  vortex cycle count (E.10) but not the verdict: N 9e6 (IV) to 1.3e8 (0).
- **D43. Damping.** Table F.2 welded unlined stack, delta_s 0.012; aerodynamic damping (F.18) in the gust factor
  (D25), no-delta_a run as the bound.
- **D44. Process.** No temperature or corrosion allowance (not on the drawing); the water outlet suggests a wet flue.
- **D45. Anchors.** The beam check counts only the 36 new M30 S235 rods; a second hand check adds the 24 existing
  M36 (rigid plate, linear distribution). Concrete and bond (EN 1992-4) not checked.
- **D46. Bolted flanges.** Not preloaded (galvanised, spring washers): the full moment range goes into the bolts.
- **D47. Vortex.** Method 2 with the ANB changes (D5), no reduction (nothing drawn), all cycles in one plane.

## C7 working assumptions (proposed 2026-12-11, not agreed)

- **D48. Material.** A312 TP304L tube fy 170 MPa (ASTM minimum), E 200 000 MPa, density 7900, at 20 C until a
  temperature is given; plates 1.4307 fy 200. Buckling with fy and E as carbon steel, as D60 (C2).
- **D49. Site (Jan, 2026-12-11).** Belgium, NBN ANB, vb,0 25 m/s, terrain II; pipe base at grade (assumed).
- **D50. Damping.** Table F.2 welded, no lining or insulation, delta_s 0.012 (D22); 1.5 and 2 times as sensitivity.
  The guides may add friction damping; not counted.
- **D51. Process (Jan, 2026-12-11).** No insulation; room temperature for now; no corrosion allowance; a wet flue (water outlets).
- **D52. Ribs.** Vortex reported without credit and with the ANB E.1.6 factor 3 (Jan's view after C2: the factor is
  conservative as a procedure when the rib geometry meets the ANB). The geometry meets 0.09 b and 0.75-0.9 b; the
  extent (top 3 m of a 6 m free end, not the top third of a stack) is the point to judge.
- **D53. Base and guides.** Base pinned (four M20 on a 15 mm plate), rigid-pinned as a bound; guides rigid lateral
  supports in M0, tower stiffness as springs in a second run; guide play unknown (C1 used 5 mm, D16).
- **D54. Flanges.** Bolts not preloaded (no torque on the drawing, PTFE gasket): full stress range in the bolts (D46).
- **D55. Vortex modes.** Method 2 on every mode up to vcrit 1.25 vm: the free-end mode and the span modes between
  guides, all cycles in one plane.

- **D59. C7 tower flexibility (Jan agreed the run 2026-12-12).** The tower 37466-032-002 is in M0 as an equivalent
  Timoshenko cantilever fixed at its base (beam.py [tower]): EI from the four legs SHS 150x150x6.3 at 2500 c/c, shear
  stiffness from one diagonal SHS 80x80x4.5 per 2995 mm panel on two faces, BOM mass less platform (1229 kg at 6.0 m)
  and the six pipe supports, tied to the pipe at the three guides (rigid locally). Not modelled: anchor stretch and
  foundation rotation, bolt slip in the bracing and leg splice, local flexibility of the guide frames (UPN 140, their
  orientation unknown), guide play, wind on the tower. Variants: legs at 2350 (outer size), bracing at half
  stiffness, guide links 5 and 1 kN/mm. D58 applies (code-literal verdict).

## All cases: vortex method (Jan, 2026-12-12)

D56 and D58 were taken in the C7 thread and D57 in the Annex G thread; they apply to every case.

- **D56. Vortex method: calibration and fatigue relaxations (Jan, 2026-12-12; all cases). Superseded by D58.** Standard method from now:
  approach 2 with the ANB as before (code row kept), amplitude divided by max(1, lambda_k), the characteristic (5 %,
  EN 1990 D.7.2) bias by Scruton band on 23 measured chimneys (`vortex.calibration_factor`: 1.285 for Sc 1.5-2.5,
  1 otherwise); fatigue with Rayleigh amplitudes (rms y_max / kp) where kp > 2 and Miner x 0.7 for wind directions.
  Rib factor 3 reported beside it (D52). The char95 warning (Sc >= 2.5, lambda_k < 1) stays in the output.
- **D57. Second-generation EN 1991-1-4 not adopted (Jan, 2026-12-12; all cases).** Stay with the first generation
  (EN 1991-1-4:2005 with NBN ANB:2010, D1) and its code-literal vortex verdicts (D58, which supersedes D56).
  EN 1991-1-4:2026 Annex G is kept as a reported comparison only
  (variants G2026* in selfsupporting.py, docs/EN1991-1-4-2026-annexG.md); its low-turbulence clause G.5.4 (3) is
  not taken over. Revisit when the Belgian annex to the 2026 edition appears (first generation withdrawn by 2028-03).

- **D58. Vortex method: code-literal (Jan, 2026-12-12; all cases; supersedes D56).** The verdict is EN 1991-1-4:2005
  approach 2 with NBN ANB:2010 as written: peak amplitude without calibration, all N cycles at y_max in one plane.
  The calibration (`vortex.calibration_factor`), Rayleigh amplitudes (kp > 2) and the wind-direction factor 0.7 are
  reported as sensitivity variants only (selfsupporting.py `vortex_variants`), beside the rib factor 3 column (D52).
  Numbered after D57 on claude/project-thread-w2dkg4 (second generation not adopted).
