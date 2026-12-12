# Cases

Each case by its document and drawing numbers and its parameters, never by client or site name. The
parameters a case needs are listed in `docs/PLAN.md` ("Parameters of a case"); the case file itself
goes in `cases/<id>.toml` once the format is agreed. Client drawings are not in the repository.

| Id | Source documents | Status |
|---|---|---|
| C1 | 37348-700-001 rev 00 (chimney), 37348-038-001 rev 00 (assembly in tower) | R1-R6 done; B-B closed (D21); open: R3 spring variant, tower (D13), final design data |
| C2 | BR 16174 AA rev 4 (layout, 2000; plot 2014) | R1-R4 done; blind verdict (failure) matches the known outcome |
| C3 | elevation sketch (no number) and design data from Jan, 2026-12-11 | quotation; strake question answered (strakes or damper needed), details not given |
| C4 | data sheet C2RO-FEL3-255-DS-034 rev 2 | closed 2026-12-11: past quotation, Jan's answer (no strakes, top ring) agrees with the screening |
| C5 | RF 19344 AA rev 1 (general arrangement, 2003; plot 2014) | existing (about 2003); original note rev 0 2002-12-17 compared; S1: fails on vortex (D58); client note written 2026-12-12 |
| C6 | calculation note RN-13-089-001 rev 0 (2013); drawing TC29286AA not in hand | R1-R3 done; passes for vortex with the rib credit, flange bolts need preload |
| C7 | 37466-700-001 rev D (pipe, as built 2026-11-27), 37466-032-002 rev 02 (tower) | closed 2026-12-12: acceptable with the ANB rib credit (buckling 0.40; 1.18 without) |

## C1: flue stack Ø711 carried in a lattice tower

Read from the two drawings on 2026-12-09. Values marked (?) are read off the drawing scale or
inferred and must be confirmed; nothing here has been checked against design data, which has not
been supplied.

**Arrangement.** Not a self-supporting chimney: a single-wall flue pipe carried inside a square
lattice tower of 2000 x 2000 mm (tower drawing 37348-038-002, 5972 kg, not supplied). The tower is
built in two sections of about 12.0 m (12003 and 12000 mm). The pipe rests on a fixed support
("vast afsteunpunt", detail B-B, two brackets) on a frame low in the tower, is guided laterally by
brackets ("crochet", detail C-C, two per level) at three higher levels, hangs 2.48 m below the support
with the inlet and the maintenance door, and stands free above the top guide for 4.26 m plus a 90
degree elbow with a conical outlet (about 1.56 m high above the top flange, outlet 1075 mm off the
axis).

**Shell.** Welded tube Ø711.2 x 8 mm, EN 10217-2 P235GH, four lengths of 5985 mm plus a bottom part
(4999 mm with the inlet branch, and 1024 mm) and the elbow. Total height 30 580 mm. Butt-welded
splices (detail E) except at the flanged joints.

**Flanges.** EN 1092-1 type 01A, DN700 PN10, P265GH, five flanges and two gaskets (3 mm), studs M27
A2-70 (48) with nuts: two bolted joints, at z = 5.02 m and about 17.07 m, and one flange at the top
(elbow, ?). The other shell joints are butt welds.

**Openings.** Inclined inlet branch below the fixed support (between about 1.0 and 2.4 m (?));
maintenance door (drawing 37348-700-050, 35 kg) at about 1.0 m; bottom closed by a 12 mm stainless
plate (1.4307).

**Supports.**

- Fixed support B-B: two brackets of 12 mm and 10 mm plate (pos 18, 19) on 5 mm pads (pos 20), at
  about z = 2.49 m above the bottom; 520 mm from the axis to the bearing face.
  Design change (D21): base plate extended to the pad pos 20 and joined to it by a double fillet a = 8 mm,
  gussets welded to the plate over their full length; pad pos 20 322 x 276 x 8 (D20).
