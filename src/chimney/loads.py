"""Nodal loads on M0 for the load cases of a case: self-weight, wind along the flow, guide friction.

Distributed loads are lumped half to each end node of an element. The elbow loads act at its centroid and are
carried to the top node as a force and a moment. Units N, N mm.
"""
from __future__ import annotations

import math

import numpy as np

from chimney import wind
from chimney.beam import NDOF, Model
from chimney.case import Case

G = 9.81  # m/s2


def _add_at(loads, node, force, r=(0.0, 0.0, 0.0)):
    loads[node, :3] += force
    loads[node, 3:] += np.cross(r, force)


def self_weight(case: Case, model: Model) -> np.ndarray:
    """Self-weight of pipe, insulation, cladding, point masses and elbow (G)."""
    z = model.z
    loads = np.zeros((len(z), NDOF))
    for i in range(len(z) - 1):
        mid = 0.5 * (z[i] + z[i + 1])
        w = (case.pipe_mass(mid) + case.nonstructural_mass(mid)) * (z[i + 1] - z[i]) * G
        loads[i, 2] -= w / 2
        loads[i + 1, 2] -= w / 2
    for p in case.point_masses:
        loads[int(np.argmin(abs(z - p.z))), 2] -= p.mass * G
    if model.elbow is not None:
        mass, r = model.elbow
        _add_at(loads, len(z) - 1, np.array([0.0, 0.0, -mass * G]), r)
    return loads


def wind_along(case: Case, model: Model, site: wind.Site, direction: float, cscd: float, cf: float,
               z_ground: float = 0.0) -> np.ndarray:
    """Wind in the flow direction (degrees from +x towards +y) on the pipe and the elbow (W).

    Line load cscd cf qp(ze) b per element at its top level (7.9.1 (6): ze is the top of the section considered),
    b the cladding diameter. The elbow: projected area (R + b/2) b seen along x (its own plane) and pi R b / 2
    seen along y, interpolated as |cos|, |sin| for other directions, acting at the elbow centroid."""
    z = model.z
    d = np.array([math.cos(math.radians(direction)), math.sin(math.radians(direction)), 0.0])
    loads = np.zeros((len(z), NDOF))
    for i in range(len(z) - 1):
        b = case.cladding_diameter(0.5 * (z[i] + z[i + 1])) / 1000.0
        q = site.qp((z[i + 1] - z_ground) / 1000.0)
        f = cscd * cf * q * b * (z[i + 1] - z[i]) / 1000.0  # N
        loads[i, :3] += f / 2 * d
        loads[i + 1, :3] += f / 2 * d
    if model.elbow is not None:
        _, r = model.elbow
        e = case.elbow
        b = case.cladding_diameter(case.z_top) / 1000.0
        R = e.radius / 1000.0
        a_plane, a_side = (R + b / 2) * b, math.pi * R * b / 2
        ax, ay = (a_plane, a_side) if e.direction == "x" else (a_side, a_plane)
        area = ax * abs(d[0]) + ay * abs(d[1])
        q = site.qp((case.z_top + r[2] - z_ground) / 1000.0)
        _add_at(loads, len(z) - 1, cscd * cf * q * area * d, r)
    return loads


def guide_friction(case: Case, model: Model, reactions: np.ndarray, mu: float | None = None) -> np.ndarray:
    """Vertical friction at the sliding guides (T): mu times the lateral reaction of the guide, acting downwards
    on the pipe, which grows upwards from the fixed support when it heats up. mu from the case file."""
    loads = np.zeros_like(reactions)
    for s in case.supports:
        if "vertical" in s.restrains:
            continue
        k = int(np.argmin(abs(model.z - s.z)))
        h = math.hypot(reactions[k, 0], reactions[k, 1])
        loads[k, 2] -= (s.friction if mu is None else mu) * h
    return loads
