# Plan (proposed, not agreed)

Problem statement, checks, models and run list for a steel chimney (self-supporting or carried by a structure). This is a
proposal: nothing here is run until Jan agrees. The first case (C1) is in section 7; the general
part below does not depend on it.

## 1. Problem statement

### Geometry

A vertical steel shell of revolution made of segments listed from the bottom up. Two support
arrangements are covered: **self-supporting** (fixed at the base on a base plate and anchor bolts,
free at the top) and **supported** (carried by a tower or a building at one fixed support and guided
laterally at other levels, with a free-standing top). C1 is of the second kind. The support layout is
part of the case: level, type (fixed, lateral guide, vertical slide) and the stiffness of the
supporting structure at each support. Each segment is a cylinder or a cone with its bottom and top level, bottom and top
diameter, wall thickness, steel grade and corrosion allowance. Typical arrangement: a conical or flared
bottom segment, cylindrical segments above, bolted ring flanges between shipping sections, and
stiffening rings where the shell is slender or carries a platform.

### Sections

For the beam model each segment is a thin-walled circular section: A, I, W and the shear area from the
mid-surface diameter and the (new or corroded) thickness. Openings reduce the section locally; the
beam model takes the reduced section over the height of the opening, the shell model carries the
local effect.

### Attachments

Non-structural mass and wind area, each with its level range and angle: internal liner or flue, lining
and insulation, cladding, platforms, ladder and cage, cap or rain hood, flue gas inlet duct, sampling
ports, lightning conductor. Aerodynamic devices: helical strakes (level range, number of starts,
pitch, height) and a tuned mass damper (mass, frequency, damping). Strakes add drag and mass; a damper
adds damping to the mode it is tuned to.

### Base

Base ring or base plate on grout, with or without gusset stools (chairs) at each bolt, and anchor
bolts on a bolt circle with their size, grade, number, free length and preload. The foundation as a
rotational spring if its stiffness is known.

### Load cases

| Id | Action | Source |
|---|---|---|
| G | self-weight of shell, attachments, lining and insulation (new thickness) | EN 1991-1-1 |
| W-along | wind along the flow, peak pressure with the structural factor cs cd from the first mode, or the equivalent static gust load | EN 1991-1-4 ch. 6, Annex B or C |
| W-ovl | wind pressure around the circumference (ovalling, local shell checks) | EN 1991-1-4 7.9 |
| W-vort | cross-wind vortex shedding in the first and second bending mode: inertia forces from the amplitude | EN 1991-1-4 Annex E |
| W-ovl-dyn | ovalling resonance, as a check of the ring frequency against the shedding frequency | EN 1991-1-4 E.1.5 (ovalling) |
| T | flue gas temperature: material properties, and a temperature difference around the circumference if there is a one-sided inlet | EN 13084-1, -7 |
| P | flue gas internal pressure or suction | EN 13084-1 |
| Imp | erection inclination and foundation rotation (second-order effect, P-delta) | EN 1993-3-2, EN 13084-1 |
| E | seismic, if in scope (D12) | EN 1998-6 |

Combinations by EN 1990 with the partial factors of the reliability class (D4). Vortex shedding is
combined with a reduced along-wind load at the critical wind speed, not with the full design wind.

### Checks

