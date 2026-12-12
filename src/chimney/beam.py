"""M0: the beam model of the pipe in 3D, for modes and static load cases.

Timoshenko beam elements along the z axis with six degrees of freedom per node, (ux, uy, uz, rx, ry, rz), in mm
and rad. Units N, mm, kg; frequencies in Hz.

- Stiffness: axial EA, torsion GJ (J = 2I for a circular tube) and, in each bending plane, the Timoshenko
  element with shear area A/2 of a thin circular tube. In the x-z plane the rotation ry equals dux/dz; in the
  y-z plane rx equals -duy/dz.
- Mass: consistent translational, axial, torsional and rotary mass with an equivalent density that adds the
  insulation and cladding to the steel; point masses lumped at their node (translation only); the elbow as a
  rigid mass whose centroid sits at r = (ex, ey, h) from the top node, so that it couples bending, torsion
  and axial motion exactly as an eccentric mass does.
- Supports: "lateral" holds ux and uy, "vertical" holds uz and the torsion rz, "rotation" holds rx and ry.
- Tower (optional case [tower], C7): the carrying lattice tower as an equivalent Timoshenko cantilever (EI from the
  legs, shear stiffness from the bracing), fixed at its base, with its own mass, appended after the pipe nodes. The
  guides named in [tower] links are then not fixed but tie the pipe's ux, uy to the tower node at the same level by
  a spring k_link (N/mm), or k_link_x and k_link_y per direction. Mode shapes and static results are cut to the pipe nodes (the full vectors stay in
  Mode.shape for inertia loads); the link forces are reported as the guide reactions. Not calibrated: the tower
  equivalent beam has no reference result yet.

Static loads are nodal: distributed loads are lumped to the nodes, which with elements of at most 250 mm gives
section forces at the nodes to well within the accuracy of the loads. Tested against closed-form beam results
(tests/test_beam.py) and against the Code_Aster beam M1 (tests/test_aster_beam.py).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from chimney.case import Case

MAX_ELEMENT = 250.0  # mm
SHEAR_FACTOR = 0.5  # shear area over area for a thin circular tube
NDOF = 6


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


def bending_stiffness(ei: float, gas: float, length: float) -> np.ndarray:
    """Timoshenko beam element (Przemieniecki), dof order w1, theta1, w2, theta2 with theta = dw/dz."""
    L = length
    phi = 12.0 * ei / (gas * L**2)
    c = ei / (L**3 * (1.0 + phi))
    return c * np.array([
        [12.0, 6 * L, -12.0, 6 * L],
        [6 * L, (4 + phi) * L**2, -6 * L, (2 - phi) * L**2],
        [-12.0, -6 * L, 12.0, -6 * L],
        [6 * L, (2 - phi) * L**2, -6 * L, (4 + phi) * L**2],
    ])


def bending_mass(rho_a: float, rho_i: float, length: float) -> np.ndarray:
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


def _rod(value: float, length: float, consistent: bool) -> np.ndarray:
    if consistent:
        return value * length / 6.0 * np.array([[2.0, 1.0], [1.0, 2.0]])
    return value / length * np.array([[1.0, -1.0], [-1.0, 1.0]])


def element_matrices(e: float, g: float, area: float, inertia: float, per_mm: float, length: float):
    """12 x 12 stiffness and mass of a vertical tube element, dof (ux, uy, uz, rx, ry, rz) at each end."""
    k = np.zeros((12, 12))
    m = np.zeros((12, 12))
    rho_eq = per_mm / area
    kb = bending_stiffness(e * inertia, g * SHEAR_FACTOR * area, length)
    mb = bending_mass(per_mm, rho_eq * inertia, length)
    # x-z plane: (ux, ry) with ry = dux/dz; y-z plane: (uy, -rx)
    for dofs, signs in (([0, 4, 6, 10], [1, 1, 1, 1]), ([1, 3, 7, 9], [1, -1, 1, -1])):
        t = np.diag(signs)
        k[np.ix_(dofs, dofs)] += t @ kb @ t
        m[np.ix_(dofs, dofs)] += t @ mb @ t
    for dofs, stiff, mass in (([2, 8], e * area, per_mm), ([5, 11], g * 2 * inertia, rho_eq * 2 * inertia)):
        k[np.ix_(dofs, dofs)] += _rod(stiff, length, False)
        m[np.ix_(dofs, dofs)] += _rod(mass, length, True)
    return k, m


def rigid_mass(mass: float, r: tuple[float, float, float]) -> np.ndarray:
    """6 x 6 mass matrix of a point mass at offset r from a node, in the node's (u, theta) dof."""
    x, y, z = r
    R = np.array([[0.0, -z, y], [z, 0.0, -x], [-y, x, 0.0]])  # R @ a = r x a
    out = np.zeros((6, 6))
    out[:3, :3] = mass * np.eye(3)
    out[:3, 3:] = -mass * R  # velocity of the mass: u + theta x r = u - R theta
    out[3:, :3] = mass * R
    out[3:, 3:] = -mass * R @ R
    return out


