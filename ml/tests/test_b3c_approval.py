import csv
import hashlib
import io
import json
from dataclasses import replace
from datetime import date

import pytest
from PIL import Image
from test_preparation import integration  # noqa: F401

from solanumia_ml.b3c_approval import _validate_b3c_approval, verify_b3c_approval
from solanumia_ml.b3c_registry import register_approval, revoke_approval
from solanumia_ml.exceptions import ExperimentalStepPending
from solanumia_ml.real_trainer import train_real_selection
from solanumia_ml.reservation import State


def encode(value):
    return json.dumps(value, sort_keys=True).encode()


def sha(value):
    return hashlib.sha256(value).hexdigest()


@pytest.fixture
def contract(request, tmp_path, monkeypatch):
    config, _, paths, assignments, approvals = request.getfixturevalue("integration")
    roots = {source: tmp_path / str(i) for i, source in enumerate(paths)}
    fields = ("image_id", "source_id", "original_label", "relative_path", "component_id",
              "proposed_partition", "authorization_status", "selection_version")
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    for item in assignments:
        row = item.record
        root = roots[row.key.source_id]
        root.mkdir(exist_ok=True)
        Image.new("RGB", (2, 2), (int(row.canonical_label) * 10, 30, 50)).save(root / row.key.image_path)
        writer.writerow(dict(zip(fields, (f"{row.key.source_id}:{row.key.image_path}",
            row.key.source_id, row.original_label, row.key.image_path, row.group_id,
            "desarrollo", "AUTORIZADO", "synthetic-v1"))))
    for source, path in paths.items():
        inventory = json.loads(path.read_bytes())
        for row in inventory["records"]:
            row["sha256"] = sha((roots[source] / row["image_path"]).read_bytes())
        path.write_text(json.dumps(inventory), encoding="utf-8")
    config = replace(config, manifest_sha256=tuple(sorted(
        (source, sha(path.read_bytes())) for source, path in paths.items()
    )))
    monkeypatch.setattr("solanumia_ml.b3c_approval.first_experiment_config", lambda: config)
    monkeypatch.setattr("solanumia_ml.preparation.first_experiment_config", lambda: config)
    monkeypatch.setattr("solanumia_ml.selection.first_experiment_config", lambda: config)
    manifest = output.getvalue().encode()
    evidence = {i: encode({"gate_id": i, "manifest_sha256": sha(manifest),
        "selection_version": "synthetic-v1", "status": "CUMPLIDA", "reference": "synthetic"})
        for i in range(1, 7)}
    doc = {"schema_version": 1, "manifest_sha256": sha(manifest),
           "selection_version": "synthetic-v1", "seed": config.seed,
           "sources_labels": sorted([c.source_id, c.original_label] for c in config.classes),
           "reviewer": "synthetic", "approved_on": "2026-01-01", "expires_on": "2027-01-01",
           "scope": "synthetic", "limitations": "no training", "status": "AUTORIZADO",
           "gates": [{"id": i, "sha256": sha(evidence[i])} for i in range(1, 7)]}
    kwargs = {"roots": roots, "manifest_paths": paths, "assignments": assignments, "approvals": approvals,
              "candidates": (), "decision_export": {"schema_version": 1, "decisions": []},
              "decision_evidence": {}, "candidate_completeness_evidence": "synthetic",
              "today": date(2026, 10, 25)}
    return doc, manifest, evidence, kwargs


def verify(doc, manifest, evidence, kwargs):
    payload = encode(doc)
    return _validate_b3c_approval(payload, manifest, evidence, **kwargs)


def test_complete_synthetic_contract_keeps_training_blocked(contract):
    doc, manifest, evidence, kwargs = contract
    result = verify(doc, manifest, evidence, kwargs)
    assert result.manifest_sha256 == sha(manifest)
    with pytest.raises(ExperimentalStepPending):
        train_real_selection(result)


