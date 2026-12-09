"""Resistance of the pipe cross-section and meridional buckling of the shell.

EN 1993-3-2:2006 clause 5 refers the shell to EN 1993-1-6. The first-generation stress design is implemented
here (EN 1993-1-6:2007 + A1:2017, annex D.1.2 and 8.5) because shell-buckling in Egidiusz/tools covers the 2025
edition only, and only cylinders of medium length; both are to move to or be extended in shell-buckling
(docs/DECISIONS.md D1). Not calibrated against a reference document yet.
"""
from __future__ import annotations

import math

from chimney.result import Check

Q_FACTOR = {"A": 40.0, "B": 25.0, "C": 16.0}  # table D.1 (2007), fabrication quality parameter Q


def meridional_2007(e: float, fy: float, r: float, t: float, length: float, quality: str = "B", cxb: float = 1.0,
                    gamma_m1: float = 1.1) -> dict:
    """Meridional buckling resistance of a cylinder, EN 1993-1-6:2007 D.1.2 and 8.5.2.

    omega (D.1), C_x for short (D.4), medium (D.5) and long (D.9) cylinders with Cxb of table D.1 (1.0 is the
    lowest, for a free or weakly held end), alpha_x (D.14) with Delta w_k (D.15), lambda_0 = 0.2, beta = 0.6,
    eta = 1 (D.16), the reduction factor chi of (8.13) to (8.15) and sigma_Rd = chi fy / gamma_M1 (8.18)."""
    omega = length / math.sqrt(r * t)
    if omega <= 1.7:
        cx = 1.36 - 1.83 / omega + 2.07 / omega**2
    elif omega <= 0.5 * r / t:
        cx = 1.0
    else:
        cx = max(0.6, 1.0 + 0.2 / cxb * (1.0 - 2.0 * omega * t / r))
    s_cr = 0.605 * e * cx * t / r
    dwk = math.sqrt(r / t) * t / Q_FACTOR[quality]
    alpha = 0.62 / (1.0 + 1.91 * (dwk / t) ** 1.44)
    lam = math.sqrt(fy / s_cr)
    lam0, beta, eta = 0.2, 0.6, 1.0
    lamp = math.sqrt(alpha / (1.0 - beta))
    if lam <= lam0:
        chi = 1.0
    elif lam < lamp:
        chi = 1.0 - beta * ((lam - lam0) / (lamp - lam0)) ** eta
    else:
        chi = alpha / lam**2
    return {"omega": omega, "cx": cx, "s_cr": s_cr, "alpha": alpha, "lambda": lam, "chi": chi,
            "s_rd": chi * fy / gamma_m1}


def section_stress(n: float, m: float, area: float, w: float) -> float:
    """Largest meridional stress magnitude of a thin tube, |N| / A + M / W (MPa); N in N, M in N mm."""
    return abs(n) / area + abs(m) / w


def section_check(n, m, area, w, fy, gamma_m0=1.0, where="") -> Check:
    """Von Mises reduces to the meridional stress for a tube without hoop or shear stress of note (EN 1993-1-6
    6.2.1, stress design LS1); gamma_M0 = 1.0 (EN 1993-3-2 recommended value, to check in the ANB)."""
    return Check("section stress (LS1)", section_stress(n, m, area, w), fy / gamma_m0, "MPa", where)


def buckling_check(n, m, area, w, resistance: dict, where="") -> Check:
    """Meridional compression from N and global bending against sigma_x,Rd (8.19); only compression counts."""
    s = max(0.0, -n / area) + abs(m) / w
    return Check("meridional buckling (LS3, 2007)", s, resistance["s_rd"], "MPa", where,
                 f"omega {resistance['omega']:.0f}, Cx {resistance['cx']:.2f}, chi {resistance['chi']:.3f}")
