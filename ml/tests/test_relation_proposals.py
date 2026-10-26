import copy
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("relation_validator", ROOT / "ml/scripts/validate_relation_proposals.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
REPORT = MODULE.REPORT.read_text(encoding="utf-8")
RAW = (ROOT / "reports/relaciones-propuestas-validadas.json").read_text(encoding="utf-8")


def test_preserves_proposals_and_pending():
    payload = MODULE.validate(RAW, REPORT)
    assert len(payload["decisions"]) == 18
    assert all(x["fecha"] == x["observaciones"] == "" for x in payload["decisions"])
    assert all("aprob" not in x["decision"] for x in payload["decisions"])


@pytest.mark.parametrize("change", ["version", "type", "duplicate", "identifier", "decision", "date", "notes", "count", "field"])
def test_rejects_inconsistency(change):
    payload = copy.deepcopy(json.loads(RAW))
    rows = payload["decisions"]
    if change == "version":
        payload["schema_version"] = True
    elif change == "type":
        payload["tipo"] = "aprobado"
    elif change == "duplicate":
        rows[1] = copy.deepcopy(rows[0])
    elif change == "identifier":
        rows[0]["first_id"] += " "
    elif change == "decision":
        rows[0]["decision"] = "aprobado"
    elif change == "date":
        rows[0]["fecha"] = "2026-10-25"
    elif change == "notes":
        rows[0]["observaciones"] = "x"
    elif change == "count":
        rows[0]["decision"] = "misma_fotografia"
    else:
        rows[0]["revisor"] = "x"
    with pytest.raises(ValueError):
        MODULE.validate(json.dumps(payload), REPORT)


def test_rejects_duplicate_json_keys():
    with pytest.raises(ValueError):
        MODULE.validate(RAW.replace('"schema_version": 1,', '"schema_version": 1, "schema_version": 1,'), REPORT)