def test_missing_untrusted_and_modified(contract, tmp_path):
    doc, manifest, evidence, kwargs = contract
    with pytest.raises(ValueError, match="absent"):
        verify_b3c_approval(b"", manifest, evidence, registry_path=tmp_path, **kwargs)
    with pytest.raises(ValueError, match="not registered"):
        verify_b3c_approval(encode(doc), manifest, evidence, registry_path=tmp_path, **kwargs)
    with pytest.raises(ValueError, match="fingerprint"):
        verify(doc, manifest + b" ", evidence, kwargs)
    doc["manifest_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="fingerprint"):
        verify(doc, manifest, evidence, kwargs)


@pytest.mark.parametrize("change", ["status", "expired", "seed", "labels", "missing", "selection"])
def test_incomplete_or_contradictory(contract, change):
    doc, manifest, evidence, kwargs = contract
    if change == "status":
        doc["status"] = "NO_AUTORIZADO"
    elif change == "expired":
        doc["expires_on"] = "2026-01-01"
    elif change == "seed":
        doc["seed"] += 1
    elif change == "labels":
        doc["sources_labels"].pop()
    elif change == "missing":
        evidence.pop(1)
    else:
        evidence[1] = encode({"gate_id": 1, "manifest_sha256": sha(manifest),
            "selection_version": "other", "status": "CUMPLIDA", "reference": "synthetic"})
        doc["gates"][0]["sha256"] = sha(evidence[1])
    with pytest.raises(ValueError):
        verify(doc, manifest, evidence, kwargs)


def test_reserved_assignment_is_rejected(contract):
    doc, manifest, evidence, kwargs = contract
    kwargs["assignments"] = [replace(kwargs["assignments"][0], state=State.RESERVADO_EVALUACION),
                             *kwargs["assignments"][1:]]
    with pytest.raises(ValueError):
        verify(doc, manifest, evidence, kwargs)


@pytest.mark.parametrize("field,value", [
    ("component_id", "wrong-component"),
    ("proposed_partition", "evaluacion_provisional"),
    ("authorization_status", "NO_AUTORIZADO"),
    ("image_id", "wrong-identity"),
])
def test_reanchored_inconsistent_csv_is_rejected(contract, field, value):
    doc, manifest, evidence, kwargs = contract
    reader = csv.DictReader(io.StringIO(manifest.decode()))
    rows = list(reader)
    rows[0][field] = value
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=reader.fieldnames)
    writer.writeheader()
    writer.writerows(rows)
    altered = output.getvalue().encode()
    doc["manifest_sha256"] = sha(altered)
    for i in range(1, 7):
        row = json.loads(evidence[i])
        row["manifest_sha256"] = sha(altered)
        evidence[i] = encode(row)
        doc["gates"][i - 1]["sha256"] = sha(evidence[i])
    with pytest.raises(ValueError):
        verify(doc, altered, evidence, kwargs)


def test_registry_registration_verification_and_revocation(contract, tmp_path, monkeypatch):
    doc, manifest, evidence, kwargs = contract
    payload = encode(doc)
    monkeypatch.setattr("solanumia_ml.b3c_registry._confirm", lambda *args: None)
    register_approval(tmp_path, payload, manifest, evidence, **kwargs)
    result = verify_b3c_approval(payload, manifest, evidence, registry_path=tmp_path, **kwargs)
    assert result.approval_sha256 == sha(payload)
    with pytest.raises(ValueError, match="fingerprint"):
        verify_b3c_approval(payload, manifest + b" ", evidence, registry_path=tmp_path, **kwargs)
    modified = dict(evidence)
    modified[1] += b" "
    with pytest.raises(ValueError, match="fingerprint"):
        verify_b3c_approval(payload, manifest, modified, registry_path=tmp_path, **kwargs)
    revoke_approval(tmp_path, payload, reason="synthetic revocation")
    with pytest.raises(ValueError, match="revoked"):
        verify_b3c_approval(payload, manifest, evidence, registry_path=tmp_path, **kwargs)


def test_registry_absent_and_noninteractive_write(contract, tmp_path, monkeypatch):
    doc, manifest, evidence, kwargs = contract
    payload = encode(doc)
    with pytest.raises(ValueError, match="Registry absent"):
        verify_b3c_approval(payload, manifest, evidence, registry_path=tmp_path / "missing", **kwargs)
    monkeypatch.setattr("solanumia_ml.b3c_registry.sys.stdin.isatty", lambda: False)
    with pytest.raises(PermissionError, match="Interactive"):
        register_approval(tmp_path, payload, manifest, evidence, **kwargs)
    assert not (tmp_path / (sha(payload) + ".json")).exists()


def test_registry_read_and_write_permission_failures(contract, tmp_path, monkeypatch):
    doc, manifest, evidence, kwargs = contract
    payload = encode(doc)
    monkeypatch.setattr("solanumia_ml.b3c_registry._confirm", lambda *args: None)
    monkeypatch.setattr("solanumia_ml.b3c_registry.os.open", lambda *args: (_ for _ in ()).throw(PermissionError()))
    with pytest.raises(PermissionError):
        register_approval(tmp_path, payload, manifest, evidence, **kwargs)
    monkeypatch.setattr("pathlib.Path.read_bytes", lambda *args: (_ for _ in ()).throw(PermissionError()))
    with pytest.raises(PermissionError):
        verify_b3c_approval(payload, manifest, evidence, registry_path=tmp_path, **kwargs)


def test_caller_hash_argument_is_not_supported(contract, tmp_path):
    doc, manifest, evidence, kwargs = contract
    with pytest.raises(TypeError):
        verify_b3c_approval(encode(doc), manifest, evidence, registry_path=tmp_path,
                            trusted_approval_sha256=sha(encode(doc)), **kwargs)
