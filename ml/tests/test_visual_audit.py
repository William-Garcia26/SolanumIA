import json
from pathlib import Path

import pytest

from solanumia_ml.visual_audit import (
    AuditCandidate,
    ImageReference,
    create_audit_html,
    resolve_image_path,
    select_candidates,
    stable_candidate_id,
    stable_image_id,
    validate_decision_export,
)


def _ref(source: str, path: str) -> ImageReference:
    return ImageReference(source, path, "label", sha256="abc", near_duplicate_hash="ahash-0")

def _candidate(first: ImageReference, second: ImageReference, distance: int, risk: str) -> AuditCandidate:
    return AuditCandidate(first, second, distance, risk)

def test_selection_is_deterministic_and_prioritizes_similarity_then_risk() -> None:
    a, b, c = _ref("one", "train/a.jpg"), _ref("two", "b.jpg"), _ref("one", "test/c.jpg")
    items = [_candidate(a, c, 1, "cruza_particiones_publicadas"), _candidate(a, b, 1, "entre_fuentes"), _candidate(b, c, 2, "entre_fuentes")]
    assert select_candidates(reversed(items), 2) == (items[1], items[0])

def test_stable_ids_are_order_independent_for_pair() -> None:
    a, b = _ref("one", "x/a.jpg"), _ref("two", "b.jpg")
    assert stable_image_id("one", "x/a.jpg") == "one:x/a.jpg"
    assert stable_candidate_id(a, b) == stable_candidate_id(b, a)

def test_path_resolution_rejects_escape(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="escapes"): resolve_image_path(tmp_path, "../outside.jpg")
    assert resolve_image_path(tmp_path, "inside.jpg") == tmp_path / "inside.jpg"

def test_decision_export_rejects_invalid_reference_and_decision() -> None:
    a, b = _ref("one", "a.jpg"), _ref("two", "b.jpg")
    candidate = _candidate(a, b, 0, "entre_fuentes")
    good = {"schema_version": 1, "decisions": [{"candidate_id": candidate.candidate_id, "first_id": a.stable_id, "second_id": b.stable_id, "decision": "duplicado_confirmado"}]}
    assert validate_decision_export(good, [candidate])[0]["decision"] == "duplicado_confirmado"
    bad = json.loads(json.dumps(good)); bad["decisions"][0]["decision"] = "automatico"
    with pytest.raises(ValueError, match="allowed"): validate_decision_export(bad, [candidate])
    bad["decisions"][0]["decision"] = "pendiente_de_revision"; bad["decisions"][0]["first_id"] = "wrong"
    with pytest.raises(ValueError, match="unknown"): validate_decision_export(bad, [candidate])

def test_html_generation_does_not_modify_original_image(tmp_path: Path) -> None:
    image = tmp_path / "a.jpg"; image.write_bytes(b"original")
    candidate = _candidate(_ref("one", "a.jpg"), _ref("one", "a.jpg"), 0, "misma_fuente")
    before = image.read_bytes()
    output = create_audit_html([candidate], {"one": tmp_path})
    assert image.read_bytes() == before
    assert "Duplicado confirmado" in output