| # | Check | Where | Method |
|---|---|---|---|
| K1 | natural frequencies, first and second bending mode; ovalling frequency | beam model (Python) and Code_Aster beam | hand / FEA cross-check |
| K2 | top deflection and rotation under wind (SLS) | beam model | hand |
| K3 | vortex-shedding amplitude and the Scruton number; need for strakes or a damper | beam model | hand |
| K4 | section resistance at every segment and flange level | beam model | hand |
| K5 | shell buckling: meridional, with the hoop stress from wind and suction, and their interaction | beam model forces, EN 1993-1-6 stress design (`shell-buckling`) | hand |
| K6 | shell buckling at the transitions (cone to cylinder) and at stiffening rings | junction rules of EN 1993-1-6 | hand, FEA if outside the rules |
| K7 | openings: stresses around the opening and its frame, buckling of the weakened shell | shell model of the opening zone | FEA |
| K8 | ring flanges: bolt tension with prying, flange bending, weld | segment model | hand (FEA segment as calibration, D11) |
| K9 | base: anchor bolt forces, base plate and stools, grout pressure, shell just above the base | beam forces, then shell-and-plate model with contact | hand for bolts and grout, FEA for plate, stools and shell |
| K10 | fatigue from vortex shedding (and along-wind gust where it counts): circumferential butt welds, flange welds and bolts, opening corners, base weld, stool welds, anchor bolts | beam model stress ranges, hot-spot stresses from the FEA models | hand for the beam details, FEA hot spots for K7 and K9 details |
| K11 | ovalling: ring stiffness against the ovalling pressure, stiffening rings | ring formulae | hand |
| K12 | welds of attachments (platform brackets, inlet frame) | local | hand |

## 2. Parameters of a case

A case is one file (`cases/<id>.toml`) holding:

- **Identification**: case id, document and drawing numbers with revision. No names.
- **Basis**: the choices D1 to D12 of `docs/DECISIONS.md` that apply to the case.
- **Site and wind**: country and annex, wind zone or vb,0, terrain category, orography factor (or
  flat), altitude, level of the foundation top above the terrain, neighbouring chimneys or buildings
  (interference), wind directions to check.
- **Segments** (bottom up): z bottom, z top, diameter bottom and top (outer or mid-surface, stated),
  thickness, grade, corrosion allowance inside and outside.
- **Material**: grade per segment, design shell temperature (D7).
- **Flanges**: level, flange outer and inner diameter, thickness, bolt circle, bolt number, size,
  grade, preload, weld to the shell.
- **Openings**: level of the sill, angle of the centre, width, height, corner radius, frame
  (stiffener sections around the opening), duct load on the frame.
- **Rings**: level, section.
- **Supports** (supported arrangement): level, type (vertical and lateral, lateral only), bracket
  geometry, lateral stiffness of the supporting structure at that level (or the tower model).
- **Base** (self-supporting arrangement): base plate outer and inner diameter, thickness; stools (number, gusset and top plate
  sizes); anchor bolts (number, size, grade, bolt circle, free length, preload); grout thickness and
  strength; foundation rotational stiffness if known.
- **Attachments**: per item the level range, mass per metre or point mass, wind area or force
  coefficient, and angle.
- **Aerodynamics and damping**: strakes, damper, structural logarithmic decrement (D6).
- **Flue gas**: temperature, internal pressure or suction, one-sided inlet temperature difference.
- **Service**: design life, consequence or reliability class, quality class for buckling (D10),
  fatigue detail assumptions and inspection regime (safe life or damage tolerant).
- **Result stations**: the named locations where every model reports results (see section 4).

## 3. Models

### M0. Beam model in Python (hand-check engine)

A cantilever of Timoshenko beam elements along z, one or more elements per segment and node at every
change of section, flange, opening, ring, attachment and result station. Lumped mass from the shell
and the attachments, optional base rotational spring. Gives the modes and generalised masses, the
equivalent static loads for gust and vortex shedding, and the section forces at every station for
every load case. This engine is the one the hand checks K2 to K5, K8, K10 and K11 use.

### M1. Code_Aster beam model (cross-check of M0)

The same mesh written with `aster-run` (SEG2, `POU_D_T` with `CERCLE` sections per segment, discrete
masses and a `DIS_TR` spring at the base). Runs: modal analysis (`CALC_MODES`) and the static load
cases. It checks M0 on frequencies and section forces; agreement within 1 % is expected, as both are
the same beam theory.

### M2. Shell model of the opening zone

DKT shell elements (`COQUE_3D` where the curvature matters), full circumference, from about one
diameter below the opening to one to two diameters above it, with the frame stiffeners as shells or
beams. The top edge is tied to a master node (`LIAISON_SOLIDE`) where the beam section forces from M0 at
that level are applied; the bottom edge is fixed or tied likewise. Wind pressure around the
circumference from the W-ovl distribution. Runs:

