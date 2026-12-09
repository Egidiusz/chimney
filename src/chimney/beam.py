"""M0: the beam model of the pipe in one bending plane, for modes and (later) static load cases.

Timoshenko beam elements along z with two degrees of freedom per node, the lateral displacement u (mm) and the
rotation theta (rad). Units N, mm, kg; frequencies in Hz.

- Stiffness: the Timoshenko element with shear area A/2 of a thin circular tube.
- Mass: consistent translational and rotary mass with an equivalent density that adds the insulation and
  cladding to the steel; point masses lumped at their node; the elbow as a rigid mass on the top node with
  its centroid at height h above the node and offset e from the axis. In the plane of the elbow ("x") the
  offset adds m e^2 to the rotary mass (the centroid moves vertically when the top node rotates); out of the
  plane ("y") it does not, since torsion is not modelled.
- Supports restrain the lateral displacement; rotations are free.

Not calibrated beyond the closed-form tests in tests/test_beam.py and the Code_Aster beam (M1).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from chimney.case import Case

MAX_ELEMENT = 250.0  # mm
SHEAR_FACTOR = 0.5  # shear area over area for a thin circular tube


def node_levels(case: Case, max_element: float = MAX_ELEMENT) -> np.ndarray:
    """Node levels: every support, point mass, station and segment end, subdivided to at most max_element."""
    keys = {0.0, case.z_top}
    keys |= {s.z for s in case.supports} | {p.z for p in case.point_masses} | set(case.stations.values())
    for s in case.segments:
        keys |= {s.z_bottom, s.z_top}
    keys = sorted(k for k in keys if 0.0 <= k <= case.z_top)
    levels = [keys[0]]
    for a, b in zip(keys[:-1], keys[1:]):
        n = max(1, int(np.ceil((b - a) / max_element - 1e-9)))
        levels += list(np.linspace(a, b, n + 1)[1:])
    return np.array(levels)


def element_stiffness(ei: float, gas: float, length: float) -> np.ndarray:
    """Timoshenko beam element (Przemieniecki), dof order u1, theta1, u2, theta2."""
    L = length
    phi = 12.0 * ei / (gas * L**2)
    c = ei / (L**3 * (1.0 + phi))
    return c * np.array([
        [12.0, 6 * L, -12.0, 6 * L],
        [6 * L, (4 + phi) * L**2, -6 * L, (2 - phi) * L**2],
        [-12.0, -6 * L, 12.0, -6 * L],
        [6 * L, (2 - phi) * L**2, -6 * L, (4 + phi) * L**2],
    ])


def element_mass(rho_a: float, rho_i: float, length: float) -> np.ndarray:
    """Consistent translational mass (rho_a in kg/mm) and rotary inertia (rho_i in kg mm) of a beam element."""
    L = length
    trans = rho_a * L / 420.0 * np.array([
        [156.0, 22 * L, 54.0, -13 * L],
        [22 * L, 4 * L**2, 13 * L, -3 * L**2],
        [54.0, 13 * L, 156.0, -22 * L],
        [-13 * L, -3 * L**2, -22 * L, 4 * L**2],
    ])
    rot = rho_i / (30.0 * L) * np.array([
        [36.0, 3 * L, -36.0, 3 * L],
        [3 * L, 4 * L**2, -3 * L, -L**2],
        [-36.0, -3 * L, 36.0, -3 * L],
        [3 * L, -L**2, -3 * L, 4 * L**2],
    ])
    return trans + rot


@dataclass
class Model:
    z: np.ndarray  # node levels, mm
    K: np.ndarray  # stiffness, N/mm and N mm/rad
    M: np.ndarray  # mass, kg and kg mm^2
    fixed: np.ndarray  # restrained dof indices
    plane: str
    total_mass: float  # kg


def build(case: Case, plane: str = "x", cold: bool = False, max_element: float = MAX_ELEMENT) -> Model:
    """Assemble M0 for bending in the x-z plane (the plane of the elbow) or the y-z plane."""
    z = node_levels(case, max_element)
    n = len(z)
    K = np.zeros((2 * n, 2 * n))
    M = np.zeros((2 * n, 2 * n))
    mat = case.material
    e = mat.e_cold if cold else mat.e
    g = e / (2.0 * (1.0 + mat.nu))
    total = 0.0
    for i in range(n - 1):
        L = z[i + 1] - z[i]
        mid = 0.5 * (z[i] + z[i + 1])
        seg = case.segment_at(mid)
        per_mm = case.pipe_mass(mid) + case.nonstructural_mass(mid)
        rho_eq = per_mm / seg.area  # kg/mm3
        dofs = [2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 3]
        K[np.ix_(dofs, dofs)] += element_stiffness(e * seg.inertia, g * SHEAR_FACTOR * seg.area, L)
        M[np.ix_(dofs, dofs)] += element_mass(per_mm, rho_eq * seg.inertia, L)
        total += per_mm * L
    for p in case.point_masses:
        k = int(np.argmin(abs(z - p.z)))
        M[2 * k, 2 * k] += p.mass
        total += p.mass
    if case.elbow is not None:
        m, h, off = case.elbow_mass()
        k = n - 1
        in_plane = plane == case.elbow.direction
        M[2 * k, 2 * k] += m
        M[2 * k, 2 * k + 1] += m * h
        M[2 * k + 1, 2 * k] += m * h
        M[2 * k + 1, 2 * k + 1] += m * (h**2 + (off**2 if in_plane else 0.0))
        total += m
    fixed = [2 * int(np.argmin(abs(z - s.z))) for s in case.supports if "lateral" in s.restrains]
    fixed += [2 * int(np.argmin(abs(z - s.z))) + 1 for s in case.supports if "rotation" in s.restrains]
    return Model(z, K, M, np.array(sorted(fixed)), plane, total)


@dataclass
class Mode:
    frequency: float  # Hz
    u: np.ndarray  # lateral shape at the nodes, normalised to 1 at the largest |u|
    theta: np.ndarray
    modal_mass: float  # kg, for the shape as normalised


def modes(model: Model, count: int = 6) -> list[Mode]:
    """The lowest modes, by the generalised symmetric eigenproblem K x = w^2 M x on the free dof."""
    ndof = model.K.shape[0]
    free = np.setdiff1d(np.arange(ndof), model.fixed)
    K = model.K[np.ix_(free, free)]
    M = model.M[np.ix_(free, free)]
    L = np.linalg.cholesky(M)
    Li = np.linalg.inv(L)
    w2, y = np.linalg.eigh(Li @ K @ Li.T)
    x = Li.T @ y
    out = []
    for j in range(min(count, len(w2))):
        full = np.zeros(ndof)
        full[free] = x[:, j]
        u, th = full[0::2], full[1::2]
        scale = u[np.argmax(abs(u))]
        full /= scale
        out.append(Mode(float(np.sqrt(1000.0 * w2[j]) / (2 * np.pi)), full[0::2], full[1::2],
                        float(full @ model.M @ full)))
    return out
