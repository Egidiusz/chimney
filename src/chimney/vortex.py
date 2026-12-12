"""Vortex-shedding amplitude of a cantilever circular stack: EN 1991-1-4:2005+A1:2010 Annex E, approaches 1 and 2,
with approach 2 as amended by NBN EN 1991-1-4 ANB:2010 (D5).

Pure functions on scalar inputs. Units: m, m/s, kg/m, as in the standard (the amplitude is returned in m).
Both functions assume the first bending mode of a cantilever, phi = (z/h)^2.

- `approach_2`: E.1.5.3 with the ANB changes, written as in scripts/selfsupporting.py (C2 to C7): Ka = Ka,max Kv,
  Kv = max(0.25, 1 - 3 Iv), table E.9 ANB (Cc, Ka,max against Re, log-interpolated), Cc times gamma_c (2.24 for
  a free end), aL = 0.4, kp of (E.17) ANB; sigma_y from (E.14) to (E.16).
- `approach_1`: E.1.5.2, (E.7) with K = 0.13 (table E.5, cantilever), Kw (E.8) capped at 0.6, Lj/b from table E.4
  iterated on the amplitude, clat,0 from figure E.2 and clat from table E.3. Approach 1 is not applicable in
  Belgium (ANB E.1.5.1, D5); it is reported for comparison only.

- `dmsm`: the Damping Modified Spectral Method of Lupi, Niemann & Hoeffer 2017 (not in any standard), for
  comparison.

Not calibrated. The validation against 27 measured chimneys (Lupi, Niemann & Hoeffer 2017, table 1) and the
Aachen test stack (Galemann & Ruscheweyh 1992) is in scripts/validate_vortex.py and docs/LOG.md; it shows how far
the methods are from measurements, it is not a regression test. clat,0 of figure E.2 above Re = 5e6 is read as
a log-linear rise from 0.2 to 0.3 at Re = 1e9 (recalled, to be checked against the figure).
"""
from __future__ import annotations

import math

RHO = 1.25  # kg/m3, ANB 4.5
NU_AIR = 15e-6  # m2/s, E.1.3.4
ST = 0.18  # Strouhal number of a circular cylinder, figure E.1 / table E.1
AL = 0.4  # normalised limiting amplitude aL, table E.7 / E.9 ANB
K_CANTILEVER = 0.13  # mode-shape factor K, table E.5
GAMMA_C_FREE_END = 2.24  # table E.9 ANB, (z/h)^2 mode with a free end


def critical_velocity(n: float, b: float, st: float = ST) -> float:
    """Critical velocity, (E.2)."""
    return n * b / st


def scruton(delta_s: float, me: float, b: float) -> float:
    """Scruton number, (E.4)."""
    return 2.0 * delta_s * me / (RHO * b * b)


def table_e9_anb(re: float) -> tuple[float, float]:
    """(Cc, Ka,max) of table E.9 ANB against the Reynolds number, log-interpolated between 1e5, 5e5 and 1e6."""
    pts = [(1e5, 0.02, 2.0), (5e5, 0.005, 0.5), (1e6, 0.01, 1.0)]
    if re <= pts[0][0]:
        return pts[0][1:]
    if re >= pts[-1][0]:
        return pts[-1][1:]
    for (r0, c0, k0), (r1, c1, k1) in zip(pts, pts[1:]):
        if r0 <= re <= r1:
            s = math.log(re / r0) / math.log(r1 / r0)
            return c0 + s * (c1 - c0), k0 + s * (k1 - k0)
    raise ValueError(re)


def approach_2(n: float, b: float, me: float, delta_s: float, h: float, iv: float,
               gamma_c: float = GAMMA_C_FREE_END) -> dict:
    """Peak cross-wind amplitude y_max (m) by approach 2, E.1.5.3 with the ANB changes; iv is the turbulence
    intensity at the top (Kv = max(0.25, 1 - 3 iv))."""
    vc = critical_velocity(n, b)
    re = b * vc / NU_AIR
    cc0, ka_max = table_e9_anb(re)
    cc = cc0 * gamma_c
    ka = ka_max * max(0.25, 1.0 - 3.0 * iv)
    sc = scruton(delta_s, me, b)
    c1 = AL**2 / 2.0 * (1.0 - sc / (4.0 * math.pi * ka))  # (E.15)
    c2 = RHO * b * b / me * AL**2 / ka * cc**2 / ST**4 * b / h  # (E.16)
    sy = b * math.sqrt(c1 + math.sqrt(c1 * c1 + c2))  # (E.14)
    ratio = sc / (4.0 * math.pi * ka)
    kp = math.sqrt(2.0) * (1.0 + 1.2 * math.atan(0.75 * ratio**4))  # (E.17) ANB
    return {"vcrit": vc, "Re": re, "Sc": sc, "Ka": ka, "Cc": cc, "ratio": ratio, "kp": kp, "sigma_y": sy,
            "y_max": kp * sy}


