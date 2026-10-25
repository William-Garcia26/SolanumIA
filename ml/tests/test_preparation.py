import hashlib
import json
from dataclasses import asdict, replace

import pytest

from solanumia_ml.experiment import first_experiment_config
from solanumia_ml.manifests import ManifestRecord
from solanumia_ml.preparation import _verified_inventory, prepare_preliminary_plan
from solanumia_ml.reservation import Assignment, State
from solanumia_ml.selection import GroupApproval
from solanumia_ml.splitting import prepare_grouped_records
from solanumia_ml.visual_audit import AuditCandidate, ImageReference


def synthetic():
    config = first_experiment_config()
    manifests = {}
    for source in {c.source_id for c in config.classes}:
        rows = [ManifestRecord(f"{c.index}.jpg", "dataset", c.original_label,
                               source_id=source, sha256=f"{c.index:064x}")
                for c in config.classes if c.source_id == source]
        manifests[source] = json.dumps({"schema_version": 1, "source": {"source_id": source, "name": "dataset"},
                                        "records": [asdict(row) for row in rows]}).encode()
    hashes = {source: hashlib.sha256(content).hexdigest() for source, content in manifests.items()}
    return config, manifests, hashes


def test_reference_fingerprint_and_full_inventory():
    config, manifests, hashes = synthetic()
    assert len(_verified_inventory(manifests, hashes, config)) == 18
    partial = dict(manifests)
    source = next(iter(partial))
    payload = json.loads(partial[source])
    payload["records"].pop()
    partial[source] = json.dumps(payload).encode()
    with pytest.raises(ValueError, match="fingerprint"):
        _verified_inventory(partial, hashes, config)
    with pytest.raises(ValueError, match="every source"):
        _verified_inventory({}, hashes, config)


def test_integrated_plan_is_non_executable(tmp_path, monkeypatch):
    config, manifests, hashes = synthetic()
    config = replace(config, manifest_sha256=tuple(sorted(hashes.items())))
    monkeypatch.setattr("solanumia_ml.preparation.first_experiment_config", lambda: config)
    monkeypatch.setattr("solanumia_ml.selection.first_experiment_config", lambda: config)
    rows = _verified_inventory(manifests, hashes, config)
    labels = {(c.source_id, c.original_label): str(c.index) for c in config.classes}
    grouped = prepare_grouped_records(rows, labels)
    assigned = [Assignment(row, State.DESARROLLO_CANDIDATO, "reviewed") for row in grouped]
    approvals = {row.group_id: GroupApproval(State.DESARROLLO_CANDIDATO, "reviewer", "date", "evidence") for row in grouped}
    paths = {}
    for i, (source, content) in enumerate(manifests.items()):
        path = tmp_path / f"{i}.json"
        path.write_bytes(content)
        paths[source] = path
    args = (paths, assigned, approvals, (), {"schema_version": 1, "decisions": []}, {})
    plan = prepare_preliminary_plan(*args, candidate_completeness_evidence="synthetic queue reviewed")
    assert not plan.executable_for_training and not plan.selection.executable_for_training
    assert len(plan.selection.assignments) == 18
    assert plan.config.seed == 20261024
    with pytest.raises(ValueError, match="completeness evidence"):
        prepare_preliminary_plan(*args, candidate_completeness_evidence="")
    with pytest.raises(ValueError, match="complete validated"):
        prepare_preliminary_plan(paths, assigned[:-1], approvals, (), args[4], {}, candidate_completeness_evidence="reviewed")


@pytest.fixture
def integration(tmp_path, monkeypatch):
    config, manifests, hashes = synthetic()
    config = replace(config, manifest_sha256=tuple(sorted(hashes.items())))
    monkeypatch.setattr("solanumia_ml.preparation.first_experiment_config", lambda: config)
    monkeypatch.setattr("solanumia_ml.selection.first_experiment_config", lambda: config)
    rows = _verified_inventory(manifests, hashes, config)
    labels = {(c.source_id, c.original_label): str(c.index) for c in config.classes}
    grouped = prepare_grouped_records(rows, labels)
    assigned = [Assignment(row, State.DESARROLLO_CANDIDATO, "reviewed") for row in grouped]
    approvals = {row.group_id: GroupApproval(State.DESARROLLO_CANDIDATO, "reviewer", "date", "evidence") for row in grouped}
    paths = {}
    for index, (source, content) in enumerate(manifests.items()):
        path = tmp_path / f"{index}.json"
        path.write_bytes(content)
        paths[source] = path
    return config, rows, paths, assigned, approvals


