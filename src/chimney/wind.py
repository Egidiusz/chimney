"""Wind actions on a vertical circular pipe: EN 1991-1-4:2005+A1:2010 with the Belgian annex
NBN EN 1991-1-4 ANB:2010.

Candidate for a shared `wind-actions` package in Egidiusz/tools (docs/PLAN.md section 6); kept here until Jan
agrees the package. Units: m, m/s, Pa inside this module (as in the standard), converted at the boundary
(`line_load` returns N/mm).

Checked: the peak velocity pressure against tables 4.6 to 4.9 ANB (tests/test_wind.py). Not checked against a
reference: cs cd (Annex B), and cf,0, whose expressions for figure 7.28 are written from the A1 amendment as
recalled and have to be verified in the amendment.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

RHO = 1.25  # kg/m3, 4.5 (1) note 2, normative in the ANB
NU_AIR = 15e-6  # m2/s, kinematic viscosity of air, 7.9.1 / E.1.3.4
Z0_II = 0.05  # m
# table 4.1: roughness length z0 and minimum height zmin per terrain category (recommended values, normative
# in the ANB 4.3.2)
TERRAIN = {"0": (0.003, 1.0), "I": (0.01, 1.0), "II": (0.05, 2.0), "III": (0.3, 5.0), "IV": (1.0, 10.0)}
# ANB 4.4: turbulence factor kI for co = 1
K_I = {"0": 1.0, "I": 1.0, "II": 1.0, "III": 0.95, "IV": 0.85}


@dataclass(frozen=True)
class Site:
    vb0: float  # m/s, fundamental basic wind velocity (ANB figure 4.3, table 4.2)
    terrain: str
    c_dir: float = 1.0  # ANB table 4.3; 1.0 for wind from S to N over W
    c_season: float = 1.0
    c_prob: float = 1.0  # ANB table 4.5; 1.0 for a 50-year return period
    c_o: float = 1.0  # orography

    @property
    def vb(self) -> float:
        """Basic wind velocity, (4.1)."""
        return self.c_dir * self.c_season * self.c_prob * self.vb0

    @property
    def z0(self) -> float:
        return TERRAIN[self.terrain][0]

    @property
    def zmin(self) -> float:
        return TERRAIN[self.terrain][1]

    @property
    def kr(self) -> float:
        """Terrain factor, (4.5)."""
        return 0.19 * (self.z0 / Z0_II) ** 0.07

    def cr(self, z: float) -> float:
        """Roughness factor, (4.4)."""
        return self.kr * math.log(max(z, self.zmin) / self.z0)

    def vm(self, z: float) -> float:
        """Mean wind velocity at z m, (4.3)."""
        return self.cr(z) * self.c_o * self.vb

    def iv(self, z: float) -> float:
        """Turbulence intensity, (4.7) with kI from ANB 4.4."""
        return K_I[self.terrain] / (self.c_o * math.log(max(z, self.zmin) / self.z0))

    def qp(self, z: float) -> float:
        """Peak velocity pressure in Pa at z m, (4.8)."""
        return (1.0 + 7.0 * self.iv(z)) * 0.5 * RHO * self.vm(z) ** 2

    def turbulence_length(self, z: float) -> float:
        """L(z) in m, (B.1)."""
        alpha = 0.67 + 0.05 * math.log(self.z0)
        return 300.0 * (max(z, self.zmin) / 200.0) ** alpha


def peak_speed(qp: float) -> float:
    """Wind speed belonging to a peak pressure, v = sqrt(2 qp / rho) (figure 7.28 note 2)."""
    return math.sqrt(2.0 * qp / RHO)


def reynolds(b: float, v: float) -> float:
    """Reynolds number, (7.15)."""
    return b * v / NU_AIR


def cf0_cylinder(re: float, k_over_b: float) -> float:
    """Force coefficient of a circular cylinder without end effects, figure 7.28 (EN 1991-1-4/A1 expressions,
    as recalled: the larger of the two branches, at most 1.2). To verify against the amendment."""
    upper = 1.2 + 0.18 * math.log10(10.0 * k_over_b) / (1.0 + 0.4 * math.log10(re / 1e6))
    lower = 0.11 / (re / 1e6) ** 1.4
    return min(1.2, max(upper, lower))


def structural_factor(site: Site, h: float, b: float, n1: float, delta: float, zs: float | None = None) -> dict:
    """cs cd by procedure 1 of Annex B (normative in the ANB 6.3.1), (6.1) with (B.1) to (B.8). h, b in m; n1 in
    Hz; delta the total logarithmic decrement (structural plus aerodynamic). zs = 0.6 h (figure 6.1) unless given."""
    zs = 0.6 * h if zs is None else zs
    L = site.turbulence_length(zs)
    vm = site.vm(zs)
    iv = site.iv(zs)
    b2 = 1.0 / (1.0 + 0.9 * ((b + h) / L) ** 0.63)
    fl = n1 * L / vm
    sl = 6.8 * fl / (1.0 + 10.2 * fl) ** (5.0 / 3.0)

    def admittance(eta):
        return 1.0 if eta == 0 else 1.0 / eta - (1.0 - math.exp(-2.0 * eta)) / (2.0 * eta**2)

    rh = admittance(4.6 * h * fl / L)
    rb = admittance(4.6 * b * fl / L)
    r2 = math.pi**2 / (2.0 * delta) * sl * rh * rb
    nu = max(0.08, n1 * math.sqrt(r2 / (b2 + r2)))
    t = 600.0
    kp = max(3.0, math.sqrt(2.0 * math.log(nu * t)) + 0.6 / math.sqrt(2.0 * math.log(nu * t)))
    cscd = (1.0 + 2.0 * kp * iv * math.sqrt(b2 + r2)) / (1.0 + 7.0 * iv)
    cs = (1.0 + 7.0 * iv * math.sqrt(b2)) / (1.0 + 7.0 * iv)
    return {"cscd": cscd, "cs": cs, "cd": cscd / cs, "B2": b2, "R2": r2, "kp": kp, "nu": nu, "zs": zs, "L": L,
            "vm": vm, "iv": iv}


def aerodynamic_damping(cf: float, b: float, vm: float, n1: float, mass_per_m: float) -> float:
    """Logarithmic decrement of aerodynamic damping in the along-wind mode, (F.18): rho b cf vm / (2 n1 me)."""
    return RHO * b * cf * vm / (2.0 * n1 * mass_per_m)


def critical_velocity(n: float, b: float, st: float = 0.18) -> float:
    """Critical velocity of vortex shedding, (E.2); St = 0.18 for a circular cylinder (table E.9 ANB)."""
    return b * n / st


def ovalling_frequency(e: float, t: float, nu: float, mu_s: float, b: float) -> float:
    """Lowest ovalling frequency of a long cylindrical shell without rings, (F.5): E in N/m2, t and b in m, mu_s
    the shell mass per unit area in kg/m2."""
    return 0.492 * math.sqrt(t**3 * e / (mu_s * (1.0 - nu**2) * b**4))