def clat0(re: float) -> float:
    """Basic lateral force coefficient, figure E.2 (log-linear between the corner points)."""
    if re <= 3e5:
        return 0.7
    if re < 5e5:
        return 0.7 - 0.5 * math.log10(re / 3e5) / math.log10(5.0 / 3.0)
    if re <= 5e6:
        return 0.2
    return min(0.3, 0.2 + 0.1 * math.log10(re / 5e6) / math.log10(1e9 / 5e6))


def approach_1(n: float, b: float, me: float, delta_s: float, h: float, v_ratio: float = 0.0) -> dict:
    """Peak cross-wind amplitude y_max (m) by approach 1, E.1.5.2. v_ratio = vcrit / vm,Lj for table E.3
    (0 gives clat = clat,0, the full value)."""
    vc = critical_velocity(n, b)
    re = b * vc / NU_AIR
    sc = scruton(delta_s, me, b)
    c0 = clat0(re)
    clat = c0 if v_ratio <= 0.83 else max(0.0, 3.0 - 2.4 * v_ratio) * c0  # table E.3
    lam = h / b
    y = 0.05
    for _ in range(100):
        lj = 6.0 if y < 0.1 else (4.8 + 12.0 * y if y < 0.6 else 12.0)  # table E.4, Lj / b
        x = lj / lam
        kw = min(0.6, 3.0 * x * (1.0 - x + x * x / 3.0))  # (E.8)
        y_new = 1.0 / ST**2 / sc * K_CANTILEVER * kw * clat  # (E.7), y / b
        if abs(y_new - y) < 1e-9:
            break
        y = y_new
    return {"vcrit": vc, "Re": re, "Sc": sc, "clat": clat, "Lj_b": lj, "Kw": kw, "y_max": y * b}


def sigma_cl_cicind(re: float) -> float:
    """rms lift coefficient of the CICIND model code as used by Lupi et al. 2017 (section 3.1.3): 0.7 up to
    Re 1e5, 0.2 from Re 5e5, linear in Re in between (the interpolation reproduces their table 3 best)."""
    if re <= 1e5:
        return 0.7
    if re >= 5e5:
        return 0.2
    return 0.7 - 0.5 * (re - 1e5) / 4e5


def ka_dmsm(s: float) -> float:
    """Aerodynamic damping parameter of the DMSM against sigma_y / d, Lupi et al. 2017 eq. (17)."""
    return 0.3475 * math.exp(-5.808 * s) / s**0.3582


def dmsm(n: float, b: float, me: float, delta_s: float, h: float, iv: float, mn: float | None = None) -> dict:
    """Peak cross-wind amplitude y_max (m) by the Damping Modified Spectral Method of Lupi, Niemann & Hoeffer,
    JWEIA 171 (2017) 353-365, eq. (18) with (11) and (17):

        y_max / d = kp (V/Vcr)^2 / St^2 sqrt(C) / sqrt(Sc / 4 pi - Kv Ka(sigma_y / d)),
        C = 1.42e-4 d^3 rho / Mn  lambda  sigma_cL^2 / B,

    solved for sigma_y. Taken as the paper applies it (reconstructed and checked against its table 3: 88 of 108
    values digit for digit, 101 within 0.001, the rest within 0.002): St 0.18, lambda = 1, B = 0.1 + Iv <= 0.35,
    Kv = max(0.25, 1 - 3 Iv) on Ka, lock-in factor (V/Vcr)^2 = 1.25^2 for Sc <= 10 and 1 above, kp = sqrt 2.
    The paper names eq. (13) for kp; table 3 is reproduced only with kp = sqrt 2. Mn is the modal mass for a mode
    normalised to 1 at the top; default me h / 5, the (z/h)^2 cantilever value Lupi's table 1 uses.

    Not calibrated against anything but the authors' own table; not in any standard or the ANB.
    """
    mn = me * h / 5.0 if mn is None else mn
    vc = critical_velocity(n, b)
    re = b * vc / NU_AIR
    sc = scruton(delta_s, me, b)
    bw = min(0.1 + iv, 0.35)
    c = 1.42e-4 * b**3 * RHO / mn * sigma_cl_cicind(re) ** 2 / bw
    lock = 1.25**2 if sc <= 10.0 else 1.0
    kv = max(0.25, 1.0 - 3.0 * iv)

    def residual(s):  # s^2 (Sc/4pi - Kv Ka(s)) - lock^2 C / St^4, increasing in s
        return s * s * (sc / (4.0 * math.pi) - kv * ka_dmsm(s)) - lock**2 * c / ST**4

    lo, hi = 1e-8, 5.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if residual(mid) < 0.0:
            lo = mid
        else:
            hi = mid
    s = 0.5 * (lo + hi)
    kp = math.sqrt(2.0)
    return {"vcrit": vc, "Re": re, "Sc": sc, "C": c, "B": bw, "lock": lock, "Ka": kv * ka_dmsm(s), "kp": kp,
            "sigma_y": s * b, "y_max": kp * s * b}
