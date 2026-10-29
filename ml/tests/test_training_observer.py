import json
import os
from pathlib import Path

import pytest

from solanumia_ml.training_observer import HttpTrainingObserver, TrainingObserver


def test_real_values_and_lifecycle(tmp_path):
    path = tmp_path / "live.json"
    with TrainingObserver(path, 1, 2, interval=0) as live:
        assert json.loads(path.read_text())["state"] == "prepared"
        live.batch(1, 1, 0.75, 0.5)
        data = json.loads(path.read_text())
        assert (data["batch"], data["loss"], data["accuracy"]) == (1, 0.75, 0.5)
        live.batch(1, 2, 0.5, 0.75)
        live.epoch({"epoch": 1, "loss": 0.5, "training_accuracy": 0.75})
    assert json.loads(path.read_text())["state"] == "finished"


def test_retries_transient_windows_access_denied_and_keeps_atomic_replace(tmp_path, monkeypatch):
    import solanumia_ml.training_observer as observer_module

    path = tmp_path / "live.json"
    path.write_text('{"previous": true}', encoding="utf-8")
    original_replace = observer_module.os.replace
    attempts = 0

    def temporarily_locked(source, destination):
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            error = PermissionError(13, "Access is denied")
            error.winerror = 5
            raise error
        original_replace(source, destination)

    monkeypatch.setattr(observer_module.os, "replace", temporarily_locked)
    with TrainingObserver(path, 1, 1):
        assert attempts == 3
        assert json.loads(path.read_text())["state"] == "prepared"
        assert not list(tmp_path.glob("*.tmp"))
    assert json.loads(path.read_text())["state"] == "finished"


def test_does_not_retry_permanent_replace_permission_error(tmp_path, monkeypatch):
    import solanumia_ml.training_observer as observer_module

    path = tmp_path / "live.json"
    previous = b'{"previous": true}'
    path.write_bytes(previous)
    attempts = 0

    def permanently_denied(source, destination):
        nonlocal attempts
        attempts += 1
        error = PermissionError(13, "Permission denied")
        error.winerror = 13
        raise error

    monkeypatch.setattr(observer_module.os, "replace", permanently_denied)
    with pytest.warns(UserWarning, match="No se pudo publicar"):
        assert TrainingObserver(path, 1, 1).write() is False
    assert attempts == 1
    assert path.read_bytes() == previous
    assert not list(tmp_path.glob("*.tmp"))


def test_multiple_consecutive_updates_are_complete_and_cleanup_temporaries(tmp_path):
    path = tmp_path / "live.json"
    with TrainingObserver(path, 1, 30, interval=0) as live:
        for batch in range(1, 31):
            live.batch(1, batch, 1 / batch, batch / 30)
            event = json.loads(path.read_text(encoding="utf-8"))
            assert event["batch"] == batch
            assert event["loss"] == 1 / batch
            assert event["accuracy"] == batch / 30
            assert not list(tmp_path.glob("*.tmp"))
    assert json.loads(path.read_text(encoding="utf-8"))["state"] == "finished"


def test_complete_v55_lifecycle_preserves_event_schema(tmp_path):
    path = tmp_path / "v55-telemetry.json"
    activations = {
        "stem": {"name": "Conv1_relu", "type": "MobileNetV2", "shape": [1, 2, 2, 3],
                 "min": 0.0, "max": 2.0, "mean": 1.0, "magnitude": 1.0},
        "inverted": {"name": "block_6_expand_relu", "type": "MobileNetV2", "shape": [1, 2, 2, 3],
                     "min": 0.0, "max": 2.0, "mean": 1.0, "magnitude": 1.0},
        "features": {"name": "out_relu", "type": "MobileNetV2", "shape": [1, 2, 2, 3],
                     "min": 0.0, "max": 2.0, "mean": 1.0, "magnitude": 1.0},
        "classifier": {"name": "classification", "type": "MobileNetV2", "shape": [1, 18],
                       "min": 0.0, "max": 2.0, "mean": 1.0, "magnitude": 1.0},
    }
    events = []
    with TrainingObserver(path, 1, 2, interval=0, source="synthetic") as live:
        live.data["state"] = "prepared"
        assert live.write() is True
        events.append(json.loads(path.read_text(encoding="utf-8")))
        live.data["state"] = "active"
        live.activations(activations, 1, 1, 0.01)
        live.batch(1, 1, 0.6, 0.5)
        live.batch(1, 2, 0.4, 0.75)
        live.epoch({"epoch": 1, "loss": 0.4, "training_accuracy": 0.75,
                    "validation_loss": 0.5, "validation_accuracy": 0.7,
                    "validation_macro_f1": 0.6})
        events.append(json.loads(path.read_text(encoding="utf-8")))
    events.append(json.loads(path.read_text(encoding="utf-8")))
    assert [event["state"] for event in events] == ["prepared", "active", "finished"]
    assert events[1]["batch"] == 2
    assert events[1]["history"] == [{"epoch": 1, "loss": 0.4, "accuracy": 0.75,
                                      "validation_loss": 0.5, "validation_accuracy": 0.7,
                                      "validation_macro_f1": 0.6}]
    assert events[1]["activations"] == activations
    assert events[-1]["version"] == 1


