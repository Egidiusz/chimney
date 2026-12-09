# Cases

Each case by its document and drawing numbers and its parameters, never by client or site name. The
parameters a case needs are listed in `docs/PLAN.md` ("Parameters of a case"); the case file itself
goes in `cases/<id>.toml` once the format is agreed. Client drawings are not in the repository.

| Id | Source documents | Status |
|---|---|---|
| C1 | 37348-700-001 rev 00 (chimney), 37348-038-001 rev 00 (assembly in tower) | geometry read, levels and design data to confirm |

## C1: flue stack Ø711 carried in a lattice tower

Read from the two drawings on 2026-12-09. Values marked (?) are read off the drawing scale or
inferred and must be confirmed; nothing here has been checked against design data, which has not
been supplied.

**Arrangement.** Not a self-supporting chimney: a single-wall flue pipe carried inside a square
lattice tower of 2000 x 2000 mm (tower drawing 37348-038-002, 5972 kg, not supplied). The tower is
built in two sections of about 12.0 m (12003 and 12000 mm). The pipe rests on a fixed support
("vast afsteunpunt", detail B-B, two brackets) on a frame low in the tower, is guided laterally by
brackets ("crochet", detail C-C, six sets) at higher levels, hangs about 5.0 m below the support
frame with the inlet and the maintenance door, and stands free above the tower top for about 4.26 m
plus a 90 degree elbow with a conical outlet (1087 mm high, outlet 1075 mm off the axis).

**Shell.** Welded tube Ø711.2 x 8 mm, EN 10217-2 P235GH, four lengths of 5985 mm plus a bottom part
(4999 mm with the inlet branch, and 1024 mm) and the elbow. Total height 30 580 mm. Butt-welded
splices (detail E) except at the flanged joints.

**Flanges.** EN 1092-1 type 01A, DN700 PN10, P265GH, five flanges and two gaskets (3 mm), studs M27
A2-70 (48) with nuts: two bolted joints in the stack (?) and one single flange (?).

**Openings.** Inclined inlet branch near the bottom (centre about 2.48 m above the bottom (?));
maintenance door (drawing 37348-700-050, 35 kg) at about 1.0 m; bottom closed by a 12 mm stainless
plate (1.4307).

**Supports.**

- Fixed support B-B: two brackets of 12 mm and 10 mm plate (pos 18, 19) on 5 mm pads (pos 20), at
  about z = 5.02 m above the bottom; 520 mm from the axis to the bearing face.
- Guides C-C: 15 mm plate (pos 21, 22) welded on the shell, 145 mm stand-off, clamped between 25 and
  10 mm plates (pos 25, 26) with 4 x M12 to an 8 mm angle plate (pos 23); six sets.
- Levels of the guides (?): at the tower splices and near the tower top; the 038-001 dimensions
  (2553, 10145, 3979, 12152, 4259 mm) still have to be tied to one datum.

**Attachments.** Insulation with cladding over the full height (thickness not dimensioned),
insulation support rings at 2500 mm centres, lightning conductor (detail D), lifting lugs at the
flanges (detail G) and top stiffeners added in rev 00. The vortex spoilers shown on the top 2.9 m
(24 plates 60 x 5 x 490 mm, rows V1 to V3) are left out: carried over from another project and inside
the insulation (D15).

**Masses.** Chimney 6312.6 kg according to the bill of materials on 700-001 (6319.3 kg on 038-001),
tower 5971.9 kg; insulation and cladding not included (?).

**Fabrication.** EN ISO 13920 class C/G, ISO 5817 quality level C, weld throat a = 0.7 x the thinnest
plate unless shown.

**Design data (preliminary, from Jan and the project's site information, 2026-12-09).**

| Item | Value |
|---|---|
| Country, annexes | Belgium, NBN EN ... ANB (D2) |
| Reference level | ±0.000 at 28 m above sea level |
| Wind | vb,0 = 25 m/s, terrain category II, prevailing wind from south-west |
| Ambient temperature | minimum -18 °C, maximum +38 °C (average winter 0 °C, summer 20 °C) |
| Seismic | zone 2, ag = 0.06 g, ground type C or D (soil report), ductility class low, q = 1.5, importance factor 1.0 / 1.4 / 1.6 depending on Seveso status |
| Spectrum (elastic, 5 %) | ground C: S = 1.15, TB = 0.2 s, TC = 0.6 s, TD = 2.0 s; ground D: S = 1.35, TB = 0.2 s, TC = 0.8 s, TD = 2.0 s |
| Flue gas | 170 °C; pressure negligible |
| Corrosion allowance | none |
| Insulation | 100 mm at 80 kg/m3 (20.4 kg/m on Ø711.2) |
| Cladding | aluminium 0.7 mm (5.4 kg/m); outer diameter 912.6 mm, used as the aerodynamic diameter |
| Steel pipe | 138.7 kg/m (Ø711.2 x 8, 7850 kg/m3) |

Snow and rain from the same site information do not act on the pipe (only on the elbow outlet, negligible).

**Still needed:** design life; Seveso status (importance factor) and ground type C or D for the seismic
screening (D envelope used until then); the guide levels on one datum and whether the guides let the pipe
slide vertically (thermal expansion at 170 °C); the inlet duct loads; the tower drawing 37348-038-002 for
the stiffness estimate (D9).
