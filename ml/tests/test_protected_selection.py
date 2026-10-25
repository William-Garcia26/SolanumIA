from dataclasses import replace

import pytest

from solanumia_ml.experiment import first_experiment_config
from solanumia_ml.manifests import ManifestRecord
from solanumia_ml.reservation import Assignment, State
from solanumia_ml.selection import GroupApproval, select_protected_preliminary
from solanumia_ml.splitting import prepare_grouped_records
from solanumia_ml.visual_audit import AuditCandidate, ImageReference


def fixture(duplicate=False):
    config = first_experiment_config()
    raw = [ManifestRecord(image_path=f"{i}.jpg", source_dataset="dataset", source_id=c.source_id,
                          original_label=c.original_label, sha256=f"sha{i}")
           for i, c in enumerate(config.classes)]
    if duplicate:
        raw.append(replace(raw[0], image_path="duplicate.jpg"))
    labels = {(c.source_id, c.original_label): str(c.index) for c in config.classes}
    grouped = prepare_grouped_records(raw, labels)
    assignments = [Assignment(row, State.DESARROLLO_CANDIDATO, "reviewed") for row in grouped]
    approvals = {row.group_id: GroupApproval(State.DESARROLLO_CANDIDATO, "r", "d", "e")
                 for row in grouped}
    return config, raw, assignments, approvals


def select(config, raw, assignments, approvals, candidates=(), export=None, evidence=None):
    return select_protected_preliminary(raw, assignments, approvals, candidates,
                                        export or {"schema_version": 1, "decisions": []},
                                        evidence or {}, config)


def test_reproducible_and_duplicates():
    config, raw, assignments, approvals = fixture(True)
    result = select(config, raw, assignments, approvals)
    assert result == select(config, reversed(raw), reversed(assignments), approvals)
    assert len(result.assignments) == 19
    assert len(result.class_counts) == 18
    assert not result.executable_for_training
    with pytest.raises(ValueError, match="complete validated"):
        select(config, raw, assignments[:-1], approvals)


def test_missing_evidence_and_unknown_labels():
    config, raw, assignments, approvals = fixture()
    with pytest.raises(ValueError, match="explicit approval"):
        select(config, raw, assignments, {})
    with pytest.raises(ValueError, match="SHA-256"):
        select(config, [replace(raw[0], sha256=None), *raw[1:]], assignments, approvals)
    with pytest.raises(ValueError, match="Unknown source label"):
        select(config, [replace(raw[0], original_label="unknown"), *raw[1:]], assignments, approvals)


def test_excluded_and_conflicting_states():
    config, raw, assignments, approvals = fixture()
    target = assignments[0]
    for state in (State.RESERVADO_EVALUACION, State.CUARENTENA, State.PENDIENTE_DECISION):
        changed = [replace(target, state=state), *assignments[1:]]
        updated = dict(approvals)
        updated[target.record.group_id] = replace(updated[target.record.group_id], state=state)
        with pytest.raises(ValueError, match="all 18"):
            select(config, raw, changed, updated)
        with pytest.raises(ValueError, match="conflicts"):
            select(config, raw, changed, approvals)


def test_candidate_requires_decision():
    config, raw, assignments, approvals = fixture()
    a, b = raw[:2]
    edge = AuditCandidate(ImageReference(a.source_id, a.image_path, a.original_label),
                          ImageReference(b.source_id, b.image_path, b.original_label), 1, "review")
    with pytest.raises(ValueError, match="Every candidate"):
        select(config, raw, assignments, approvals, [edge])


def test_excluded_group_never_selected_when_class_remains():
    config, raw, _, _ = fixture()
    raw.append(replace(raw[0], image_path="extra.jpg", sha256="different"))
    labels = {(c.source_id, c.original_label): str(c.index) for c in config.classes}
    grouped = prepare_grouped_records(raw, labels)
    assignments = [Assignment(row, State.CUARENTENA if row.key.image_path == "extra.jpg"
                              else State.DESARROLLO_CANDIDATO, "reviewed") for row in grouped]
    approvals = {item.record.group_id: GroupApproval(item.state, "r", "d", "e")
                 for item in assignments}
    result = select(config, raw, assignments, approvals)
    assert all(item.record.key.image_path != "extra.jpg" for item in result.assignments)