@dataclass
class Model:
    z: np.ndarray  # node levels, mm
    K: np.ndarray  # N/mm, N mm/rad
    M: np.ndarray  # kg, kg mm, kg mm^2
    fixed: np.ndarray  # restrained dof indices
    total_mass: float  # kg
    elements: list  # (stiffness 12 x 12, length) per element
    elbow: tuple[float, tuple[float, float, float]] | None  # mass and offset from the top node
    n_pipe: int | None = None  # pipe nodes when a tower is appended (case [tower]); None without a tower
    links: tuple = ()  # (pipe node, tower node, k_link N/mm) per guide tied to the tower


def build(case: Case, cold: bool = False, max_element: float = MAX_ELEMENT) -> Model:
    z = node_levels(case, max_element)
    n = len(z)
    K = np.zeros((NDOF * n, NDOF * n))
    M = np.zeros_like(K)
    mat = case.material
    e = mat.e_cold if cold else mat.e
    g = e / (2.0 * (1.0 + mat.nu))
    total, elements = 0.0, []
    for i in range(n - 1):
        L = z[i + 1] - z[i]
        mid = 0.5 * (z[i] + z[i + 1])
        seg = case.segment_at(mid)
        per_mm = case.pipe_mass(mid) + case.nonstructural_mass(mid)
        ke, me = element_matrices(e, g, seg.area, seg.inertia, per_mm, L)
        dofs = list(range(NDOF * i, NDOF * i + 12))
        K[np.ix_(dofs, dofs)] += ke
        M[np.ix_(dofs, dofs)] += me
        elements.append((ke, L))
        total += per_mm * L
    for p in case.point_masses:
        k = int(np.argmin(abs(z - p.z)))
        for d in range(3):
            M[NDOF * k + d, NDOF * k + d] += p.mass
        total += p.mass
    elbow = None
    if case.elbow is not None:
        mass, h, off = case.elbow_mass()
        r = (off, 0.0, h) if case.elbow.direction == "x" else (0.0, off, h)
        top = list(range(NDOF * (n - 1), NDOF * n))
        M[np.ix_(top, top)] += rigid_mass(mass, r)
        total += mass
        elbow = (mass, r)
    tower = case.raw.get("tower")
    linked = set(tower["links"]) if tower else set()
    fixed = []
    for s in case.supports:
        k = NDOF * int(np.argmin(abs(z - s.z)))
        if "lateral" in s.restrains and s.name not in linked:
            fixed += [k, k + 1]
        if "vertical" in s.restrains:
            fixed += [k + 2, k + 5]
        if "rotation" in s.restrains:
            fixed += [k + 3, k + 4]
    if not tower:
        return Model(z, K, M, np.array(sorted(fixed)), total, elements, elbow)
    return _append_tower(case, tower, z, K, M, fixed, total, elements, elbow)


def _append_tower(case, tower, z, K, M, fixed, total, elements, elbow):
    """Tower nodes at the pipe levels up to the tower top, Timoshenko bending in x-z and y-z, base fixed."""
    n = len(z)
    zt = z[z <= tower["z_top"] + 1e-6]
    if tower.get("z_base", 0.0) < zt[0] - 1e-6:  # tower base below the pipe base (C7: 310 mm)
        zt = np.concatenate(([tower["z_base"]], zt))
    nt = len(zt)
    N = NDOF * (n + nt)
    K2, M2 = np.zeros((N, N)), np.zeros((N, N))
    K2[:NDOF * n, :NDOF * n], M2[:NDOF * n, :NDOF * n] = K, M
    off = NDOF * n
    for i in range(nt - 1):
        L = zt[i + 1] - zt[i]
        kb = bending_stiffness(tower["ei"], tower["gas"], L)
        mb = bending_mass(tower["mass_per_mm"], 0.0, L)
        for dofs, signs in (([0, 4, 6, 10], [1, 1, 1, 1]), ([1, 3, 7, 9], [1, -1, 1, -1])):
            t = np.diag(signs)
            g = [off + NDOF * i + d for d in dofs]
            K2[np.ix_(g, g)] += t @ kb @ t
            M2[np.ix_(g, g)] += t @ mb @ t
        total += tower["mass_per_mm"] * L
    for pm in tower.get("point_mass", ()):
        k = off + NDOF * int(np.argmin(abs(zt - pm["z"])))
        M2[k, k] += pm["mass"]
        M2[k + 1, k + 1] += pm["mass"]
        total += pm["mass"]
    for i in range(nt):  # axial and torsion of the tower not modelled; base fixed
        fixed += [off + NDOF * i + 2, off + NDOF * i + 5]
    fixed += [off, off + 1, off + 3, off + 4]
    links = []
    kl = tower.get("k_link", 1e7)
    kxy = (tower.get("k_link_x", kl), tower.get("k_link_y", kl))  # N/mm per direction (C7-R4a), default k_link
    for s in case.supports:
        if s.name in tower["links"]:
            p, t = int(np.argmin(abs(z - s.z))), int(np.argmin(abs(zt - s.z)))
            for d in (0, 1):
                kl = kxy[d]
                a, b = NDOF * p + d, off + NDOF * t + d
                K2[a, a] += kl
                K2[b, b] += kl
                K2[a, b] -= kl
                K2[b, a] -= kl
            links.append((p, t, kxy))
    return Model(z, K2, M2, np.array(sorted(set(fixed))), total, elements, elbow, n, tuple(links))


