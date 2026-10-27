"""Evaluate the fixed academic model on its provisional reservation only."""
import argparse
import csv
import hashlib
import json
import time
from collections import Counter
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

from audit_b3c_authorization import MANIFESTS, ROOT
from materialize_candidate_plan import CSV_PATH, inputs
from train_academic_experiment import SELECTION_SHA256

from solanumia_ml.experiment import first_experiment_config
from solanumia_ml.image_batches import inspect_candidate_batches
from solanumia_ml.real_trainer import _prepare_reduced_candidate_execution


def calculate_metrics(truth, predicted, classes):
    if len(truth) != len(predicted) or not truth:
        raise ValueError("Empty or mismatched predictions")
    matrix = [[0] * len(classes) for _ in classes]
    for actual, guess in zip(truth, predicted):
        if actual not in range(len(classes)) or guess not in range(len(classes)):
            raise ValueError("Class index out of range")
        matrix[actual][guess] += 1
    rows = []
    for i, cls in enumerate(classes):
        support = sum(matrix[i])
        predicted_count = sum(row[i] for row in matrix)
        tp = matrix[i][i]
        precision = tp / predicted_count if predicted_count else None
        recall = tp / support if support else None
        f1 = 2 * tp / (support + predicted_count) if support + predicted_count else None
        rows.append({**asdict(cls), "support": support, "correct": tp, "errors": support - tp,
                     "predicted": predicted_count, "precision": precision, "recall": recall, "f1": f1})
    return {"accuracy": sum(matrix[i][i] for i in range(len(classes))) / len(truth),
            "correct": sum(matrix[i][i] for i in range(len(classes))),
            "macro_f1": sum(row["f1"] or 0 for row in rows) / len(classes),
            "balanced_accuracy": sum(row["recall"] or 0 for row in rows) / len(classes),
            "prediction_counts": [row["predicted"] for row in rows],
            "confusion_matrix": matrix, "classes": rows,
            "single_category_prediction": len(set(predicted)) == 1}


def main():
    import numpy as np
    import tensorflow as tf

    parser = argparse.ArgumentParser()
    parser.add_argument("--model-dir", type=Path, required=True)
    args = parser.parse_args()
    config = first_experiment_config()
    if not args.model_dir.is_dir():
        raise FileNotFoundError(f"Required model directory is missing: {args.model_dir}")
    metadata_path = args.model_dir / "metadata.json"
    model_path = args.model_dir / "model.keras"
    metadata_bytes = metadata_path.read_bytes()
    metadata = json.loads(metadata_bytes)
    if (metadata.get("classification") != "EXPERIMENTAL_NO_VALIDADO"
            or metadata.get("mode") != "EXPERIMENTO_ACADEMICO"
            or metadata.get("selection_sha256") != SELECTION_SHA256
            or metadata.get("classes", metadata.get("config", {}).get("classes"))
            != [asdict(c) for c in config.classes]):
        raise ValueError("Model metadata does not match the fixed experiment")
    model_hash = hashlib.sha256(model_path.read_bytes()).hexdigest()
    payload = (ROOT / "reports/candidatos-reducidos-485-74-no-autorizados.csv").read_bytes()
    roots = {config.classes[0].source_id: ROOT / "data/raw/plantvillage/PlantVillage",
             config.classes[10].source_id: ROOT / "data/raw/tomato_village/Variant-a(Multiclass Classification)"}
    manifests = {source: path.read_bytes() for (source, _), path in zip(config.manifest_sha256, MANIFESTS)}
    records, edges, excluded, relations, _ = inputs()
    with CSV_PATH.open(encoding="utf-8", newline="") as stream:
        original = tuple(csv.DictReader(stream))
    manifest, inventory = _prepare_reduced_candidate_execution(
        payload, SELECTION_SHA256, roots, manifests, original, records, edges, relations, excluded)
    if (Counter(r.partition for r in manifest.records) != {"desarrollo": 485, "evaluacion_provisional": 74}
            or manifest.selection_version != metadata["selection_version"]):
        raise ValueError("Unexpected reservation")
    model = tf.keras.models.load_model(model_path, compile=False,
        custom_objects={"preprocess_input": tf.keras.applications.mobilenet_v2.preprocess_input})
    if model.output_shape != (None, 18):
        raise ValueError("Model must have 18 outputs")
    if "classes" in metadata:
        layer = model.get_layer("preprocessing")
        if (metadata.get("preprocessing") != "raw RGB / 127.5 - 1, applied once in model"
                or not isinstance(layer, tf.keras.layers.Rescaling)
                or abs(float(layer.scale) - 1 / 127.5) > 1e-9
                or float(layer.offset) != -1 or model.input_shape != (None, 224, 224, 3)):
            raise ValueError("Unexpected input preprocessing")
    truth, predicted, details = [], [], []
    inference_seconds = 0.0
    for pixels, labels, batch in inspect_candidate_batches(
            manifest, "evaluacion_provisional", batch_size=4, inventory=inventory):
        start = time.perf_counter()
        scores = model(pixels, training=False).numpy()
        inference_seconds += time.perf_counter() - start
        if scores.shape != (len(batch), 18) or not np.isfinite(scores).all():
            raise ValueError("Invalid model output")
        guesses = np.argmax(scores, axis=1).tolist()
        truth.extend(labels.tolist())
        predicted.extend(guesses)
        details.extend({"image_id": row.image_id, "actual": int(label), "predicted": guess}
                       for row, label, guess in zip(batch, labels, guesses))
    if len(truth) != 74 or set(truth) != set(range(18)):
        raise ValueError("Unexpected evaluation coverage")
    if hashlib.sha256(model_path.read_bytes()).hexdigest() != model_hash or metadata_path.read_bytes() != metadata_bytes:
        raise ValueError("Model or training metadata changed during evaluation")
    result = calculate_metrics(truth, predicted, config.classes)
    result.update({"classification": "EXPERIMENTAL_NO_VALIDADO", "model": str(model_path),
                   "model_sha256": model_hash, "training_metadata_sha256": hashlib.sha256(metadata_bytes).hexdigest(),
                   "selection_sha256": manifest.sha256, "selection_version": manifest.selection_version,
                   "partition": "evaluacion_provisional", "samples": len(truth),
                   "inference_seconds": inference_seconds, "tensorflow_version": tf.__version__,
                   "limitations": "Exploratory reservation; not an independent field evaluation or validated diagnosis.",
                   "predictions": details})
    output = ROOT / "model_artifacts" / ("evaluacion_" + datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ"))
    output.mkdir(exist_ok=False)
    (output / "evaluation.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Results: {output / 'evaluation.json'}", flush=True)


if __name__ == "__main__":
    main()
