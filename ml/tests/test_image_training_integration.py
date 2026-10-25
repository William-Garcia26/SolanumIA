import gc
import math

import numpy as np
import pytest
from PIL import Image
from test_preparation import integration  # noqa: F401

from solanumia_ml.image_batches import _synthetic_batches, _validated_references
from solanumia_ml.preliminary import compile_preliminary_model
from solanumia_ml.preparation import prepare_preliminary_plan
from solanumia_ml.synthetic_smoke import _synthetic_training_step


@pytest.mark.tensorflow
def test_temporary_rgb_images_train_mobilenet(request, tmp_path, monkeypatch):
    tf = pytest.importorskip("tensorflow")
    config, rows, paths, assignments, approvals = request.getfixturevalue("integration")
    plan = prepare_preliminary_plan(
        paths, assignments, approvals, (), {"schema_version": 1, "decisions": []}, {},
        candidate_completeness_evidence="synthetic test",
    )
    roots = {source: tmp_path / source for source in paths}
    indices = {(c.source_id, c.original_label): c.index for c in config.classes}
    for row in rows:
        index = indices[(row.source_id, row.original_label)]
        roots[row.source_id].mkdir(exist_ok=True)
        Image.new("RGB", (13, 9), (index * 12, 140, 200)).save(roots[row.source_id] / row.image_path)

    manifests = {source: path.read_bytes() for source, path in paths.items()}
    references = _validated_references(plan, manifests, roots)
    batches = list(_synthetic_batches(references, 2))
    assert sorted(np.concatenate([labels for _, labels in batches]).tolist()) == list(range(18))
    for images, batch_labels in batches:
        for image, label in zip(images, batch_labels):
            assert np.allclose(image[0, 0], (int(label) * 12, 140, 200), atol=3)
    pixels, labels = batches[0]
    assert pixels.shape == (2, 224, 224, 3)
    assert pixels.dtype == np.float32 and labels.dtype == np.int32
    assert not plan.executable_for_training

    builder = tf.keras.applications.MobileNetV2
    weights = []

    def record_weights(*args, **kwargs):
        weights.append(kwargs.get("weights"))
        return builder(*args, **kwargs)

    monkeypatch.setattr(tf.keras.applications, "MobileNetV2", record_weights)
    model = None
    try:
        with tf.device("/CPU:0"):
            model = compile_preliminary_model(config)
            loss, gradient_norm, change, output = _synthetic_training_step(model, pixels, labels)
            print(f"loss={float(loss.numpy())}, gradient_norm={gradient_norm}, "
                  f"weight_change={change}, output_shape={tuple(output.shape)}")
            assert weights == [None]
            assert tuple(output.shape) == (2, 18)
            assert math.isfinite(float(loss.numpy()))
            assert math.isfinite(gradient_norm) and gradient_norm > 0
            assert change > 0
    finally:
        del model
        tf.keras.backend.clear_session()
        gc.collect()