- Guides C-C ("crochet"), two per level at 180 deg on the X1 plane, three levels (six sets). On the pipe:
  radial lug pos 21 (15 mm, 145 mm stand-off, about 270 mm along the axis, 4.6 kg) with T-head pos 22
  (15 mm, 270 x 100). On the tower: 8 mm plate pos 23 (170 wide, 4 x M12x60 8.8 to the tower beam),
  10 mm gusset pos 24, the head held in a slot of 25 mm spacers pos 25 and 10 mm lips pos 26
  (4 x M12x40 8.8). All plates S235JR; fillet welds a = 0.7 t_min unless shown (shell-lug a = 5.6 mm);
  weld quality ISO 5817 C. Radial play assumed 10 mm (25 mm spacer, 15 mm head), tangential play
  not dimensioned. One guide per level is on a tower cross beam, the other on the frame edge beam
  (038-001 section C-C); the tower side beyond the M12x60 bolts is part of the tower check (D13).
  Design changes (D16, D17): total play at most 5 mm, no PTFE on the faces, pad 10 x 300 x 400 under
  lug 21, lug 21 20 mm thick (Jan); lug-to-pad welds ISO 5817 B90 (D19).
- Levels, z from the bottom of the pipe (from 700-001 and 038-001 dimensions, checked against the
  drawing scale to about 0.1 m; Jan: "guide levels as on the drawing", 2026-12-09):

  | Support | z (m) | Restrains | Source |
  |---|---|---|---|
  | B-B fixed support | 2.482 | vertical and lateral | 700-001 (2482) |
  | guide 1 | 12.627 | lateral, slides vertically | 038-001 (+10145) |
  | guide 2 | 16.606 | lateral, slides vertically | 038-001 (+3979) |
  | guide 3 (tower top) | 24.770 | lateral, slides vertically | 700-001 top flange 29.029 - 4259 |
  | top flange (elbow) | 29.029 | free | 700-001 (5017 + 33 + 4 x 5985 + 33) |
  | top of elbow | 30.580 | free | 700-001 |

  Spans 10.15, 3.98 and 8.16 m; free top 4.26 m plus the elbow. Thermal growth from the fixed support
  to the top flange at 170 °C is about 51 mm, taken up by the sliding guides.

**Attachments.** Insulation with cladding over the full height (thickness not dimensioned),
insulation support rings at 2500 mm centres, lightning conductor (detail D), lifting lugs at the
flanges (detail G) and top stiffeners added in rev 00. The vortex spoilers shown on the top 2.9 m
(24 plates 60 x 5 x 490 mm, rows V1 to V3) are left out: carried over from another project and inside
the insulation (D15).

**Masses.** Chimney 6312.6 kg according to the bill of materials on 700-001 (6319.3 kg on 038-001),
tower 5971.9 kg. The 700-001 total includes about 1 120 kg of insulation at 140 kg/m3 (Jan).

**Elbow.** Centreline radius 1087 mm (Jan, from 700-001); the bend ends 1075 mm from the axis with a
bevelled outlet beyond it, taken as 40 kg (assumed). Elbow and outlet 347 kg (with insulation at 140 kg/m3), centroid 738 mm above
and 474 mm off the top flange. f1 of the free top depends strongly on it.

**Fabrication.** EN ISO 13920 class C/G, ISO 5817 quality level C, weld throat a = 0.7 x the thinnest
plate unless shown.