- linear static per governing combination: stress around the opening, hot-spot stresses at the corners
  for fatigue (read-out points at 0.4 t and 1.0 t from the weld toe);
- linear buckling (LBA, `CALC_MODES` with `TYPE_RESU='MODE_FLAMB'`);
- if the stress design does not cover the weakened shell: GMNIA with the imperfection amplitude of
  EN 1993-1-6 (`dimple_depth` in `shell-buckling`) in the shape of the first LBA mode, reported as a
  load factor on the design combination, with the MNA (plastic) reference for the slenderness.

### M3. Base detail

The bottom segment of the shell (about one diameter high), the base plate, stools and anchor bolts
(bars with preload) on the grout modelled as unilateral contact (or compression-only springs as the
first, linear-friendly step). Beam section forces from M0 at the top edge as in M2. Nonlinear static
for contact and preload. Reports bolt forces per bolt, plate and stool stresses, grout pressure, and
hot-spot stresses at the shell-to-plate weld and the stool welds.

### M4. Flange segment (optional, D11)

One bolt segment of the flange pair with the shell above and below, contact between the flanges,
preloaded bolt. Calibrates the hand model of K8 for prying and bolt force against shell force.

## 4. Code_Aster and Ansys side by side

So that the same case can be rebuilt in Ansys and compared without translation:

- **One source**: every model is generated from the case file only. Geometry, thicknesses, loads and
  partial factors are never typed into a model.
- **Same mesh topology where possible**: the Code_Aster mesh is written as a Gmsh or MED file and an
  Ansys archive (`.cdb`) or an APDL input with the same nodes and element connectivity, so that mesh
  differences are not mistaken for solver differences. Element types are paired: DKT or `COQUE_3D`
  with SHELL181 (full integration) or SHELL281, `POU_D_T` with BEAM188, discrete springs with
  COMBIN14 or MATRIX27, contact with CONTA174 and TARGE170.
- **Named locations**: every result location is a named group with the same name in both programs:
  a Code_Aster `GROUP_NO` or `GROUP_MA`, and an Ansys component (`CM`) or a Workbench named selection.
  `ansys-readers` reads the named selections from `ds.dat`, so a Workbench model with matching names
  can be read back too. Names are upper case, at most 24 characters (the Code_Aster limit), for example
  `BASE`, `TOP_EDGE`, `ST_Z12500` (station at z = 12.5 m), `OPEN1_CORNER_TL`, `BOLT_07`, `FLANGE2`.
- **Same coordinate system**: z up from the underside of the base plate, x towards the windward
  meridian, angles from x towards y.
- **Same output**: each run writes a JSON file with, per named location and load case, the same
  quantities: displacements, section forces at beam stations, reactions, bolt forces, membrane and
  bending stress components in the local shell system, and hot-spot stresses; plus frequencies and
  buckling factors. A comparison script reads the Code_Aster JSON and the Ansys result file (through
  `ansys-readers`) and prints the ratio location by location.
- **Same load application**: loads are applied as nodal forces or element pressures computed in
  Python from the case file and written to both inputs, not as program-specific load functions.

## 5. Run list (generic; C1 in section 7)

Nothing below is run until Jan agrees.

| Run | Model | Analysis | Purpose |
|---|---|---|---|
| R0 | aster-run test | installation check | done 2026-12-09 (see `docs/LOG.md`) |
| R1 | M0 | modal, static G, W-along, W-vort, Imp | frequencies, section forces, hand checks K1 to K5, K8, K10, K11 |
| R2 | M1 | modal and static, same cases | cross-check of R1 (target within 1 %) |
| R3 | M1 | modal with corroded thickness and with the base spring | sensitivity of frequency and critical wind speed |
| R4 | M2 per opening | linear static, governing combinations | stresses and fatigue hot spots at the opening |
| R5 | M2 | LBA | buckling of the weakened shell |
| R6 | M2 | GMNIA and MNA, only if R5 and the stress design do not cover the opening | load factor |
| R7 | M3 | nonlinear static (preload, then G + wind; G + vortex range) | bolt forces, grout, plate, stools, fatigue hot spots |
| R8 | M4 | nonlinear static, only if D11 asks for it | calibration of the flange hand check |

