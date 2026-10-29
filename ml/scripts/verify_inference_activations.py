"""Capture one development-image inference, without training or overwriting artifacts."""
import csv
import hashlib
import io
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ml/src"))
from solanumia_ml.academic_trainer import SELECTION_SHA256
from solanumia_ml.activation_sampling import LAYERS, make_sampler
from solanumia_ml.experiment import first_experiment_config
from solanumia_ml.preparation import _verified_inventory

ARTIFACT = ROOT / "model_artifacts/academico_interno_20261026T064525240420Z"
OUTPUT = ROOT / "visualizador-neuronal/inferencia-activaciones-v52.json"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    os.environ.setdefault("TF_NUM_INTRAOP_THREADS", "1")
    os.environ.setdefault("TF_NUM_INTEROP_THREADS", "1")
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    print("Importing TensorFlow", flush=True)
    import numpy as np
    import tensorflow as tf
    from PIL import Image

    print("Selecting one development training image", flush=True)
    config = first_experiment_config()
    metadata = json.loads((ARTIFACT / "metadata.json").read_text(encoding="utf-8"))
    payload = (ROOT / "reports/candidatos-reducidos-485-74-no-autorizados.csv").read_bytes()
    if sha(payload) != SELECTION_SHA256 or metadata["selection_sha256"] != SELECTION_SHA256:
        raise ValueError("Selection fingerprint mismatch")
    rows = list(csv.DictReader(io.StringIO(payload.decode("utf-8-sig"))))
    train = set(metadata["split"]["train"])
    validation = set(metadata["split"]["validation"])
    candidates = [r for r in rows if r["proposed_partition"] == "desarrollo"
                  and r["image_id"] in train and r["image_id"] not in validation
                  and r["source_id"] == config.classes[0].source_id]
    row = candidates[0]
    rel = Path(row["relative_path"])
    if rel.is_absolute() or ".." in rel.parts or "test" in {p.lower() for p in rel.parts}:
        raise ValueError("Protected or invalid path")
    paths = [ROOT / "data/manifests/plantvillage_tomato_inspection.json",
             ROOT / "data/manifests/tomato_village_inspection.json"]
    manifests = {source: path.read_bytes() for (source, _), path in zip(config.manifest_sha256, paths)}
    inventory = _verified_inventory(manifests, dict(config.manifest_sha256), config)
    match = [r for r in inventory if r.source_id == row["source_id"] and r.image_path == row["relative_path"]]
    if len(match) != 1 or match[0].original_label != row["original_label"]:
        raise ValueError("Inventory mismatch")
    root = (ROOT / "data/raw/plantvillage/PlantVillage").resolve()
    image_path = (root / rel).resolve()
    if not image_path.is_relative_to(root):
        raise ValueError("Image escaped dataset root")
    content = image_path.read_bytes()
    if sha(content) != match[0].sha256:
        raise ValueError("Image fingerprint mismatch")
    with Image.open(io.BytesIO(content)) as image:
        pixels = np.asarray(image.convert("RGB").resize((224, 224)), dtype=np.float32)[None, ...]
    model_path = ARTIFACT / "model.keras"
    before = sha(model_path.read_bytes())
    print("Loading model for inference", flush=True)
    model = tf.keras.models.load_model(model_path, compile=False)
    base = next(layer for layer in model.layers if layer.name.startswith("mobilenetv2_"))
    preprocess = model.get_layer("preprocessing")
    classifier = model.get_layer("classification")
    print("Sampling four activation summaries", flush=True)
    sample, seconds = make_sampler(base, preprocess, classifier)(pixels)
    print("Comparing direct TensorFlow outputs", flush=True)
    probe = tf.keras.Model(base.input, [base.get_layer(name).output for name in LAYERS.values()])
    tensors = probe(preprocess(pixels, training=False), training=False)
    scores = model(pixels, training=False).numpy()[0]
    direct = dict(zip(LAYERS, tensors))
    direct["classifier"] = tf.convert_to_tensor(scores[None, :])
    max_error = 0.0
    for key, tensor in direct.items():
        array = tensor.numpy()
        stats = {"min": float(np.min(array)), "max": float(np.max(array)),
                 "mean": float(np.mean(array)), "magnitude": float(np.max(array) if key == "classifier"
                                                                       else np.mean(np.abs(array)))}
        if list(array.shape) != sample[key]["shape"]:
            raise ValueError("Shape mismatch")
        for name, value in stats.items():
            max_error = max(max_error, abs(value - sample[key][name]))
            if not np.isclose(value, sample[key][name], rtol=1e-5, atol=1e-6):
                raise ValueError(f"TensorFlow mismatch: {key} {name}")
    if sha(model_path.read_bytes()) != before:
        raise ValueError("Model changed")
    result = {"kind": "authentic_inference_activations_not_training", "source_partition": "desarrollo/train",
              "image_sha256": sha(content), "model_sha256": before, "tensorflow_version": tf.__version__,
              "sample_seconds": seconds, "comparison_max_absolute_error": max_error,
              "predictions": [{"index": i, "label": config.classes[i].original_label, "score": float(score)}
                              for i, score in enumerate(scores)],
              "activations": sample, "modelMetadata": {"classification": "EXPERIMENTAL_NO_VALIDADO",
                                                          "architecture": "MobileNetV2"}}
    with OUTPUT.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2, ensure_ascii=False, allow_nan=False)
    print(f"Saved {OUTPUT}; max absolute error {max_error}", flush=True)


if __name__ == "__main__":
    main()