**Design data (preliminary, from Jan and the project's site information, 2026-12-09).**

| Item | Value |
|---|---|
| Country, annexes | Belgium, NBN EN ... ANB (D2) |
| Reference level | ±0.000 at 28 m above sea level |
| Wind | vb,0 = 25 m/s, terrain category II, prevailing wind from south-west |
| Ambient temperature | minimum -18 °C, maximum +38 °C (average winter 0 °C, summer 20 °C) |
| Seismic | zone 2, ag = 0.06 g, ground type C, ductility class low, q = 1.5, importance factor 1.4 (Jan) |
| Spectrum (elastic, 5 %) | ground C: S = 1.15, TB = 0.2 s, TC = 0.6 s, TD = 2.0 s; ground D: S = 1.35, TB = 0.2 s, TC = 0.8 s, TD = 2.0 s |
| Flue gas | 170 °C; pressure negligible |
| Corrosion allowance | none |
| Design life | 50 years (EN 1990 working life category 4) |
| Inlet duct loads | none for now |
| Insulation | 100 mm at 140 kg/m3 (35.7 kg/m on Ø711.2; drawing value, chosen by Jan over the 80 kg/m3 of the design data) |
| Cladding | aluminium 0.7 mm (5.4 kg/m); outer diameter 912.6 mm, used as the aerodynamic diameter |
| Steel pipe | 138.7 kg/m (Ø711.2 x 8, 7850 kg/m3) |

Snow and rain from the same site information do not act on the pipe (only on the elbow outlet, negligible).

**Still needed:** the tower drawing 37348-038-002 for the stiffness estimate (D9), and final design
data to replace the preliminary values.

## C2: self-supporting stack Ø2600, 55 m, stainless (existing design)

Read from layout drawing BR 16174 AA rev 4 on 2026-12-11. Purpose (Jan, 2026-12-11): a blind check of
an existing design whose verdict Jan knows, to validate the tool. The expected verdict is not to be
asked or recorded before the checks are done. Values marked (?) are inferred.

**Arrangement.** Free-standing cantilever, 55 000 mm from the base plate underside to the top, fixed
by a base flange on a ring on a concrete structure; the base is at +5000 (drawing: "support height of
the stack 5 m"). The check stops at the base flange (Jan). No flue gas temperature above ambient, no
corrosion allowance (Jan). Wind on the drawing: old NBN class 2; for the check terrain II, vb,0 = 26 m/s (Jan).

**Shell.** Inside diameter 2600 constant (thickness steps outward), 1.4307 (304L), courses of 2000 mm
except the two bottom courses (1461.5). Four parts with flanged joints. Course thicknesses, bottom up:

| Part | Length (mm) | Courses (t in mm, bottom up) | Weight on drawing (kg) |
|---|---|---|---|
| 1 | 14 968 | 2 x 1461.5 at 15, then 2000 at 12, 12, 12, 12, 10, 10 | 13 550 |
| 2 | 14 016 | 2000 at 10, 10, 8, 8, 8, 8, 6 | 8 150 |
| 3 | 14 011 | 2000 at 6, 6, 5, 5, 5, 5, 5 | 5 500 |
| 4 | 12 005 | 2000 at 5 (6 courses) | 4 500 |

Total 31 700 kg on the drawing. Shell alone from these thicknesses (7900 kg/m3) 27.8 t; the rest is
flanges, base, gussets and ribs, which is consistent per part (check 2026-12-11).

**Ribs (vortex spoilers).** Vertical plates 1950 x 235 x 5, four per course at 90 deg, each course turned
30 deg from the one below, on the top 10 courses (about z 35-55 m, ?). About 18 kg each, 0.72 t in all.

**Flanges** (pairs, welded to the shell with fillets inside and outside, 1.5 mm from the shell
outside; gussets between bolts, 150 high):

| Joint | z (mm, ?) | Flange ID / OD x t | Bolts | Gussets |
|---|---|---|---|---|
| 1-2 | 14 968 | 2623 / 2863 x 35 | 64 x M36, holes 39, at 60 from OD | 10 mm, fillet a7 |
| 2-3 | 28 984 | 2615 / 2855 x 25 | 64 x M27, holes 30, at 60 from OD | 8 mm, a5 |
| 3-4 | 42 995 | 2613 / 2813 x 20 | 64 x M24, holes 27, at 50 from OD | 6 mm, a5 |

Bolt grade not on the drawing.

**Base.** Chair: base plate 35 mm, top ring 30 mm, gussets 15 mm and 250 high, fillets a10.5;
56 x M48 anchors on bolt circle 2970, holes 54. Plate width 300, ring 268.5 from the shell outside.
Number of gussets and anchor grade not on the drawing. Bottom open to the support structure (no inlet
in the shell, ?).

**Nozzles.** 6 x DN100 PN10 (Ø114.3 x 6.02, 150 long, no pad): N1-N4 at 1000 mm; N5, N6 at 135 and
225 deg, 5550 mm on the elevation but 12 500 in the nozzle table (revised): conflict, not relevant to the
global checks. Earthing lug, lifting lug at 54 700, nameplate.

**Fabrication.** Butt welds X or V; visual inspection only, no radiography; pickled and passivated.

## C3: self-supporting stack, inside diameter 1780, 36.15 m, P265GH, refractory lined

Read on 2026-12-11 from an elevation sketch without document number and the design data Jan gave in the
thread; site basis from a client specification page (section 4.3 Wind). Values marked (?) are read off the
sketch or inferred.

**Design data (Jan).**

| Item | Value |
|---|---|
| Inside diameter | 1780 mm (steel shell, ?: the sketch marks "1750 B.D." at the top) |
| Height | 36 150 mm, base at +5.750 (at grade, ?) to top +41.900 |
| Parts | 2, joined by bolted flanges (joint level not on the sketch) |
| Material | P265GH |
| Corrosion allowance | 1.5 mm, inside |
| Design temperature | shell -20 to +60 C; flue gas 471 C, shell held at 60 C or less by the refractory lining |
| Internal overpressure | 0.0125 MPa (12.5 kPa) |
| Weld joint factor | 0.85 |
| Ladder | over the full height |
| Wind | EN 1991-1-4, terrain I, vb,0 = 25 m/s, cdir = 1, cseason = 1 |

**Sketch.** Top 5.670 m marked "verhoogd" (raised), with helical strakes (three starts, ?) over that part;
the years 1957 and 1975 beside it suggest an existing stack raised in 1975 (?). Side inlet at about 9.3 m above
the base (dimension 9322, ?), a small door near the base, a base pedestal 150 high (?), and a mark that may be
the flange joint between the inlet and the base (?).

**Jan 2026-12-11.** New stack like the sketch (quotation), not blind; shell 10 mm over the full height; lining 80 mm
at 450 kg/m (read as kg/m3); question only whether strakes are needed, so no strakes assumed. Case file `cases/C3.toml`.

**Missing for the full checks.** Shell thickness per course (new, before the 1.5 mm allowance), part lengths and the
flange level, flange and bolt details, base (chair or plate, anchors), lining thickness, density and how it is
held, strake geometry (height, pitch, starts), inlet and door sizes and levels, ladder type and mass, and the
foundation (rigid or a rotational stiffness).

## C4: stainless stack ID 3000 carried by a structure, strake question

Read on 2026-12-11 from data sheet C2RO-FEL3-255-DS-034 rev 2 (13 pages; sketch on page 13; file outside git).
Quotation case: Jan's only question is whether strakes or other vortex measures are required. Case IDs C2 and C3
are used on other branches; C4 is numbered after them. Case file `cases/C4.toml`.

- **Shell.** Stainless 1.4306, inside diameter 3000, length 29 000 (flange to top), open top. Wall thickness is the
  vendor's choice and not given. No lining and no insulation are specified (fields blank). Corrosion allowance 0.
- **Supports (sketch).** Bottom flange (EN 1092-1) to a GRP duct of 11 000 that hangs below it (285 kg/m, about
  2900 kg, note 6). Support point (brackets) 1000 above the flange, about 32 m above ground; guide support 5500 higher;
  22 500 free above the guide; top about 60 m above ground. The structure carrying them is not described.
- **Process.** Dedusted off gas (air with 5-19 % water); design +120 / -17 C (operating 40-77 C), +20 / -10 mbar.
- **Basis on the data sheet.** Code EN 13084-7; tolerances EN 13084-7, EN 1993-3-2, EN 1090-2; EN 1993-3-2 reliability
  class 3, EXC3 (note 10); wind to a client technical rule (not in hand); seismic EN 1998-6, zone 1, ground D.
- **Attachments.** Nozzles DN 50-125 about 2 m above the guide; platform clips; aircraft warning light (on hold);
  optional personal protection mesh guard. Page 5 lists "spiral protrusions or rings for vortices (to be designed by
  vendor)" among the external attachments: the client's data sheet already expects one or the other.

## C5: self-supporting stack ID 2000, 48 m, S235 (general arrangement only)

Read from RF 19344 AA rev 1 (2003-01-06) on 2026-12-11. Jan's question: is the design acceptable, and what else
is needed. No design data; values marked (?) are inferred. Case numbers C3 and C4 are on their own branches.

**Arrangement.** Free-standing cantilever, 48 000 mm from the base to the top, three parts joined by bolted
flanges at +15 010 (section C-C) and +31 030 (B-B). Base chair (detail D) on an existing base plate on concrete.
No strakes, ribs, damper, lining or insulation drawn. Bottom 3.2 m is a cone (skirt, "jupe") with a door (F,
+850) and four vent nozzles (E, +3200); a water outlet (C, DN100, +3482) and a floor at about +3200 (?) suggest a
wet flue. Large inclined existing inlet ("entrée existante", D, +5874, about 30 deg to horizontal; shell cut-out
roughly 2 m high (?), width not dimensioned) with two bands above and below it (not in the BOM). Analyser nozzles
A, B DN100 at +17 800.

**Shell.** ID 2000 constant, inside faces aligned at the thickness steps (weld details). Cone 0-3200, 15 mm,
apex angle 9.61 deg (outside diameter about 2568 at the base); 10 mm from 3200 to 17 010; 8 mm from 17 010
to the top. Courses of 2000 mm. Rings: flat 80 x 8 at +22 020 and +38 040, flat 100 x 15 at the top. Shell
plates are not in the BOM; taken as S235JRG2 like every other part.

**Flanges.** Pairs of 25 mm rings, 150 wide (BOM pos 13, 14, segments 1704 x 150), gussets 450 x 150 x 15
(pos 3, 7, 8) between bolts, fillets 5.5. C-C: 2024/2324, 36 x M24 8.8 on 2174. B-B: 2020/2320,
24 x M24 8.8 on 2170. Bolts galvanised DIN 931 with spring washers: not preloaded (?).

**Base (detail D).** Base plate 25 mm, 2900 x 2000 ring (pos 15), on the existing base plate. Outside:
gussets 15 x 310 x 201 (pos 10, 35 + pos 9 30 mm tipping lug), 36 new chemical anchors M30 threaded rod
DIN 975 S235JRG2 on 2750, 300 embedment. Inside: gussets 15 x 300 x 238 (pos 11, 48), 24 existing anchors M36
on 2250 (grade unknown). Top ring flat 100 x 15 (pos 12, 9000 long). Fillets 5.5 (gussets) and 10 / 10.5.

**Masses.** M0: 23.3 t (shell, flanges, rings). No total on the drawing.

**Fabrication.** Fillet a = 0.7 t_min; butt welds V 60 deg with 2 mm root; no inspection level stated.

## C6: self-supporting flare stack, 42.4 m on a 2.15 m plinth, cone base (from a calculation note)

Built 2026-12-11 from calculation note RN-13-089-001 rev 0 (2013) alone, for its review; the drawing TC29286AA is
not in hand. Levels read off the note's tables to about 0.5 m (`cases/C6.toml`, generated with nominal thicknesses;
`cases/C6c.toml` the same with 3 mm corrosion off every thickness).