@dataclass
class Mode:
    frequency: float  # Hz
    shape: np.ndarray  # (nodes, 6), normalised to 1 on the largest translation (with a tower: pipe and tower nodes)
    modal_mass: float  # kg, for the shape as normalised
    n_pipe: int | None = None  # with a tower: ux, uy are the pipe nodes only

    @property
    def ux(self):
        return self.shape[:self.n_pipe, 0]

    @property
    def uy(self):
        return self.shape[:self.n_pipe, 1]

    @property
    def kind(self) -> str:
        """'x' or 'y' for a bending mode by its larger lateral translation, 'axial/torsion' if neither leads."""
        ax, ay, az = (abs(self.shape[:, d]).max() for d in range(3))
        if max(ax, ay) < 0.5 * az or max(ax, ay) < 1e-3:
            return "axial/torsion"
        return "x" if ax >= ay else "y"


def _free(model: Model) -> np.ndarray:
    return np.setdiff1d(np.arange(model.K.shape[0]), model.fixed)


def modes(model: Model, count: int = 12) -> list[Mode]:
    """The lowest modes, by the generalised symmetric eigenproblem K x = w^2 M x on the free dof."""
    free = _free(model)
    K = model.K[np.ix_(free, free)]
    M = model.M[np.ix_(free, free)]
    Li = np.linalg.inv(np.linalg.cholesky(M))
    w2, y = np.linalg.eigh(Li @ K @ Li.T)
    x = Li.T @ y
    out = []
    for j in range(min(count, len(w2))):
        full = np.zeros(model.K.shape[0])
        full[free] = x[:, j]
        shape = full.reshape(-1, NDOF)
        trans = shape[:model.n_pipe, :3]  # normalised on the pipe
        k = np.unravel_index(np.argmax(abs(trans)), trans.shape)
        full /= trans[k]
        out.append(Mode(float(np.sqrt(1000.0 * w2[j]) / (2 * np.pi)), full.reshape(-1, NDOF).copy(),
                        float(full @ model.M @ full), model.n_pipe))
    return out


@dataclass
class Static:
    """Result of a static load case: displacements, reactions and section forces at the nodes."""

    z: np.ndarray
    u: np.ndarray  # (nodes, 6) displacements, mm and rad
    reactions: np.ndarray  # (nodes, 6) support reactions, N and N mm
    N: np.ndarray  # axial force, N, tension positive, in the section just above each node (just below the top)
    Vx: np.ndarray
    Vy: np.ndarray
    Mx: np.ndarray  # N mm
    My: np.ndarray
    T: np.ndarray

    @property
    def M(self) -> np.ndarray:
        return np.hypot(self.Mx, self.My)

    @property
    def V(self) -> np.ndarray:
        return np.hypot(self.Vx, self.Vy)


def solve(model: Model, loads: np.ndarray) -> Static:
    """Solve K u = F for nodal loads (nodes, 6) in N and N mm."""
    F = np.zeros(model.K.shape[0])
    f_in = np.asarray(loads, dtype=float).reshape(-1)
    F[:len(f_in)] = f_in  # pipe loads only, or a full vector (inertia loads with a tower)
    free = _free(model)
    u = np.zeros_like(F)
    u[free] = np.linalg.solve(model.K[np.ix_(free, free)], F[free])
    reactions = (model.K @ u - F).reshape(-1, NDOF)
    n = len(model.z)
    if model.n_pipe is not None:  # guide reactions = link forces on the pipe (as a support reaction)
        ur = u.reshape(-1, NDOF)
        reactions = reactions[:n].copy()
        for p, t, kxy in model.links:
            reactions[p, :2] = -np.asarray(kxy) * (ur[p, :2] - ur[n + t, :2])
    sec = np.zeros((n, 6))
    for i, (ke, _) in enumerate(model.elements):
        f = ke @ u[NDOF * i:NDOF * i + 12]
        # internal forces in the cut just above node i: minus the end forces at the element's lower end, which
        # makes N tension positive; at the top node, the end forces at the upper end of the last element
        sec[i] = -f[:6]
        if i == n - 2:
            sec[n - 1] = f[6:]
    return Static(model.z, u.reshape(-1, NDOF)[:n], reactions, sec[:, 2], sec[:, 0], sec[:, 1], sec[:, 3], sec[:, 4],
                  sec[:, 5])
