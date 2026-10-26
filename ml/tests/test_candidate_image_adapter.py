import csv
import io
import os
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from PIL import Image

from solanumia_ml.exceptions import ExperimentalStepPending
from solanumia_ml.experiment import first_experiment_config
from solanumia_ml.image_batches import (
    inspect_candidate_batches,
    inspect_candidate_manifest,
)
from solanumia_ml.real_trainer import train_real_selection

FIELDS = ("image_id", "source_id", "original_label", "component_id", "proposed_partition",
          "relative_path", "authorization_status", "selection_version")


@pytest.fixture
def fixture_manifest(tmp_path):
    classes = first_experiment_config().classes
    source = classes[0].source_id
    rows = []
    for i, (suffix, partition) in enumerate((("jpg", "desarrollo"), ("png", "evaluacion_provisional"))):
        name = f"image-{i}.{suffix}"
        Image.new("RGB", (4, 6), (255, 0, 0) if i == 0 else (0, 255, 0)).save(tmp_path / name)
        rows.append(dict(zip(FIELDS, (f"{source}:{name}", source, classes[i].original_label,
                         f"group-{i}", partition, name, "NO_AUTORIZADO", "v1"))))
    return rows, {source: tmp_path}


def csv_bytes(rows):
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=FIELDS)
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue().encode()


def test_decode_partition_and_model_input_contract(fixture_manifest):
    rows, roots = fixture_manifest
    manifest = inspect_candidate_manifest(csv_bytes(rows), roots)
    assert len(manifest.sha256) == 64 and manifest.selection_version == "v1"
    for part, index in (("desarrollo", 0), ("evaluacion_provisional", 1)):
        pixels, labels, records = next(inspect_candidate_batches(manifest, part, batch_size=1))
        assert pixels.shape == (1, 224, 224, 3) and pixels.dtype == np.float32
        assert labels.tolist() == [index] and records[0].image_id == rows[index]["image_id"]
        assert np.argmax(pixels[0, 0, 0]) == index
        # MobileNetV2's embedded preprocess_input maps these raw pixels to [-1, 1].
        scaled = pixels / 127.5 - 1
        assert scaled.min() >= -1 and scaled.max() <= 1
    with pytest.raises(ExperimentalStepPending):
        train_real_selection(manifest)


@pytest.mark.parametrize("path", ["../outside.jpg", "C:/outside.jpg", "test/image.jpg", "missing.jpg"])
def test_invalid_paths(fixture_manifest, path):
    rows, roots = fixture_manifest
    rows[0]["relative_path"] = path
    rows[0]["image_id"] = rows[0]["source_id"] + ":" + path
    with pytest.raises(ValueError):
        inspect_candidate_manifest(csv_bytes(rows), roots)


@pytest.mark.parametrize("partition", ["desarrollo", "evaluacion_provisional"])
@pytest.mark.parametrize("alias", ["./image-0.jpg", "folder/./image-0.jpg"])
def test_duplicate_resolved_paths(fixture_manifest, partition, alias):
    rows, roots = fixture_manifest
    root = roots[rows[0]["source_id"]]
    if alias.startswith("folder"):
        (root / "folder").mkdir()
        try:
            os.link(root / "image-0.jpg", root / "folder" / "image-0.jpg")
        except (OSError, NotImplementedError):
            pytest.skip("Hard links unavailable")
    rows[1].update(relative_path=alias, image_id=f'{rows[1]["source_id"]}:{alias}',
                   proposed_partition=partition)
    with pytest.raises(ValueError, match="Duplicate physical"):
        inspect_candidate_manifest(csv_bytes(rows), roots)


def test_symlink_duplicate_and_escape(fixture_manifest, tmp_path):
    rows, roots = fixture_manifest
    root = roots[rows[0]["source_id"]]
    alias = root / "alias.jpg"
    try:
        alias.symlink_to(root / "image-0.jpg")
    except (OSError, NotImplementedError):
        pytest.skip("Symbolic links unavailable")
    rows[1].update(relative_path=alias.name, image_id=f'{rows[1]["source_id"]}:{alias.name}')
    with pytest.raises(ValueError, match="Duplicate physical"):
        inspect_candidate_manifest(csv_bytes(rows), roots)
    outside = tmp_path.parent / (tmp_path.name + "-outside.jpg")
    outside.write_bytes(b"outside")
    alias.unlink()
    alias.symlink_to(outside)
    with pytest.raises(ValueError, match="escapes"):
        inspect_candidate_manifest(csv_bytes(rows), roots)