| Item | Value |
|---|---|
| Shell | S235JR; cone 0-5.4 m as five 1.08 m pieces D3436/3050/2663/2276/1890 x 15; D1530 x 15 to 17.1 m; D1030 x 15 to 23.1 m; D1024 x 12 to 28.1 m; D1020 x 10 to 40.1 m; D920 x 10 to 42.365 m |
| Density | 8242.5 kg/m3 (7850 x 1.05, as the note); ladder 35 kg/m; seven platforms 465-931 kg at 4.85-38.82 m (drawing level - 2150) |
| Flange | 35 mm, 28 x M30 8.8 on 1199, z 20.43 m (drawing +22580) |
| Base | 36 x M42 4.6 on 3800, chair plates 30 mm |
| Ribs | vertical ribs on the D1020 part, 28.1-40.1 m (b 1.20, cf 1.40 in the note); tip without ribs |
| Basis | vb0 26, terrain II, delta_s 0.012, life 30 years (as the note); gamma_Mf 1.25; corrosion allowance 3 mm |

## C7: flue pipe Ø609.6 standing in a lattice tower

Read from the two drawings on 2026-12-11 (`cases/C7.toml`). Same family as C1 (same supplier's tower-and-pipe
arrangement), not a self-supporting chimney. Values marked (?) in the case file are read off the scale or assumed.

