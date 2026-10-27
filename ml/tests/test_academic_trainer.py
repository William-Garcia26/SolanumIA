import hashlib
from pathlib import Path

import pytest
from PIL import Image

from solanumia_ml import academic_trainer as academic
from solanumia_ml.experiment import first_experiment_config
from solanumia_ml.image_batches import CandidateImage, CandidateManifest
from solanumia_ml.manifests import ManifestRecord


def test_local_weights_verified(tmp_path, monkeypatch):
    path = tmp_path / "weights.h5"
    path.write_bytes(b"weights")
    monkeypatch.setattr(academic, "WEIGHTS_SHA256", hashlib.sha256(b"weights").hexdigest())
    assert academic.verify_weights(path) == path
    path.write_bytes(b"changed")
    with pytest.raises(ValueError, match="altered"):
        academic.verify_weights(path)
    with pytest.raises(ValueError, match="Missing"):
        academic.verify_weights(tmp_path / "absent")


def test_weights_metadata_is_portable():
    metadata = academic.weights_metadata(
        Path("profile-folder/.keras/models/mobilenet_weights.h5")
    )
    assert metadata["weights_file"] == "mobilenet_weights.h5"
    assert "weights_path" not in metadata
    assert all("profile-folder" not in str(value) for value in metadata.values())


def test_selection_contract(monkeypatch):
    config = first_experiment_config()
    rows = []
    for partition, count in (("desarrollo", 485), ("evaluacion_provisional", 74)):
        rows.extend(CandidateImage(str(i), c.source_id, c.original_label, str(i), str(i), partition,
                                   "NO_AUTORIZADO", "v1", c.index, Path("x"))
                    for i in range(count) for c in [config.classes[i % 18]])
    manifest = CandidateManifest(academic.SELECTION_SHA256, "v1", tuple(rows))
    monkeypatch.setattr(academic, "_prepare_reduced_candidate_execution", lambda *args: (manifest, ()))
    original = [{"selection_seed": str(config.seed)}]
    assert academic.prepare_academic_selection(b"", {}, {}, original, (), (), (), ()) == (manifest, ())
    monkeypatch.setattr(academic, "_prepare_reduced_candidate_execution", lambda *args: (manifest, ()))
    with pytest.raises(ValueError, match="seed"):
        academic.prepare_academic_selection(b"", {}, {}, [{"selection_seed": "0"}], (), (), (), ())


def test_development_batches_exclude_reserve_and_recheck_bytes(tmp_path):
    c = first_experiment_config().classes[0]
    records, inventory = [], []
    for name, partition in (("dev.png", "desarrollo"), ("reserve.png", "evaluacion_provisional")):
        path = tmp_path / name
        Image.new("RGB", (3, 3)).save(path)
        records.append(CandidateImage(name, c.source_id, c.original_label, name, name, partition,
                                      "NO_AUTORIZADO", "v1", 0, path))
        inventory.append(ManifestRecord(name, "dataset", c.original_label, source_id=c.source_id,
                                        sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    manifest = CandidateManifest("x", "v1", tuple(records))
    assert sum(len(labels) for _, labels in academic.development_batches(manifest, tuple(inventory))) == 1
    (tmp_path / "dev.png").write_bytes(b"altered")
    with pytest.raises(ValueError, match="differs"):
        list(academic.development_batches(manifest, tuple(inventory)))


def test_test_path_rejected_in_batch(tmp_path):
    c = first_experiment_config().classes[0]
    path = tmp_path / "image.png"
    Image.new("RGB", (3, 3)).save(path)
    row = CandidateImage("x", c.source_id, c.original_label, "test/image.png", "x", "desarrollo",
                         "NO_AUTORIZADO", "v1", 0, path)
    inventory = (ManifestRecord(row.relative_path, "dataset", c.original_label, source_id=c.source_id,
                                sha256=hashlib.sha256(path.read_bytes()).hexdigest()),)
    with pytest.raises(ValueError, match="Protected"):
        list(academic.development_batches(CandidateManifest("x", "v1", (row,)), inventory))


def test_unconfigured_telemetry_uses_no_network_observer(monkeypatch):
    import solanumia_ml.training_observer as observer_module

    def unexpected_request(*args, **kwargs):
        raise AssertionError("Unconfigured telemetry must not send HTTP requests")

    monkeypatch.setattr(observer_module.urllib.request, "urlopen", unexpected_request)
    with academic.make_training_observer(epochs=1, batches=1) as observer:
        observer.activations({"stem": {}}, 1, 1, 0.01)
        observer.batch(1, 1, 0.5, 0.75)
        observer.epoch({"epoch": 1, "loss": 0.5, "training_accuracy": 0.75})


def test_configured_telemetry_uses_supplied_v55_endpoint(monkeypatch):
    import solanumia_ml.training_observer as observer_module

    posted = []

    class Response:
        status = 204

        def __enter__(self):
            return self

        def __exit__(self, kind, value, traceback):
            return False

    def capture(request, timeout):
        posted.append((request.full_url, request.data, timeout))
        return Response()

    monkeypatch.setattr(observer_module.urllib.request, "urlopen", capture)
    endpoint = "http://127.0.0.1:5173/__solanumia/v55-telemetry"
    with academic.make_training_observer(epochs=1, batches=1, telemetry_endpoint=endpoint) as observer:
        observer.batch(1, 1, 0.5, 0.75)
        observer.epoch({"epoch": 1, "loss": 0.5, "training_accuracy": 0.75})
    assert [url for url, _, _ in posted] == [endpoint, endpoint, endpoint]
    assert all(timeout == 5 for _, _, timeout in posted)


def test_telemetry_file_and_http_endpoint_are_mutually_exclusive(tmp_path):
    with pytest.raises(ValueError, match="either"):
        academic.make_training_observer(
            epochs=1,
            batches=1,
            observability_path=tmp_path / "telemetry.json",
            telemetry_endpoint="http://example.invalid/telemetry",
        )
