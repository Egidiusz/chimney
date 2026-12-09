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

**Not on the drawings (needed):** site and wind data, flue gas temperature and pressure, insulation
thickness and density, design life and reliability class, the tower drawing 37348-038-002 with its
foundation, the guide levels on one datum, and whether the guides let the pipe slide vertically
(thermal expansion).
