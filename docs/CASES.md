# Cases

Each case by its document and drawing numbers and its parameters, never by client or site name. The
parameters a case needs are listed in `docs/PLAN.md` ("Parameters of a case"); the case file itself
goes in `cases/<id>.toml` once the format is agreed. Client drawings are not in the repository.

| Id | Source documents | Status |
|---|---|---|
| C1 | 37348-700-001 rev 00 (chimney), 37348-038-001 rev 00 (assembly in tower) | geometry read, levels and design data to confirm |
| C2 | BR 16174 AA rev 4 (layout, 2000; plot 2014) | R1-R3 done; blind verdict (failure) matches the known outcome |
| C3 | elevation sketch (no number) and design data from Jan, 2026-12-11 | quotation; strake question answered (strakes needed), details not given |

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