def test_unknown_label_and_cross_partition_component(fixture_manifest):
    rows, roots = fixture_manifest
    rows[0]["original_label"] = "unknown"
    with pytest.raises(ValueError, match="Unknown"):
        inspect_candidate_manifest(csv_bytes(rows), roots)
    rows[0]["original_label"] = first_experiment_config().classes[0].original_label
    rows[1]["component_id"] = rows[0]["component_id"]
    with pytest.raises(ValueError, match="crosses"):
        inspect_candidate_manifest(csv_bytes(rows), roots)


def test_batching_and_format_validation(fixture_manifest):
    rows, roots = fixture_manifest
    rows[1]["proposed_partition"] = "desarrollo"
    manifest = inspect_candidate_manifest(csv_bytes(rows), roots)
    assert [len(batch[1]) for batch in inspect_candidate_batches(manifest, "desarrollo", batch_size=1)] == [1, 1]
    assert list(inspect_candidate_batches(manifest, "evaluacion_provisional")) == []
    with pytest.raises(ValueError, match="Batch size"):
        list(inspect_candidate_batches(manifest, "desarrollo", batch_size=17))
    Image.new("RGB", (2, 2)).save(Path(roots[rows[0]["source_id"]]) / rows[0]["relative_path"], format="BMP")
    with pytest.raises(ValueError, match="JPEG and PNG"):
        list(inspect_candidate_batches(manifest, "desarrollo"))


def test_model_applies_preprocessing_to_adapter_pixels(fixture_manifest, monkeypatch):
    from solanumia_ml.architectures import build_architecture

    rows, roots = fixture_manifest
    pixels, _, _ = next(inspect_candidate_batches(inspect_candidate_manifest(csv_bytes(rows), roots), "desarrollo"))
    seen = {}
    def preprocess(x):
        seen["input"] = x.copy()
        return x / 127.5 - 1
    def builder(**kwargs):
        seen["weights"] = kwargs["weights"]
        def base(x):
            seen["preprocessed"] = x.copy()
            return x
        return base
    layers = SimpleNamespace(Lambda=lambda fn, **kw: fn,
                             GlobalAveragePooling2D=lambda **kw: lambda x: x,
                             Dense=lambda *a, **kw: lambda x: x)
    apps = SimpleNamespace(MobileNetV2=builder, EfficientNetB0=builder, ResNet50=builder,
                           mobilenet_v2=SimpleNamespace(preprocess_input=preprocess),
                           efficientnet=SimpleNamespace(preprocess_input=preprocess),
                           resnet50=SimpleNamespace(preprocess_input=preprocess))
    keras = SimpleNamespace(Input=lambda **kw: pixels, layers=layers, applications=apps,
                            Model=lambda **kw: kw)
    monkeypatch.setitem(sys.modules, "tensorflow", SimpleNamespace(keras=keras))
    build_architecture("MobileNetV2", num_classes=18)
    np.testing.assert_array_equal(seen["input"], pixels)
    np.testing.assert_allclose(seen["preprocessed"], pixels / 127.5 - 1)
    assert seen["weights"] is None


def test_candidate_adapter_feeds_training_batches(tmp_path, monkeypatch):
    from solanumia_ml import real_trainer

    rows, roots = [], {}
    for item in first_experiment_config().classes:
        root = tmp_path / item.source_id
        root.mkdir(exist_ok=True)
        roots[item.source_id] = root
        name = f"{item.index}.png"
        Image.new("RGB", (3, 3), (item.index, 20, 30)).save(root / name)
        rows.append(dict(zip(FIELDS, (f"{item.source_id}:{name}", item.source_id,
                         item.original_label, f"group-{item.index}", "desarrollo",
                         name, "NO_AUTORIZADO", "v1"))))
    manifest = inspect_candidate_manifest(csv_bytes(rows), roots)

    def capture(config, options, batches, output_dir):
        result = list(batches())
        assert len(result) == 9
        assert np.concatenate([labels for _, labels in result]).tolist() == list(range(18))
        assert result[0][0].shape == (2, 224, 224, 3)
        return "connected"

    monkeypatch.setattr(real_trainer, "_train_batches", capture)
    assert real_trainer._execute_candidate_batches(
        first_experiment_config(), real_trainer.TrainingOptions(1, 2), manifest, tmp_path / "out"
    ) == "connected"
