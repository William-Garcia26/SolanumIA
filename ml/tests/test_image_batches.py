from dataclasses import replace

import numpy as np
import pytest
from PIL import Image
from test_preparation import integration  # noqa: F401

from solanumia_ml.exceptions import ExperimentalStepPending
from solanumia_ml.image_batches import (
    _synthetic_batches,
    _validated_references,
    prepare_image_batches,
)
from solanumia_ml.preparation import prepare_preliminary_plan
from solanumia_ml.reservation import State


@pytest.fixture
def synthetic_plan(request, tmp_path):
    _, rows, paths, assigned, approvals = request.getfixturevalue("integration")
    plan = prepare_preliminary_plan(paths, assigned, approvals, (),
        {"schema_version": 1, "decisions": []}, {}, candidate_completeness_evidence="synthetic")
    roots = {source: tmp_path / source for source in paths}
    for row in rows:
        root = roots[row.source_id]
        root.mkdir(exist_ok=True)
        Image.new("L", (7, 9), 127).save(root / row.image_path)
    return plan, {source: path.read_bytes() for source, path in paths.items()}, roots


def test_public_adapter_never_reads_or_authorizes(synthetic_plan, monkeypatch):
    plan, manifests, roots = synthetic_plan
    monkeypatch.setattr(Image, "open", lambda *args, **kwargs: pytest.fail("image read"))
    for candidate in (plan, replace(plan, executable_for_training=True)):
        with pytest.raises(ExperimentalStepPending):
            prepare_image_batches(candidate, manifests, roots)


def test_synthetic_batches_preserve_catalog(synthetic_plan):
    plan, manifests, roots = synthetic_plan
    refs = _validated_references(plan, manifests, roots)
    batches = list(_synthetic_batches(refs, 4))
    assert [len(labels) for _, labels in batches] == [4, 4, 4, 4, 2]
    assert batches[0][0].shape == (4, 224, 224, 3)
    assert batches[0][0].dtype == np.float32
    assert np.all(batches[0][0] == 127)
    assert sorted(np.concatenate([labels for _, labels in batches]).tolist()) == list(range(18))
    with pytest.raises(ValueError, match="Batch size"):
        list(_synthetic_batches(refs, 17))


@pytest.mark.parametrize("change, message", [
    ("path", "identity"), ("outside", "identity"), ("label", "label"),
    ("source", "provenance"), ("reserved", "group"), ("quarantine", "group"),
    ("pending", "group"),
])
def test_rejects_untrusted_records(synthetic_plan, change, message):
    plan, manifests, roots = synthetic_plan
    first = plan.selection.assignments[0]
    record = first.record
    if change in ("path", "outside"):
        record = replace(record, key=replace(record.key, image_path=("other.jpg" if change == "path" else "../outside.jpg")))
    elif change == "label":
        record = replace(record, original_label="wrong")
    elif change == "source":
        record = replace(record, source_dataset="wrong")
    else:
        state = {"reserved": State.RESERVADO_EVALUACION, "quarantine": State.CUARENTENA,
                 "pending": State.PENDIENTE_DECISION}[change]
        first = replace(first, state=state)
    first = replace(first, record=record)
    selection = replace(plan.selection, assignments=(first, *plan.selection.assignments[1:]))
    with pytest.raises(ValueError, match=message):
        _validated_references(replace(plan, selection=selection), manifests, roots)


def test_requires_complete_inventory(synthetic_plan):
    plan, manifests, roots = synthetic_plan
    manifests.pop(next(iter(manifests)))
    with pytest.raises(ValueError, match="every source"):
        _validated_references(plan, manifests, roots)

