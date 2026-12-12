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

- `annex_g_2026`: the single method of EN 1991-1-4:2026 Annex G, G.5.5.2 (docs/EN1991-1-4-2026-annexG.md): St from
  figure G.5 (Re-dependent), Cc, Ka,max, aL from table G.4, the effective length l_e = int(Phi^2) instead of h and
  gamma_c, Ka = Ka,max h(Iu) (G.26, G.27), g_R of (G.25); `iu_annex_g` is the reading of G.5.4 (2) to (4) used here.
  For comparison only (D57, D58; D1: the first generation with the ANB governs).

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


# --- EN 1991-1-4:2026 Annex G (read 2026-12-12 from NEN-EN 1991-1-4:2026, docs/EN1991-1-4-2026-annexG.md)
G4_POINTS = ((1e5, 0.01, 2.0), (5e5, 0.0025, 0.5), (1e6, 0.005, 1.0))  # table G.4: (Re, Cc,max, Ka,max); aL 0.4


def strouhal_g5(re: float) -> float:
    """Strouhal number of a circular section, figure G.5 as read off the plot: 0.20 up to Re = 1e6, then
    log-linear to 0.25 at Re = 1e7 (held at 0.25 beyond, where the figure ends)."""
    if re <= 1e6:
        return 0.20
    return min(0.25, 0.20 + 0.05 * math.log10(re / 1e6))


def table_g4(re: float) -> tuple[float, float]:
    """(Cc, Ka,max) of table G.4 for a circular cylinder, log-linear in Re between the columns (table G.4 note)."""
    pts = G4_POINTS
    if re <= pts[0][0]:
        return pts[0][1:]
    if re >= pts[-1][0]:
        return pts[-1][1:]
    for (r0, c0, k0), (r1, c1, k1) in zip(pts, pts[1:]):
        if r0 <= re <= r1:
            s = math.log(re / r0) / math.log(r1 / r0)
            return c0 + s * (c1 - c0), k0 + s * (k1 - k0)
    raise ValueError(re)


def iu_annex_g(vcrit: float, iv_site: float) -> float:
    """Turbulence intensity for VIV at the wind speed vcrit, our reading of G.5.4 (2) to (4): the site value (6.4)
    above 15 m/s, turbulence-free (Iu = 0) below 10 m/s, linear in between. G.5.4 leaves the low-speed values to
    the national annex; Iu = 0 below 10 m/s is an assumption (the upper bound of Ka)."""
    if vcrit >= 15.0:
        return iv_site
    if vcrit <= 10.0:
        return 0.0
    return iv_site * (vcrit - 10.0) / 5.0


def annex_g_2026(n: float, b: float, me: float, delta_s: float, le: float, iu: float) -> dict:
    """Peak cross-wind amplitude a_VIV (m) of a circular section, EN 1991-1-4:2026 G.5.5.2: (G.20) to (G.25) with
    theta = 2, St of figure G.5 iterated with Re (G.15, G.17), table G.4, Ka = Ka,max h(Iu) (G.26, G.27), ScG
    (G.18, b = d), le the effective length int(Phi^2 ds) in m (Phi = 1 at the largest displacement; h/5 for a
    (z/h)^2 cantilever mode). Not calibrated."""
    st = 0.20
    for _ in range(50):
        vc = n * b / st
        re = b * vc / NU_AIR
        st_new = strouhal_g5(re)
        if abs(st_new - st) < 1e-12:
            break
        st = st_new
    cc, ka_max = table_g4(re)
    ka = ka_max * (1.0 - 3.0 * iu if iu <= 0.25 else 0.25)  # (G.26), (G.27)
    sc = scruton(delta_s, me, b)  # (G.18) with d = b
    c1 = AL**2 / 2.0 * (1.0 - sc / (4.0 * math.pi * ka))  # (G.23)
    c2 = RHO * b * b / me * AL**2 / ka * cc**2 / st**4 * b / le  # (G.24)
    sy = b * math.sqrt(c1 + math.sqrt(c1 * c1 + c2))  # (G.22)
    ratio = sc / (4.0 * math.pi * ka)
    gr = math.sqrt(2.0) * (1.0 + 1.2 * math.atan(0.75 * ratio**4))  # (G.25)
    return {"vcrit": vc, "Re": re, "St": st, "Sc": sc, "Ka": ka, "Cc": cc, "ratio": ratio, "kp": gr,
            "sigma_y": sy, "y_max": gr * sy}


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


