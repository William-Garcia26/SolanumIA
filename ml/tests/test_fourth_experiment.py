import json
import sys
from pathlib import Path

import numpy as np
import tensorflow as tf

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from train_fourth_experiment import (
    EpochCheckpoints,
    _canonical_hash,
    augmentations,
    callbacks,
)


def test_augmentation_only_changes_training():
    image = tf.reshape(tf.range(32 * 32 * 3, dtype=tf.float32), (1, 32, 32, 3))
    layers = augmentations()

    def apply(training):
        x = image
        for layer in layers:
            x = layer(x, training=training)
        return x.numpy()

    np.testing.assert_array_equal(apply(False), image.numpy())
    assert not np.array_equal(apply(True), image.numpy())


def test_callbacks_reduce_rate_and_stop():
    model = tf.keras.Sequential([tf.keras.Input((1,)), tf.keras.layers.Dense(1)])
    model.compile(optimizer=tf.keras.optimizers.Adam(0.0003))
    early, reduce = callbacks()
    for cb in (early, reduce):
        cb.set_model(model)
        cb.set_params({"epochs": 16, "steps": 1, "verbose": 0})
        cb.on_train_begin()
    for epoch in range(6):
        for cb in (early, reduce):
            cb.on_epoch_end(epoch, {"val_loss": 1.0})
    assert model.stop_training
    assert np.isclose(float(model.optimizer.learning_rate.numpy()), 0.00015)


def _tiny_checkpoint_model():
    model = tf.keras.Sequential([tf.keras.Input((2,)), tf.keras.layers.Dense(1)])
    model.compile(optimizer=tf.keras.optimizers.Adam(0.01), loss="mse")
    model.train_on_batch(
        np.array([[1.0, 2.0]], dtype="float32"), np.array([[1.0]], dtype="float32")
    )
    return model


def test_epoch_checkpoint_restores_model_optimizer_and_history(tmp_path):
    model = _tiny_checkpoint_model()
    identity = {
        "data_split": "isolated-synthetic",
        "architecture_sha256": _canonical_hash(json.loads(model.to_json())),
    }
    store = EpochCheckpoints(tmp_path, identity)
    saved = store.save(
        model, 1, [{"epoch": 1, "validation_loss": 0.4}], 0.4, 1, [], {"state": 7}
    )

    restored, state = store.restore(saved, identity["architecture_sha256"])

    np.testing.assert_allclose(
        restored(np.array([[1.0, 2.0]], dtype="float32")).numpy(),
        model(np.array([[1.0, 2.0]], dtype="float32")).numpy(),
    )
    assert int(restored.optimizer.iterations.numpy()) == int(
        model.optimizer.iterations.numpy()
    )
    assert state["completed_epoch"] == 1
    assert state["history"][-1]["validation_loss"] == 0.4


def test_epoch_checkpoint_rejects_tampering_and_incompatible_identity(tmp_path):
    model = _tiny_checkpoint_model()
    identity = {
        "data_split": "isolated-synthetic",
        "architecture_sha256": _canonical_hash(json.loads(model.to_json())),
    }
    saved = EpochCheckpoints(tmp_path, identity).save(
        model, 1, [{"epoch": 1}], 1.0, 1, [], {}
    )
    state_path = saved / "state.json"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    state["model_sha256"] = "tampered"
    state_path.write_text(json.dumps(state), encoding="utf-8")
    with np.testing.assert_raises_regex(ValueError, "checksum"):
        EpochCheckpoints(tmp_path, identity).restore(
            saved, identity["architecture_sha256"]
        )

    import hashlib

    state["model_sha256"] = hashlib.sha256(
        (saved / "model.keras").read_bytes()
    ).hexdigest()
    state_path.write_text(json.dumps(state), encoding="utf-8")
    with np.testing.assert_raises_regex(ValueError, "identity"):
        EpochCheckpoints(tmp_path, {**identity, "data_split": "different"}).restore(
            saved, identity["architecture_sha256"]
        )