def test_integration_rejects_unknown_candidate_and_missing_decisions(integration):
    _, rows, paths, assigned, approvals = integration
    first, second = rows[:2]
    a = ImageReference(first.source_id, first.image_path, first.original_label)
    b = ImageReference(second.source_id, second.image_path, second.original_label)
    edge = AuditCandidate(a, b, 1, "review")
    export = {"schema_version": 1, "decisions": []}
    def prepare(candidate, decisions=export, evidence=None):
        return prepare_preliminary_plan(paths, assigned, approvals, [candidate], decisions,
                                        evidence or {}, candidate_completeness_evidence="reviewed")
    with pytest.raises(ValueError, match="provenance"):
        prepare(replace(edge, second=replace(b, image_path="unknown.jpg")))
    with pytest.raises(ValueError, match="provenance"):
        prepare(replace(edge, second=replace(b, original_label="unknown")))
    with pytest.raises(ValueError, match="Every candidate"):
        prepare(edge)
    decision = {"candidate_id": edge.candidate_id, "first_id": a.stable_id,
                "second_id": b.stable_id, "decision": "fotografias_diferentes"}
    reviewed = {"schema_version": 1, "decisions": [decision]}
    with pytest.raises(ValueError, match="Every candidate"):
        prepare(edge, reviewed)
    with pytest.raises(ValueError, match="reviewer, date and evidence"):
        prepare(edge, reviewed, {edge.candidate_id: ("reviewer", "", "evidence")})
    plan = prepare(edge, reviewed, {edge.candidate_id: ("reviewer", "date", "evidence")})
    assert plan.selection.candidate_evidence == ((edge.candidate_id, ("fotografias_diferentes", "reviewer", "date", "evidence")),)


def test_integrated_plan_configuration_and_traceability(integration):
    config, _, paths, assigned, approvals = integration
    args = (paths, assigned, approvals, (), {"schema_version": 1, "decisions": []}, {})
    plan = prepare_preliminary_plan(*args, candidate_completeness_evidence="reviewed")
    reversed_plan = prepare_preliminary_plan(paths, reversed(assigned), approvals, (), args[4], {},
                                            candidate_completeness_evidence="reviewed")
    assert plan == reversed_plan
    assert plan.manifest_sha256 == tuple(sorted(config.manifest_sha256))
    assert plan.selection.approvals == tuple(sorted(approvals.items()))
    assert {(source, label) for source, label, count in plan.selection.class_counts if count} == {
        (c.source_id, c.original_label) for c in config.classes}
    assert (config.seed, config.architecture, config.image_size, config.batch_size, config.epochs) == (
        20261024, "MobileNetV2", (224, 224), 16, 3)
    assert (config.resource_limits.device, config.resource_limits.max_images,
            config.resource_limits.pretrained_weights) == ("cpu", 720, "none")
    assert (plan.tensorflow_version, plan.keras_version) == ("2.21.0", "3.15.1")


def test_inventory_rejects_duplicate_and_invalid_identifiers():
    config, manifests, hashes = synthetic()
    source = next(iter(manifests))
    payload = json.loads(manifests[source])
    payload["records"].append(payload["records"][0])
    manifests[source] = json.dumps(payload).encode()
    hashes[source] = hashlib.sha256(manifests[source]).hexdigest()
    with pytest.raises(ValueError, match="Duplicate manifest"):
        _verified_inventory(manifests, hashes, config)
    payload["records"].pop()
    payload["records"][0]["image_path"] = "../outside.jpg"
    manifests[source] = json.dumps(payload).encode()
    hashes[source] = hashlib.sha256(manifests[source]).hexdigest()
    with pytest.raises(ValueError, match="identity or provenance"):
        _verified_inventory(manifests, hashes, config)