def test_contradictory_group_and_unknown_approval():
    config, raw, assignments, approvals = fixture(True)
    group = next(item.record.group_id for item in assignments if item.record.key.image_path == "0.jpg")
    index = next(i for i, item in enumerate(assignments)
                 if item.record.group_id == group and item.record.key.image_path != "0.jpg")
    assignments[index] = replace(assignments[index], state=State.CUARENTENA)
    with pytest.raises(ValueError, match="crosses"):
        select(config, raw, assignments, approvals)
    config, raw, assignments, approvals = fixture()
    approvals["unknown"] = GroupApproval(State.CUARENTENA, "r", "d", "e")
    with pytest.raises(ValueError, match="explicit approval"):
        select(config, raw, assignments, approvals)


def test_positive_human_relation_must_be_grouped_and_negative_does_not_merge():
    from solanumia_ml.splitting import confirmed_groups_from_decisions

    config, raw, assignments, approvals = fixture()
    a, b = raw[:2]
    edge = AuditCandidate(ImageReference(a.source_id, a.image_path, a.original_label),
                          ImageReference(b.source_id, b.image_path, b.original_label), 1, "review")
    decision = {"candidate_id": edge.candidate_id, "first_id": edge.first.stable_id,
                "second_id": edge.second.stable_id, "decision": "fotografias_diferentes"}
    export = {"schema_version": 1, "decisions": [decision]}
    evidence = {edge.candidate_id: ("r", "d", "e")}
    assert len(select(config, raw, assignments, approvals, [edge], export, evidence).assignments) == 18
    decision["decision"] = "fotografias_relacionadas"
    with pytest.raises(ValueError, match="complete validated"):
        select(config, raw, assignments, approvals, [edge], export, evidence)
    labels = {(c.source_id, c.original_label): str(c.index) for c in config.classes}
    grouped = prepare_grouped_records(raw, labels, confirmed_groups_from_decisions(export, [edge]))
    assignments = [Assignment(row, State.DESARROLLO_CANDIDATO, "reviewed") for row in grouped]
    approvals = {row.group_id: GroupApproval(State.DESARROLLO_CANDIDATO, "r", "d", "e")
                 for row in grouped}
    assert len(select(config, raw, assignments, approvals, [edge], export, evidence).assignments) == 18


@pytest.mark.parametrize("state", [State.RESERVADO_EVALUACION, State.CUARENTENA, State.PENDIENTE_DECISION])
def test_each_non_development_state_is_excluded(state):
    config, raw, _, _ = fixture()
    raw.append(replace(raw[0], image_path="excluded.jpg", sha256="distinct"))
    labels = {(c.source_id, c.original_label): str(c.index) for c in config.classes}
    grouped = prepare_grouped_records(raw, labels)
    assignments = [Assignment(row, state if row.key.image_path == "excluded.jpg"
                              else State.DESARROLLO_CANDIDATO, "reviewed") for row in grouped]
    approvals = {item.record.group_id: GroupApproval(item.state, "r", "d", "e") for item in assignments}
    result = select(config, raw, assignments, approvals)
    assert all(item.state == State.DESARROLLO_CANDIDATO for item in result.assignments)
    assert all(item.record.key.image_path != "excluded.jpg" for item in result.assignments)


def test_selection_cap_is_deterministic_and_preserves_complete_exact_groups():
    config, raw, _, _ = fixture()
    raw.extend(replace(raw[0], image_path=f"extra-{i}.jpg", sha256=f"extra-{i // 2}")
               for i in range(730))
    labels = {(c.source_id, c.original_label): str(c.index) for c in config.classes}
    grouped = prepare_grouped_records(raw, labels)
    assignments = [Assignment(row, State.DESARROLLO_CANDIDATO, "reviewed") for row in grouped]
    approvals = {row.group_id: GroupApproval(State.DESARROLLO_CANDIDATO, "r", "d", "e") for row in grouped}
    result = select(config, raw, assignments, approvals)
    assert result == select(config, reversed(raw), reversed(assignments), approvals)
    assert len(result.assignments) <= 720
    assert len(result.class_counts) == 18 and all(count > 0 for _, _, count in result.class_counts)
    selected = {item.record.key for item in result.assignments}
    selected_groups = {item.record.group_id for item in result.assignments}
    assert all(row.key in selected for row in grouped if row.group_id in selected_groups)