## 6. Shared code for Egidiusz/tools (proposal, nothing moved)

| Package | Scope | Starts from |
|---|---|---|
| `wind-actions` | EN 1991-1-4 with the Belgian and Dutch annexes: basic and peak wind pressure, terrain, orography, structural factor cs cd (Annex B and C), vortex shedding (Annex E: Strouhal number, critical velocity, Scruton number, approaches 1 and 2), ovalling, force coefficients of circular sections with roughness and end effect, pressure distribution around a cylinder | `tankjack/windcode.py` (Belgian and Dutch annexes) and `tankjack/wind.py`, which tankjack would then import |
| `beam-dynamics` | cantilever and general 2D/3D beam of varying section: stiffness and mass, modes, generalised mass, equivalent static loads from a mode shape, base spring; writes the same model for Code_Aster through `aster-run` | new |
| `steel-joints` | ring flanges with preloaded bolts (segment model, prying), base plates and anchor bolts on grout, fillet and butt welds (EN 1993-1-8), pins (EN 1993-1-8 3.13), bolt and weld fatigue categories (EN 1993-1-9) | `tankjack/welds.py` and `tankjack/pins.py` |
| additions to `aster-run` | a mesher for a shell of revolution with rectangular openings and rings, named groups, and an Ansys writer for the same mesh (`.cdb` or APDL) | new |
| additions to `shell-buckling` | the stress design of EN 1993-1-6:2007 if D1 chooses the first generation; cones and stepped cylinders | existing package |

Kept in this repository: the chimney geometry and case file, the load combinations, the
chimney-specific checks (EN 1993-3-2, EN 13084), the report, and the C1 regression tests.

## 7. First case C1 (flue stack in a lattice tower)

Geometry in `docs/CASES.md`. Because C1 is carried by the tower, the base plate and anchor bolt checks
(K9) do not apply to the pipe; they move to the tower, whose drawing is not supplied. The support
brackets and guides take their place.

### Load cases for C1

| Id | Action | Note |
|---|---|---|
| G | self-weight of pipe, insulation, cladding, elbow, door | the pipe hangs 2.5 m below the support and stands 26.5 m above it: compression above, tension below |
| W-along | wind on the free top (4.3 m + elbow) and on the pipe inside the tower | full exposure inside the tower (D14) |
| W-elbow | wind on the elbow and outlet: horizontal force and torsion from the 1075 mm offset | |
| W-vort | vortex shedding of the free top (cantilever) and of the spans between guides | spans between guides have a much higher frequency; the free top with the elbow mass governs |
| W-ovl | ovalling of the free top | Ø711 x 8 is stiff in ovalling; quick hand check |
| T | flue gas 170 °C: material properties (D7); about 51 mm vertical growth, free at the sliding guides; guide friction coefficient 0.3 (steel on steel) as a vertical load at each guide | Jan, 2026-12-09 |
| Tower | horizontal displacement of the tower at the guide levels under wind, imposed on the pipe | deferred with the spring variant (D9) |
| Inlet | duct load on the inlet branch | none for now (Jan, 2026-12-09) |

### Checks for C1: hand or FEA

