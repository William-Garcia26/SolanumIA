"""Evidence-only evaluation of B3C-5 authorization gates.

The evaluator does not create assignments, alter groups, or make scientific
decisions.  It converts evidence supplied by a caller into the three statuses
defined by the B3C-5 operational audit.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from enum import StrEnum


class GateStatus(StrEnum):
    CUMPLIDA = "CUMPLIDA"
    PARCIAL = "PARCIAL"
    NO_CUMPLIDA = "NO_CUMPLIDA"


@dataclass(frozen=True)
class AuthorizationGate:
    """One B3C-5 gate and its evidence-based operational result."""

    identifier: int
    name: str
    required_evidence: str
    available_evidence: str
    status: GateStatus
    reason: str
    pending_action: str
    requires_human_approval: bool


def global_authorization_status(gates: Iterable[AuthorizationGate]) -> str:
    """Return AUTORIZADO only when every required gate is fulfilled."""

    rows = tuple(gates)
    if len(rows) != 6:
        raise ValueError("B3C-5 requires exactly six authorization gates")
    if {gate.identifier for gate in rows} != set(range(1, 7)):
        raise ValueError("B3C-5 gate identifiers must be exactly 1 through 6")
    return (
        "AUTORIZADO"
        if all(gate.status is GateStatus.CUMPLIDA for gate in rows)
        else "NO_AUTORIZADO"
    )


def status_from_evidence(*, complete: bool, partial: bool = False) -> GateStatus:
    """Keep missing human or scientific evidence from being treated as complete."""

    if complete:
        return GateStatus.CUMPLIDA
    return GateStatus.PARCIAL if partial else GateStatus.NO_CUMPLIDA