def test_http_observer_posts_thirty_consecutive_v55_events(monkeypatch):
    import solanumia_ml.training_observer as observer_module

    posted = []

    class Response:
        status = 204

        def __enter__(self):
            return self

        def __exit__(self, kind, value, traceback):
            return False

    def capture(request, timeout):
        assert request.full_url == HttpTrainingObserver.ENDPOINT
        assert timeout == 5
        posted.append(json.loads(request.data.decode("utf-8")))
        return Response()

    monkeypatch.setattr(observer_module.urllib.request, "urlopen", capture)
    with HttpTrainingObserver(1, 30, interval=0, source="synthetic") as live:
        for batch in range(1, 31):
            live.batch(1, batch, 1 / batch, batch / 30)
    assert len(posted) == 32
    assert posted[0]["state"] == "prepared"
    assert posted[-1]["state"] == "finished"
    assert [(event["batch"], event["loss"], event["accuracy"]) for event in posted[1:-1]] == [
        (batch, 1 / batch, batch / 30) for batch in range(1, 31)
    ]


def test_validation_metrics_and_default_channel_are_aggregate_only(tmp_path):
    path = tmp_path / "live.json"
    with TrainingObserver(path, 1, 1, interval=0) as live:
        live.batch(1, 1, 0.4, 0.8)
        live.epoch({"epoch": 1, "loss": 0.4, "training_accuracy": 0.8,
                    "validation_loss": 0.5, "validation_accuracy": 0.7,
                    "validation_macro_f1": 0.6})
    event = json.loads(path.read_text())
    assert event["validation"] == {"validation_loss": 0.5, "validation_accuracy": 0.7,
                                   "validation_macro_f1": 0.6}
    assert event["history"][-1]["validation_accuracy"] == 0.7
    assert "image" not in json.dumps(event).lower()


def test_interrupted(tmp_path):
    path = tmp_path / "live.json"
    with pytest.raises(RuntimeError), TrainingObserver(path, 1, 1):
        raise RuntimeError("stop")
    assert json.loads(path.read_text())["state"] == "interrupted"


def test_tensorflow_gradient_emits_actual_metrics(tmp_path):
    tf = pytest.importorskip("tensorflow")
    path = Path(os.environ["SOLANUMIA_TEST_EVENT"]) if "SOLANUMIA_TEST_EVENT" in os.environ else tmp_path / "live.json"
    model = tf.keras.Sequential([tf.keras.layers.Input((1,)), tf.keras.layers.Dense(2)])
    optimizer = tf.keras.optimizers.SGD(0.01)
    x = tf.constant([[1.0], [2.0]])
    y = tf.constant([0, 1])
    before = [weight.numpy().copy() for weight in model.trainable_weights]
    with TrainingObserver(path, 1, 1, interval=0) as live:
        assert json.loads(path.read_text())["state"] == "prepared"
        with tf.GradientTape() as tape:
            logits = model(x, training=True)
            loss = tf.reduce_mean(tf.keras.losses.sparse_categorical_crossentropy(y, logits, from_logits=True))
        optimizer.apply_gradients(zip(tape.gradient(loss, model.trainable_weights), model.trainable_weights))
        assert any((old != weight.numpy()).any() for old, weight in zip(before, model.trainable_weights))
        accuracy = float(tf.reduce_mean(tf.cast(tf.argmax(logits, axis=1, output_type=tf.int32) == y, tf.float32)))
        live.batch(1, 1, float(loss), accuracy)
        event = json.loads(path.read_text())
        assert event["loss"] == float(loss)
        assert event["accuracy"] == accuracy
        assert event["state"] == "active"
        assert set(event) == {"version", "source", "state", "epoch", "epochs", "batch", "batches", "loss",
                              "accuracy", "elapsed_seconds", "history", "activations", "resumed_from_epoch",
                              "checkpoint", "learning_rate", "updated_at"}
        assert event["resumed_from_epoch"] == 0
        assert isinstance(event["resumed_from_epoch"], int)
        assert event["checkpoint"] is None
        assert event["learning_rate"] is None
        assert not list(path.parent.glob("*.tmp"))
    assert json.loads(path.read_text())["state"] == "finished"


def test_atomic_replace_keeps_previous_snapshot_until_complete(tmp_path, monkeypatch):
    import solanumia_ml.training_observer as observer_module

    path = tmp_path / "live.json"
    path.write_text('{"previous": true}', encoding="utf-8")
    original_replace = observer_module.os.replace
    observed = []

    def inspect_replace(source, destination):
        observed.append((json.loads(path.read_text()), json.loads(Path(source).read_text())))
        original_replace(source, destination)

    monkeypatch.setattr(observer_module.os, "replace", inspect_replace)
    with TrainingObserver(path, 1, 1):
        assert observed[0][0] == {"previous": True}
        assert observed[0][1]["state"] == "prepared"
        assert json.loads(path.read_text())["state"] == "prepared"
    assert json.loads(path.read_text())["state"] == "finished"