# --- calibration of approach 2 on the full-scale table (validation/vortex_fullscale.csv)
# Sensitivity only (D58): verdicts use approach 2 as written.
#
# Bias = predicted / measured peak amplitude, approach 2 as above with Iv = 0.15 at the top (the cases C3-C7 have
# Iv 0.12-0.16 at the top), for the 23 measured chimneys (by-eye rows 11-14 and Lupi row 18 excluded, as in
# scripts/validate_vortex.py). The bias is taken as lognormal and its characteristic value is the 5 % lower
# fractile with the standard deviation estimated from the sample, EN 1990:2002 Annex D, D.7.2 ("Vx unknown"):
# ln lambda_k = m - t(n-1; 0.95) sqrt(1 + 1/n) s. A characteristic bias above 1 means approach 2 over-predicts 95 %
# of comparable chimneys by at least lambda_k, so the amplitude may be divided by lambda_k; below 1 it gives no
# credit. Bands by Scruton number (computed with the case's own me and delta_s). Calibrated on 23 chimneys only:
# the band limits are where the data sit, not physical boundaries; a case outside a band gets no credit.
CALIBRATION_IV = 0.15
CALIBRATION_BANDS = (  # (Sc from, Sc to, n, geometric mean bias, characteristic bias lambda_k), 3 decimals
    (1.5, 2.5, 7, 2.113, 1.285),   # lock-in, rows 4 6 16 18G 20 24 25 (Sc 1.63-2.24); no bias below 1
    (2.5, 5.0, 8, 4.906, 0.699),   # lock-in, rows 1 2 3 5 8 21 22 26; Nykobing (bias 25) widens the scatter
    (5.0, 20.0, 8, 1.368, 0.239),  # transition / random (Sc/4piKa about 1 or more), rows 7 9 10 15 17 19 23 27
)


def student_t_quantile(q: float, nu: int) -> float:
    """Quantile of Student's t with nu degrees of freedom (q > 0.5): bisection on the cdf, the pdf integrated by
    Simpson's rule (no scipy dependency)."""
    c = math.gamma((nu + 1) / 2) / (math.sqrt(nu * math.pi) * math.gamma(nu / 2))

    def cdf(x, steps=2000):
        h = x / steps
        f = [c * (1 + (i * h) ** 2 / nu) ** (-(nu + 1) / 2) for i in range(steps + 1)]
        return 0.5 + h / 3 * (f[0] + f[-1] + 4 * sum(f[1:-1:2]) + 2 * sum(f[2:-1:2]))

    lo, hi = 0.0, 50.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if cdf(mid) < q else (lo, mid)
    return 0.5 * (lo + hi)


def characteristic_bias(biases: list[float], p: float = 0.05) -> tuple[float, float, float]:
    """(geometric mean, standard deviation of ln, characteristic value) of a lognormal bias sample, lower p fractile
    with Vx unknown, EN 1990:2002 D.7.2 (k_n = t(n-1; 1-p) sqrt(1 + 1/n), the Student form behind table D1)."""
    n = len(biases)
    logs = [math.log(x) for x in biases]
    m = sum(logs) / n
    s = math.sqrt(sum((v - m) ** 2 for v in logs) / (n - 1))
    kn = student_t_quantile(1.0 - p, n - 1) * math.sqrt(1.0 + 1.0 / n)
    return math.exp(m), s, math.exp(m - kn * s)


def calibration_factor(sc: float) -> dict:
    """Divisor on the approach 2 peak amplitude from CALIBRATION_BANDS for a Scruton number sc:
    'credit' = max(1, lambda_k) (the calibrated amplitude is y_max / credit) and 'lambda_k' itself, which below 1
    says that approach 2 under-predicts more than 5 % of comparable chimneys (reported, not applied by default).
    Outside every band: credit 1, lambda_k None. Not a code method: a calibration on 23 measured chimneys."""
    for lo, hi, n, gm, lk in CALIBRATION_BANDS:
        if lo <= sc < hi:
            return {"band": f"{lo:g} <= Sc < {hi:g}", "n": n, "gmean": gm, "lambda_k": lk, "credit": max(1.0, lk)}
    return {"band": "outside the calibrated range", "n": 0, "gmean": None, "lambda_k": None, "credit": 1.0}


def rayleigh_blocks(range_peak: float, kp: float, n_total: float, bins: int = 400, upper: float = 8.0):
    """Cycle blocks [(range, cycles)] when the amplitudes follow a Rayleigh distribution with rms sigma = y_max / kp
    (narrow-band Gaussian response) instead of all n_total cycles at the peak y_max: range_peak is the stress range
    at y_max; amplitudes are integrated up to `upper` sigma. Only meaningful where the response is random
    (kp of (E.17) ANB above about 2); at lock-in (kp about 1.41) the amplitude is nearly constant.
    Review assumption A (reviews/vortex-conservatism-review.md), not part of EN 1991-1-4."""
    out = []
    da = upper / bins
    for i in range(bins):
        a = (i + 0.5) * da  # amplitude / sigma
        p = a * math.exp(-a * a / 2.0) * da
        out.append((range_peak * a / kp, n_total * p))
    return out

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