| # | Check | Method |
|---|---|---|
| K1 | frequencies: free top as a cantilever on the top guide, pipe as a continuous beam on rigid guides (tower flexibility deferred) | hand (M0) and Code_Aster beam (M1) |
| K2 | deflection of the free top: reported, no limit (Jan, 2026-12-09); EN 1993-3-2 7.2 (1) recommends h/50, quoted for information | hand |
| K3 | vortex shedding of the free top: critical speed, Scruton number, amplitude by approach 2 only (D5), as a bare cylinder at the cladding diameter (spoilers left out, D15); limit 0.10 x outer diameter (EN 1993-3-2 table 7.1, class 2) | hand |
| K4 | section resistance at the top guide (largest moment), at the fixed support and below it | hand |
| K5 | shell buckling (meridional + hoop) at the top guide and above the fixed support | hand, `shell-buckling`; D/t = 89, so not critical, but it is checked |
| K7 | inlet branch and door opening: stresses, buckling of the weakened shell, fatigue hot spots | FEA (M2) |
| K8 | DN700 PN10 flanged joints (24 x M27 A2-70): bolt tension with prying, flange bending | hand |
| K9' | fixed support B-B: bracket plates and welds, local shell stresses under the bracket pads (radial and vertical load) | FEA (M2, which contains B-B); a hand check by local-load formulae as a cross-check |
| K9'' | guides C-C: plates, M12 bolts, welds, local shell stress under the guide plate | hand, with an FEA model of the guide region (M5) if the hand check is close |
| K10 | fatigue from vortex shedding at the top guide (shell, guide weld), at the stiffener welds, and at the two flanged joints (bolts not preloaded, D11) | hand on beam stresses, with the EN 1993-1-9 detail categories as tabulated; the report flags that they assume better weld execution than ISO 5817 C on the drawing, so the weld quality must be raised if fatigue comes close (Jan, 2026-12-09); FEA hot spot at the guide weld if needed |
| K11 | ovalling of the free top | hand |
| K12 | lifting lugs (detail G) for erection, elbow and outlet attachment | hand; lifting postponed (Jan, 2026-12-09) |
| K13 | steel toughness against brittle fracture at -18 °C (EN 1993-1-10) for P235GH, P265GH and S235JR parts | hand |
| K14 | seismic screening (D12): lateral force from the spectrum against the wind forces at the supports | hand |

### Beam model for C1 (M0 and M1)

A vertical beam of Ø711.2 x 8 from z = 0 (bottom plate) to the elbow flange, the elbow as a curved
beam (or as a rigid offset with its mass and the outlet), nodes at every guide, the fixed support,
the flanges, the inlet and the result stations. Supports: vertical and lateral at
B-B (z = 2.482 m); lateral only at the guides (z = 12.627, 16.606, 24.770 m) (springs with the tower stiffness, or rigid as the first run). Masses:
steel from the bill of materials, insulation and cladding per metre from the design data. Two
variants: (a) rigid guides, (b) guides on springs from the tower. Corroded and new thickness (D8).

### Code_Aster models for C1

- **M1** beam as above (`POU_D_T`, `CERCLE`, `DIS_T` springs at the guides): modal and static.
- **M2** shell model of the bottom part, z = 0 to about 2 m above the fixed support (to z = 4.5 m): inlet branch and
  door opening with their frames, bottom plate, the brackets of B-B. Loads: G, the duct load, and the
  section forces of M0 at the top edge through a rigid tie. Linear static and LBA. This model also
  covers K9' (it contains the fixed support), so M3' is the same model.
- **M5** shell model of the free top: from the top guide to the elbow flange, with the guide plates
  and the top stiffeners. Linear static for the guide region and the fatigue hot spot at the guide
  weld under the vortex shedding inertia load.

### Run list for C1 (after agreement, and after the open data are in)

| Run | Model | What | Gives |
|---|---|---|---|
| C1-R1 | M0 | modal, rigid guides (one thickness: no corrosion allowance) | f1 of the free top and of the spans |
| C1-R2 | M1 | same as R1 | cross-check (target 1 %) |
| C1-R3 | M0 / M1 | modal with tower springs (deferred, Jan 2026-12-09) | sensitivity of f1 |
| C1-R4 | M0 | static G, W-along, W-elbow, W-vort, W-ovl, T, E | section forces and support reactions at every station; hand checks K2 to K5, K8, K9'', K10, K11, K13, K14 |
| C1-R5 | M2 | linear static, governing combinations | inlet, door and B-B stresses, hot spots |
| C1-R5b | M3 | linear static, guide load 1.4 x 14.6 kN radial and tangential (D16) | shell and weld stresses at the lug 21 root |
| C1-R6 | M2 | LBA | buckling of the weakened bottom part |
| C1-R7 | M5 | linear static, vortex inertia load; only if K9'' or K10 at the top guide is close | guide region and fatigue hot spot |

