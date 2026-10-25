import pytest

from solanumia_ml.authorization import (
    AuthorizationGate,
    GateStatus,
    global_authorization_status,
    status_from_evidence,
)


def _gate(identifier: int, status: GateStatus) -> AuthorizationGate:
    return AuthorizationGate(
        identifier, f"gate-{identifier}", "required", "available", status,
        "reason", "action", True,
    )


def test_global_status_requires_all_six_gates_to_be_fulfilled() -> None:
    gates = [_gate(number, GateStatus.CUMPLIDA) for number in range(1, 7)]
    assert global_authorization_status(gates) == "AUTORIZADO"
    gates[2] = _gate(3, GateStatus.NO_CUMPLIDA)
    assert global_authorization_status(gates) == "NO_AUTORIZADO"


def test_global_status_rejects_missing_or_unexpected_b3c5_gates() -> None:
    with pytest.raises(ValueError, match="exactly six"):
        global_authorization_status([_gate(1, GateStatus.CUMPLIDA)])
    with pytest.raises(ValueError, match="1 through 6"):
        global_authorization_status([_gate(number, GateStatus.CUMPLIDA) for number in range(2, 8)])


def test_evidence_status_never_promotes_partial_evidence_to_complete() -> None:
    assert status_from_evidence(complete=False) is GateStatus.NO_CUMPLIDA
    assert status_from_evidence(complete=False, partial=True) is GateStatus.PARCIAL
    assert status_from_evidence(complete=True, partial=True) is GateStatus.CUMPLIDA
