"""One synthetic image exercises the adapter and CPU training engine."""
import hashlib
import time

import numpy as np
import pytest
from PIL import Image

from solanumia_ml.architectures import preprocessing_function_for
from solanumia_ml.experiment import first_experiment_config
from solanumia_ml.image_batches import (
    CandidateImage,
    CandidateManifest,
    inspect_candidate_batches,
    verify_candidate_content,
)
from solanumia_ml.manifests import ManifestRecord
from solanumia_ml.preliminary import compile_preliminary_model
from solanumia_ml.real_trainer import TrainingOptions, _train_batches


@pytest.mark.tensorflow
def test_one_adapter_batch_trains_and_roundtrips(tmp_path, monkeypatch):
    tf = pytest.importorskip("tensorflow")
    from solanumia_ml import real_trainer

    start = time.perf_counter()
    config = first_experiment_config()
    cls = config.classes[0]
    path = tmp_path / "synthetic.png"
    Image.new("RGB", (4, 4), (64, 128, 192)).save(path)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    row = CandidateImage(f"{cls.source_id}:{path.name}", cls.source_id, cls.original_label,
                         path.name, "synthetic", "desarrollo", "NO_AUTORIZADO", "test", 0, path)
    manifest = CandidateManifest("synthetic", "test", (row,))
    verify_candidate_content(manifest, (ManifestRecord(path.name, "synthetic", cls.original_label,
                                                        source_id=cls.source_id, sha256=digest),))
    pixels, labels, _ = next(inspect_candidate_batches(manifest, "desarrollo", batch_size=1))
    np.testing.assert_array_equal(pixels[0, 0, 0], [64, 128, 192])
    assert labels.tolist() == [0]

    model = compile_preliminary_model(config)
    assert sum(layer.name == "preprocessing" for layer in model.layers) == 1
    processed = model.get_layer("preprocessing")(pixels).numpy()
    np.testing.assert_allclose(processed, pixels / 127.5 - 1, rtol=1e-6, atol=1e-6)
    monkeypatch.setattr(real_trainer, "compile_preliminary_model", lambda _: model)
    result = _train_batches(config, TrainingOptions(1, 1), lambda: iter([(pixels, labels)]), tmp_path / "run")
    assert result["metrics"][0]["samples"] == 1
    expected = model(pixels, training=False).numpy()
    restored = tf.keras.models.load_model(
        tmp_path / "run" / "model.keras",
        custom_objects={"preprocess_input": preprocessing_function_for("MobileNetV2")},
    )
    actual = restored(pixels, training=False).numpy()
    np.testing.assert_allclose(actual, expected, rtol=1e-6, atol=1e-6)
    print(f"synthetic integration seconds={time.perf_counter() - start:.2f}; batch=1; steps=1")
    tf.keras.backend.clear_session()