Result stations for C1 (names shared with Ansys): `BOTTOM`, `INLET`, `DOOR`, `SUPPORT_B`,
`FLANGE_1`, `FLANGE_2`, `GUIDE_1` ... `GUIDE_n`, `TOWER_TOP`, `ELBOW_FLANGE`, `OUTLET`,
plus the corner groups of the inlet and the door (`INLET_C1` ... `DOOR_C4`) and the bracket welds
(`SUPB_W1`, `SUPB_W2`).

## 8. Case C2 (self-supporting stack Ø2600, 55 m; proposed 2026-12-11, not agreed)

A blind check of an existing design (`docs/CASES.md`, C2). Open choices are D60 (was D21) and D22 to D27 in
`docs/DECISIONS.md`. Basis as C1 unless Jan says otherwise: D1 first generation, D2 Belgian annexes,
D3 EN 13084 as gap-filler, D4 class 2, D5 approach 2, D10 class B, D11 bolts not preloaded, gamma_Mf 1.25 (D18).

### Load cases for C2

G (shell, flanges, base, ribs); W-along with cs cd from Annex B (or C, to D25); W-vort in mode 1 and 2;
ovalling (static pressure distribution and ring resonance); Imp (inclination); no T, no P (Jan); E only
if D27 says so.

### Checks for C2

| # | Check | Method |
|---|---|---|
| K1 | f1, f2 of the cantilever, fixed base; ovalling frequencies of the 5 and 6 mm courses | M0, cross-check M1 |
| K2 | top deflection, reported against h/50 | M0 |
| K3 | vortex shedding mode 1 and 2: vcrit, Scruton, amplitude by approach 2, limit 0.10 d (table 7.1) | hand, ribs per D23 |
| K4 | section resistance at every thickness step and flange | hand |
| K5 | shell buckling, meridional with wind hoop stress, at every course (D/t up to 520 at the top) | `shell-buckling`, EN 1993-1-6:2007 stress design, 2025 alongside |
| K6 | thickness steps with constant inside diameter (eccentricity at the butt welds) | hand, junction rules |
| K8 | three flange joints: bolt tension with prying, flange bending, flange-to-shell welds, gussets | hand (segment model) |
| K9 | base: anchor forces (56 x M48), base plate, top ring, gussets, shell above the chair | hand; FEA M3 only if close |
| K10 | fatigue (vortex, and gust): girth butt welds at thickness steps, flange welds and bolts, base chair welds, anchors | hand on beam stresses |
| K11 | ovalling: ring resonance against vortex frequency, static ovalling stresses in the thin courses | hand |
| K12 | nozzles DN100 (d/D 0.04) and attachments | screening only |

K13 (toughness) is not needed for austenitic 1.4307. K7 has no opening to check.

### Run list for C2

| Run | Model | What | Gives |
|---|---|---|---|
| C2-R1 | M0 | modal, fixed base | f1, f2, mode shapes, generalised masses |
| C2-R2 | M1 | same as R1 | cross-check (target 1 %) |
| C2-R3 | M0 | static G, W-along, W-vort, ovalling, Imp | K2 to K6, K8 to K12 |
| C2-R4 | M3 | base chair shell-and-plate model, only if K9 is within 15 % | chair stresses, hot spots |

Result stations (shared with Ansys): `BASE`, `T15_12`, `T12_10`, `FLANGE_12`, `T10_8`, `T8_6`,
`FLANGE_23`, `T6_5`, `RIBS_BOTTOM`, `FLANGE_34`, `TOP`.

## 9. Case C3 (self-supporting lined stack, inside diameter 1780, 36.15 m; proposed 2026-12-11, not agreed)

Data in `docs/CASES.md` (C3), open choices D28 to D35 in `docs/DECISIONS.md`. Whether C3 is a blind
validation with a known outcome is asked of Jan.

### Load cases for C3

