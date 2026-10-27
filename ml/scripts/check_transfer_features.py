"""Check two approved development candidates with explicit local MobileNetV2 weights.

This diagnostic does not train, download, or authorize an experiment.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from diagnose_academic_learning import verified_development

from solanumia_ml.image_batches import inspect_candidate_batches


def feature_metrics(features):
    values = np.asarray(features)
    if values.ndim != 2 or values.shape[0] != 2 or not np.isfinite(values).all():
        raise ValueError("Expected finite feature vectors for exactly two images")
    within = np.ptp(values, axis=1)
    difference = np.max(np.abs(values[0] - values[1]))
    if np.any(within <= 1e-6) or difference <= 1e-6:
        raise ValueError("Features are constant or insufficiently different")
    return {"within_image_ranges": within.tolist(), "max_image_difference": float(difference)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("weights", type=Path, help="Existing local Keras MobileNetV2 no-top weights")
    args = parser.parse_args()
    if not args.weights.is_file():
        parser.error("weights must be an existing local file; downloads are disabled")

    import tensorflow as tf

    manifest, inventory = verified_development(two_only=True)
    pixels, labels, records = next(inspect_candidate_batches(
        manifest, "desarrollo", batch_size=2, inventory=inventory))
    with tf.device("/CPU:0"):
        base = tf.keras.applications.MobileNetV2(
            include_top=False, weights=None, input_shape=(224, 224, 3))
        base.load_weights(str(args.weights))
        base.trainable = False
        inputs = tf.keras.Input((224, 224, 3))
        x = tf.keras.layers.Lambda(tf.keras.applications.mobilenet_v2.preprocess_input)(inputs)
        x = base(x, training=False)
        x = tf.keras.layers.GlobalAveragePooling2D()(x)
        features = tf.keras.Model(inputs, x)(pixels, training=False).numpy()
    result = feature_metrics(features)
    result.update({"image_ids": [r.image_id for r in records], "labels": labels.tolist(),
                   "weights": str(args.weights.resolve()), "classification": "EXPERIMENTAL_NO_VALIDADO"})
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
