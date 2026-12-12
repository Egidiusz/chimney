"""The case file (``cases/<id>.toml``) as plain data. Units N, mm, MPa, kg; z in mm from the bottom of the pipe."""
from __future__ import annotations

import math
import tomllib
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Segment:
    z_bottom: float
    z_top: float
    d_outer: float
    t: float

    @property
    def area(self) -> float:
        return math.pi / 4.0 * (self.d_outer**2 - (self.d_outer - 2 * self.t) ** 2)

    @property
    def inertia(self) -> float:
        return math.pi / 64.0 * (self.d_outer**4 - (self.d_outer - 2 * self.t) ** 4)


@dataclass(frozen=True)
class Support:
    name: str
    z: float
    restrains: tuple[str, ...]  # "lateral", "vertical", "rotation"
    friction: float = 0.0


@dataclass(frozen=True)
class PointMass:
    name: str
    z: float
    mass: float  # kg


@dataclass(frozen=True)
class Elbow:
    """A 90 degree bend on top of the pipe with a conical outlet, carried as a rigid mass on the top node."""

    radius: float  # centreline radius, mm
    outlet_mass: float  # kg
    outlet_offset: float  # mm, outlet face from the axis
    direction: str = "x"


@dataclass(frozen=True)
class Material:
    grade: str
    fy: float
    e: float
    e_cold: float
    nu: float
    density: float  # kg/m3
    alpha: float

    @property
    def g(self) -> float:
        return self.e / (2.0 * (1.0 + self.nu))


@dataclass(frozen=True)
class Case:
    id: str
    material: Material
    segments: tuple[Segment, ...]
    supports: tuple[Support, ...]
    point_masses: tuple[PointMass, ...]
    insulation: tuple[float, float]  # thickness mm, density kg/m3
    sheet: tuple[float, float]  # thickness mm, density kg/m3
    elbow: Elbow | None
    stations: dict[str, float] = field(default_factory=dict)
    raw: dict = field(default_factory=dict, repr=False)

    @property
    def z_top(self) -> float:
        return max(s.z_top for s in self.segments)

    def segment_at(self, z: float) -> Segment:
        for s in self.segments:
            if s.z_bottom <= z <= s.z_top:
                return s
        raise ValueError(f"z = {z} mm is outside the pipe")

    def cladding_diameter(self, z: float) -> float:
        """Outer diameter over insulation and sheet: the aerodynamic diameter."""
        return self.segment_at(z).d_outer + 2.0 * (self.insulation[0] + self.sheet[0])

    def nonstructural_mass(self, z: float) -> float:
        """Insulation, cladding sheet, inner lining and attachments in kg per mm of height.

        The inner lining ([lining] thickness, density) sits inside the steel and adds mass only (no stiffness, no
        aerodynamic effect); [lining] mass_per_m adds a mass per metre directly (a given lining mass).
        [attachments] mass_per_m (kg/m) is spread over the height (ladder, platforms)."""
        seg = self.segment_at(z)
        d = seg.d_outer
        lin = self.raw.get("lining", {})
        d_in = d - 2 * seg.t
        tl = lin.get("thickness", 0.0)
        m_lin = math.pi / 4.0 * (d_in**2 - (d_in - 2 * tl) ** 2) * lin.get("density", 0.0) * 1e-9
        m_lin += lin.get("mass_per_m", 0.0) * 1e-3
        m_att = self.raw.get("attachments", {}).get("mass_per_m", 0.0) * 1e-3
        ti, rho_i = self.insulation
        ts, rho_s = self.sheet
        d_ins = d + 2 * ti
        m_ins = math.pi / 4.0 * (d_ins**2 - d**2) * rho_i * 1e-9
        m_sheet = math.pi * (d_ins + ts) * ts * rho_s * 1e-9
        return m_ins + m_sheet + m_lin + m_att

    def pipe_mass(self, z: float) -> float:
        """Steel of the pipe in kg per mm of height."""
        return self.segment_at(z).area * self.material.density * 1e-9

    def elbow_mass(self) -> tuple[float, float, float]:
        """Mass of the elbow and outlet (kg) and the position of their centroid above the top node and off the axis
        (mm). The bend is a quarter circle of the top section with insulation and cladding: it rises from the top
        node and turns towards the outlet. Assumed geometry, see the case file."""
        e = self.elbow
        z = self.z_top
        per_mm = self.pipe_mass(z) + self.nonstructural_mass(z)
        arc = math.pi / 2.0 * e.radius
        m_bend = per_mm * arc
        # centroid of a quarter arc from (0, 0) upwards to (R, R) with its centre at (R, 0)
        x_bend, z_bend = e.radius * (1.0 - 2.0 / math.pi), e.radius * 2.0 / math.pi
        x_out, z_out = 0.5 * (e.radius + e.outlet_offset), e.radius
        m = m_bend + e.outlet_mass
        return m, (m_bend * z_bend + e.outlet_mass * z_out) / m, (m_bend * x_bend + e.outlet_mass * x_out) / m


def load(path: str | Path) -> Case:
    raw = tomllib.loads(Path(path).read_text())
    m = raw["material"]["pipe"]
    material = Material(m["grade"], m["fy"], m["e"], m["e_cold"], m["nu"], m["density"], m["alpha"])
    segments = tuple(Segment(s["z_bottom"], s["z_top"], s["d_outer"], s["t"]) for s in raw["segment"])
    supports = tuple(Support(s["name"], s["z"], tuple(s["restrains"]), s.get("friction", 0.0)) for s in raw["support"])
    masses = tuple(PointMass(p["name"], p["z"], p["mass"]) for p in raw.get("point_mass", ()))
    c = raw["cladding"]
    elbow = None
    if "elbow" in raw:
        e = raw["elbow"]
        elbow = Elbow(e["radius"], e["outlet_mass"], e["outlet_offset"], e.get("direction", "x"))
    stations = {s["name"]: s["z"] for s in raw.get("station", ())}
    return Case(raw["case"]["id"], material, segments, supports, masses,
                (c["insulation"]["thickness"], c["insulation"]["density"]),
                (c["sheet"]["thickness"], c["sheet"]["density"]), elbow, stations, raw)