G (shell, lining, flanges, ladder, strakes); W-along by Annex B (D25), with the ladder (D34); W-vort mode 1 and 2;
ovalling; P (12.5 kPa, D32); Imp; T only as the shell at -20/+60 C for material and toughness; E left out as for C2.

### Checks for C3

| # | Check | Method |
|---|---|---|
| K1 | f1, f2, fixed base (and a foundation spring if given); ovalling frequency; new and corroded thickness | M0, cross-check M1 |
| K2 | top deflection against h/50 | M0 |
| K3 | vortex mode 1 and 2, approach 2, limit 0.10 d; damping per D29 with the unlined bound | hand |
| K4 | section resistance at each thickness step, the flange and the inlet level | hand |
| K5 | meridional buckling with wind hoop stress, every course, corroded | `shell-buckling` (2007), 2025 alongside |
| K6 | hoop stress from 12.5 kPa with the joint factor 0.85 | hand (D32) |
| K7 | inlet opening (and door): shell around the cut-out under G + W | hand screening; FEA M2 only if close |
| K8 | flange joint: bolts with prying, flange, welds | hand (segment model) |
| K9 | base: anchors, plate or chair, shell above | hand; M3 only if close |
| K10 | fatigue (vortex and gust): girth welds, flange, base, inlet corners, ladder bracket welds | hand on beam stresses |
| K11 | ovalling: ring frequency against the vortex frequency | hand |
| K13 | toughness at -20 C (D35) | screening |

### Run list for C3 (after agreement and after the missing data are in)

| Run | Model | What | Gives |
|---|---|---|---|
| C3-R1 | M0 | modal, fixed base, new and corroded | f1, f2, mode shapes |
| C3-R2 | M1 | same as R1 | cross-check (target 1 %) |
| C3-R3 | M0 | static G, W-along, W-vort, P, Imp; hand checks | K2 to K6, K8 to K11, K13 |
| C3-R4 | M2 | inlet zone shell model, only if K7 is within 15 % | stresses and hot spots at the opening |

Result stations (shared with Ansys): `BASE`, `DOOR`, `FLANGE`, `INLET`, thickness steps by name once known,
`STRAKES_BOTTOM`, `TOP`.

## 10. Case C5 (self-supporting stack ID 2000, 48 m; screening done 2026-12-11, runs proposed, not agreed)

Screening S1 (beam M0 and hand checks, `scripts/selfsupporting.py cases/C5.toml`) answers Jan's first question
(LOG 2026-12-11). Checks K1-K8 as for C2 (frequency, along-wind strength and buckling, vortex amplitude and
fatigue, ovalling, flanges, anchors, gust fatigue). Proposed next, once Jan decides the mitigation:

- C5-R2: vortex mitigation sized (helical strakes on the top third, or a tuned mass damper with the target
  Scruton number), with the drag increase of the strakes in the along-wind checks (strakes raise cf to about 1.2-1.4).
- C5-R3: rerun of S1 with the mitigation, and ovalling rings sized (spacing and section).
- C5-R4: M3 base chair model (as C2-R4) for the hot-spot range at the top ring and the cone junction at +3200.
- C5-R5: M2 shell model of the inlet cut-out (+4.5 to +7 m) for strength, buckling and fatigue, once its size is known.
- C5-R6: anchors with the concrete (EN 1992-4) once the existing anchors and foundation are known.

## 11. Case C7 (flue pipe Ø609.6 in a lattice tower, 30 m; proposed 2026-12-11, not agreed)

Same arrangement as C1, so the C1 tooling applies (M0 and M1 with lateral guides, `scripts/r4*.py`, guide
time history `scripts/vortex_th.py`); the self-supporting scripts give the rib and flange checks. Assumptions D48-D55.

### Checks for C7 (hand unless stated)

- K1 natural frequencies: free-end mode above the top guide (6.03 m), span modes between guides (12 m bottom span,
  6 m spans), with rigid guides and with tower springs.
