"""Conservative, in-memory reservation proposals; never authorizes training."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from enum import StrEnum

from .splitting import RecordKey, SplitPlanningRecord
from .visual_audit import AuditCandidate


class State(StrEnum):
    DESARROLLO_CANDIDATO = "DESARROLLO_CANDIDATO"
    RESERVADO_EVALUACION = "RESERVADO_EVALUACION"
    CUARENTENA = "CUARENTENA"
    PENDIENTE_DECISION = "PENDIENTE_DECISION"


@dataclass(frozen=True)
class Assignment:
    record: SplitPlanningRecord
    state: State
    reason: str


@dataclass(frozen=True)
class Proposal:
    assignments: tuple[Assignment, ...]
    unresolved_crossings: int
    coverage: tuple[tuple[str, str, str, int], ...]
    blocking_reason: str


def proposed_exclusion_groups(
    records: Iterable[SplitPlanningRecord],
    relations: Mapping[str, tuple[RecordKey, RecordKey]],
) -> dict[str, tuple[str, ...]]:
    """Find complete existing groups touched by proposed exclusion relations.

    This does not merge groups, approve a quarantine, or resolve a relation.
    Missing endpoints fail closed; callers must supply the complete inventory.
    """
    rows = tuple(records)
    by_key = {row.key: row for row in rows}
    if len(by_key) != len(rows) or any(not row.group_id for row in rows):
        raise ValueError("Invalid or repeated inventory record")
    result: dict[str, set[str]] = {}
    for relation, endpoints in relations.items():
        if not relation or len(endpoints) != 2 or any(key not in by_key for key in endpoints):
            raise ValueError("Invalid relation or missing inventory endpoint")
        for key in endpoints:
            result.setdefault(by_key[key].group_id, set()).add(relation)
    return {group: tuple(sorted(names)) for group, names in sorted(result.items())}


def propose_reservations(
    records: Iterable[SplitPlanningRecord],
    candidates: Iterable[AuditCandidate],
    intents: Mapping[str, tuple[State, str]],
    *,
    valid_labels: set[tuple[str, str]],
    decisions: Mapping[str, tuple[str, str, str, str]] | None = None,
) -> Proposal:
    """Apply group intentions and suspend both ends of unresolved crossings.

    Input decisions must already have been validated against a reviewed export.
    Similarity alone never merges groups. No selection of records is returned.
    """
    rows = tuple(sorted(records, key=lambda row: row.key))
    edges = tuple(candidates)
    decisions = decisions or {}
    by_key = {row.key: row for row in rows}
    if len(by_key) != len(rows):
        raise ValueError("Repeated record")
    groups = {row.group_id for row in rows}
    if not groups or "" in groups or set(intents) - groups:
        raise ValueError("Invalid or unknown group")
    if any((row.key.source_id, row.original_label) not in valid_labels for row in rows):
        raise ValueError("Invalid source-specific original label")
    states = {group: (State.PENDIENTE_DECISION, "Sin decisión documentada") for group in groups}
    for group, (state, reason) in intents.items():
        if not isinstance(state, State) or not isinstance(reason, str) or not reason.strip():
            raise ValueError("State and assignment reason are required")
        states[group] = (state, reason)
    known = {candidate.candidate_id for candidate in edges}
    if len(known) != len(edges) or set(decisions) - known:
        raise ValueError("Duplicate or unknown candidate decision")
    if any(len(value) != 4 or any(not isinstance(part, str) or not part.strip()
                                  for part in value) for value in decisions.values()):
        raise ValueError("Decision requires reviewer, date and evidence")
    crossings = []
    for edge in edges:
        first = RecordKey(edge.first.source_id, edge.first.image_path)
        second = RecordKey(edge.second.source_id, edge.second.image_path)
        if first not in by_key or second not in by_key:
            raise ValueError("Candidate references unknown record")
        a, b = by_key[first].group_id, by_key[second].group_id
        decision = decisions[edge.candidate_id][0] if edge.candidate_id in decisions else "pendiente_de_revision"
        if decision not in {"pendiente_de_revision", "fotografias_diferentes",
                            "duplicado_confirmado", "fotografias_relacionadas"}:
            raise ValueError("Invalid human decision")
        if decision in {"duplicado_confirmado", "fotografias_relacionadas"} and a != b:
            raise ValueError("Positive decision was not grouped")
        if decision == "fotografias_diferentes" and a == b:
            raise ValueError("Negative decision conflicts with confirmed group")
        if decision == "pendiente_de_revision" and {
            states[a][0], states[b][0]
        } == {State.DESARROLLO_CANDIDATO, State.RESERVADO_EVALUACION}:
            crossings.append((a, b))
    # Calculate crossings against the original intentions, independently of iteration order.
    for a, b in crossings:
        for group in (a, b):
            states[group] = (State.PENDIENTE_DECISION, "Similitud no resuelta con reserva/desarrollo")
    assignments = tuple(Assignment(row, *states[row.group_id]) for row in rows)
    validate_assignments(assignments, valid_labels)
    counts = Counter((item.record.key.source_id, item.record.original_label, item.state.value)
                     for item in assignments)
    missing = sorted(label for label in valid_labels if any(
        counts[(*label, state.value)] == 0
        for state in (State.DESARROLLO_CANDIDATO, State.RESERVADO_EVALUACION)
    ))
    reason = "Reserva provisional y selección experimental requieren revisión y aprobación humana; entrenamiento bloqueado."
    if missing:
        reason += f" Sin cobertura en desarrollo o reserva para {len(missing)} etiquetas."
    if sum(item.state == State.DESARROLLO_CANDIDATO for item in assignments) < 720:
        reason += " Menos de 720 imágenes elegibles en desarrollo."
    return Proposal(assignments, len(crossings),
                    tuple((*key, count) for key, count in sorted(counts.items())),
                    reason)


def validate_assignments(assignments: Iterable[Assignment], valid_labels: set[tuple[str, str]]) -> None:
    """Reject duplicate records, split groups, invalid labels and missing provenance."""
    seen: set[RecordKey] = set()
    groups: dict[str, State] = {}
    for item in assignments:
        row = item.record
        if row.key in seen:
            raise ValueError("Repeated record in assignments")
        seen.add(row.key)
        if (not row.key.source_id or not row.key.image_path or not row.source_dataset
                or not row.group_id or (row.key.source_id, row.original_label) not in valid_labels
                or not isinstance(item.state, State) or not item.reason.strip()):
            raise ValueError("Invalid label, provenance, state or reason")
        if groups.setdefault(row.group_id, item.state) != item.state:
            raise ValueError("Confirmed group crosses states")
