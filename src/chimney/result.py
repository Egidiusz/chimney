"""The result type shared by all checks."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Check:
    name: str
    demand: float
    capacity: float
    unit: str = ""
    where: str = ""
    note: str = ""

    @property
    def utilisation(self) -> float:
        return self.demand / self.capacity if self.capacity else float("inf")

    @property
    def ok(self) -> bool:
        return self.utilisation <= 1.0

    def line(self) -> str:
        return (f"{self.name:42s} {self.where:18s} {self.demand:10.3g} / {self.capacity:10.3g} {self.unit:6s} "
                f"= {self.utilisation:5.3f} {'ok' if self.ok else 'NOT OK'}  {self.note}")