- K2 vortex shedding, method 2 (D5, D55): amplitude and fatigue for every mode with vcrit below 1.25 vm, without rib
  credit and with the ANB factor 3 (D52); lock-in check against the guide play.
- K3 ovalling (EN 1993-3-2 / EN 1991-1-4 E.1.5.2.6 style check on the free end; d/t 96).
- K4 along-wind strength and shell buckling (EN 1993-3-2, EN 1993-1-6) at the base, the guides and the top guide.
- K5 fatigue (EN 1993-1-9, gamma_Mf 1.25): girth welds and base plate weld, flange necks, the guide contact zone
  (C1 lesson: impacts at the guides can govern the lugs), wind gust cycles (B.3).
- K6 flanges A and B: bolt tension and fatigue without preload (D54), flange plate.
- K7 base: plate 15 mm and 4 x M20 A4-70 (tension, shear, uplift), with the bottom openings (door, inlet) screened as in C1-K10.
- K8 guide forces for the tower designer (characteristic and design, with friction 0.3).

### Run list for C7

- C7-S1 screening (minutes, done 2026-12-11): M0 beam with rigid guides, K1-K8 by hand, ribs with and without credit.
- C7-R2 (minutes, done 2026-12-11): M1 Code_Aster beam, modes cross-checked against M0 (as C1-R2).
- C7-R3 (done 2026-12-12, D59): tower flexibility as an equivalent cantilever coupled at the guides.
- C7-R4a (done 2026-12-12, minutes): local guide stiffness from the frame members at B-B, C-C and TOP (37466-032-002
  sections) as a plane frame per level, in both directions; R3 rerun with those stiffnesses (link per direction).
- C7-R4b (done 2026-12-12, longer, as C1-R4c and the seed study): vortex time history with play 0.4, 2 and 4 mm and
  friction 0.3 at the guides, for the sway mode (9 m/s, frequent) and the free-end mode; impacts and guide forces.
- (superseded) C7-R4: guide play and the local guide-frame stiffness; vortex time history with play
  and friction at the top guide (as C1-R4c and the seed study), only if K2 shows lock-in at the free end.
- C7-R5 (only if K4/K5 at the bottom exceed 0.5): M2 shell model of the bottom (door, inlet, base plate), as C1-R5/R6.

## 12. Case C4 (stainless stack ID 3000 in a structure): strake question

Numbered 9 on the C4 branch; renumbered 12 at the consolidation (2026-12-12) because C3 also used 9.

Proposed 2026-12-11; nothing is run until Jan agrees. Question: are strakes or other vortex measures required?

### Checks for C4

| Check | What | How |
|---|---|---|
| K1 | natural frequencies of the stack above and between the supports | M0, rigid supports and lateral springs at the guide and support (D38) |
| K2 | vortex shedding criterion, bending modes 1 and 2 (vcrit against 1.25 vm at the antinode) | E.1.2, terrain 0 to III |
| K3 | only if K2 fails: method 2 amplitude (ANB E.1.5.3, c2 on b/h, Iv at the effective height, as in C3) against 0.10 b, and vortex fatigue (E.10 cycles) at the support brackets, the guide and the girth welds | M0, delta_s 0.012 |
| K4 | ovalling criterion; if it fails, rings per D40 | (F.5), E.1.3; ring rule to agree |

Not in scope for this question: strength, buckling, flanges, brackets, the GRP piece, seismic.

### Run list for C4

| Run | Model | What | Gives |
|---|---|---|---|
| C4-R1 | M0 | modal, t 5/6/8/10, rigid supports; then guide and support springs 10 to 500 kN/mm | f1 and f2; the guide stiffness at which K2 stops holding |
| C4-R2 | M0 | K2 for each R1 variant; K3 only where K2 fails | strakes needed or not for bending, and on what condition |
| C4-R3 | hand | K4, with rings per D40 once the rule is agreed | ring sizes and spacing, or strakes |

Needs a lateral spring support in M0 (`beam.py`, small change with a test against a rigid-bar hand formula).
Result stations: `FLANGE`, `SUPPORT`, `GUIDE`, `NOZZLES`, `TOP`.
