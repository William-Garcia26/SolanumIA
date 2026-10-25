from dataclasses import replace

import numpy as np
import pytest
from PIL import Image

from solanumia_ml.exceptions import ExperimentalStepPending
from solanumia_ml.experiment import first_experiment_config
from solanumia_ml.manifests import ManifestRecord
from solanumia_ml.preliminary import (
    choose_whole_groups,
    image_batches,
    read_image,
    run_preliminary_training,
)


def test_group_packing_is_reproducible_and_bounded():
    sizes = {str(i): 2 for i in range(400)}
    result = choose_whole_groups(sizes, seed=42)
    assert result == choose_whole_groups(dict(reversed(list(sizes.items()))), seed=42)
    assert sum(sizes[group] for group in result) == 720
    assert choose_whole_groups({"large": 721}, seed=42) == ()
    with pytest.raises(ValueError):
        choose_whole_groups(sizes, seed=42, limit=721)


def test_batches_preserve_labels_and_originals(tmp_path):
    config = replace(first_experiment_config(), batch_size=1)
    source = config.classes[0].source_id
    rows = []
    for i, item in enumerate(config.classes[:2]):
        path = tmp_path / f"{i}.png"
        Image.new("RGB", (3, 4), (i * 100, 20, 30)).save(path)
        rows.append(ManifestRecord(path.name, "source", item.original_label, source_id=source))
    before = [(tmp_path / row.image_path).read_bytes() for row in rows]
    batches = list(image_batches(rows, {source: tmp_path}, config))
    assert [int(labels[0]) for _, labels in batches] == [0, 1]
    assert all(images.shape == (1, 224, 224, 3) for images, _ in batches)
    assert np.array_equal(batches[1][0][0, 0, 0], [100, 20, 30])
    assert before == [(tmp_path / row.image_path).read_bytes() for row in rows]
    with pytest.raises(ValueError, match="limit"):
        next(image_batches(rows * 361, {source: tmp_path}, config))


def test_invalid_image_and_authorization_block(tmp_path):
    path = tmp_path / "bad.png"
    path.write_bytes(b"not an image")
    with pytest.raises(ValueError, match="Invalid or unreadable"):
        read_image(path)
    with pytest.raises(ExperimentalStepPending):
        run_preliminary_training(authorized=True)


def test_official_training_and_evaluation_remain_blocked():
    from solanumia_ml.evaluation import evaluate_experiment
    from solanumia_ml.training import train_experiment

    with pytest.raises(ExperimentalStepPending):
        train_experiment(authorized=True)
    with pytest.raises(ExperimentalStepPending):
        evaluate_experiment()