**Arrangement.** Pipe 24" Sch 10S (Ø609.6 x 6.35), ASTM A312 TP304L welded, five spools (5985, 6003, 6000, 6003,
5985 mm) on a 15 mm base plate: total 30 006 mm. It stands on its own base plate 800 x 800 x 15 (A240-304L) on
4 x M20 A4-70 rods, and is guided laterally by a square lattice tower 2500 x 2500, 23 980 mm high, in two sections
of about 12 m (legs SHS 150x150x6.3 S355J2H, bracing SHS 80x80x4.5, frames UPN 140, sampling platform at 6.0 m,
1229 kg). Six pipe guides ("support cheminée", 37466-032-160, 26 kg each, drawing not in hand): two per level at the
frames B-B (about 12.0 m), C-C (about 18.0 m) and the top (about 24.0 m). The pipe stands free 6.03 m above the top guide.

**Flanges.** EN 1092-1 type 01A DN600 PN10, 1.4307, PTFE gaskets 3 mm, 20 x M27 A2-70 threaded rods per joint: two
bolted joints, at about 6.0 m and about 18.0 m (the second at the middle guide level), and one flange at the top.
The other shell joints are butt welds (detail E, at about 12.0 and 24.0 m).

**Openings.** Maintenance door (520 wide, frame 5 mm) at 485 mm; inclined 24" inlet branch at 45 deg low on the pipe
with water outlets; sampling ports between 6.4 and 7.7 m (3 gas, 2 dust DN80, hooks).

**Ribs.** Pos 22: 24 flats 60 x 5 x 490 (1.4307) in 6 rows of 4 at 90 deg, rows turned 30 deg (sections V1-V3),
over the top 3 m: 0.098 b high, 0.80 b long. This is the ANB figure E.7 arrangement (D23), but over the top 3 m of a
6 m free end rather than the top third of a self-supporting stack.

**Guides (37466-032-160 rev 00, read 2026-12-12).** Per guide: base plate 600 x 581 x 8 S235JR bolted to the frame
with 6 M16 8.8 (two rows of three at 160, not preloaded, holes not dimensioned), two gussets 300 x 120 x 8 S235JR,
and a curved saddle 1.4307 8 mm, 138 mm high, inner radius 305 over about 130 degrees. Two guides per level face each
other: nominal diametral play 2 x (305 - 304.8) = 0.4 mm, before the pipe OD tolerance, fabrication tolerance (EN ISO
13920 class C) and bolt hole clearance (normal M16 holes allow about 2 mm of slip). The guide is stiff in its own
plane; the local stiffness is the frame member it is bolted to, loaded across its weak axis if it is a UPN 140 with
a vertical web (about 0.5 to 4 kN/mm for spans 2.36 to 1.2 m). Flange A (DN600, OD 780) cannot pass a saddle of
R305: the middle guide must sit clear of it, so the levels guide 2 / flange A are to confirm.

**Not on the drawings:** flue gas temperature, insulation, site and terrain, bolt tightening, foundation, and the
level of the pipe base relative to the tower base.
