"""Run a bounded ImageNet transfer-learning check on two development images."""
import argparse
import json
from pathlib import Path

import numpy as np
from diagnose_academic_learning import verified_development

from solanumia_ml.experiment import first_experiment_config
from solanumia_ml.image_batches import inspect_candidate_batches


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("weights", type=Path)
    args = parser.parse_args()
    if not args.weights.is_file():
        parser.error("weights must be an existing local file")

    import tensorflow as tf

    manifest, inventory = verified_development(two_only=True)
    pixels, labels, records = next(inspect_candidate_batches(
        manifest, "desarrollo", batch_size=2, inventory=inventory))
    tf.keras.utils.set_random_seed(first_experiment_config().seed)
    with tf.device("/CPU:0"):
        base = tf.keras.applications.MobileNetV2(
            include_top=False, weights=None, input_shape=(224, 224, 3))
        base.load_weights(str(args.weights))
        base.trainable = False
        inputs = tf.keras.Input((224, 224, 3))
        x = tf.keras.layers.Lambda(tf.keras.applications.mobilenet_v2.preprocess_input)(inputs)
        x = base(x, training=False)
        x = tf.keras.layers.GlobalAveragePooling2D()(x)
        outputs = tf.keras.layers.Dense(18, activation="softmax")(x)
        model = tf.keras.Model(inputs, outputs)
        optimizer = tf.keras.optimizers.Adam(learning_rate=0.001)
        initial = model(pixels, training=False).numpy()
        history = []
        for _ in range(30):
            with tf.GradientTape() as tape:
                scores = model(pixels, training=True)
                loss = tf.reduce_mean(tf.keras.losses.sparse_categorical_crossentropy(labels, scores))
            gradients = tape.gradient(loss, model.trainable_weights)
            if not bool(tf.math.is_finite(loss).numpy()) or any(
                g is None or not bool(tf.reduce_all(tf.math.is_finite(g)).numpy()) for g in gradients
            ):
                raise RuntimeError("Invalid loss or gradients")
            optimizer.apply_gradients(zip(gradients, model.trainable_weights))
            history.append(float(loss.numpy()))
            inference = model(pixels, training=False).numpy()
            if np.array_equal(np.argmax(inference, axis=1), labels):
                break
        result = {
            "classification": "EXPERIMENTAL_NO_VALIDADO",
            "image_ids": [r.image_id for r in records], "labels": labels.tolist(),
            "initial_loss": float(tf.reduce_mean(
                tf.keras.losses.sparse_categorical_crossentropy(labels, initial)).numpy()),
            "steps": len(history), "last_training_loss": history[-1],
            "inference_loss": float(tf.reduce_mean(
                tf.keras.losses.sparse_categorical_crossentropy(labels, inference)).numpy()),
            "inference_predictions": np.argmax(inference, axis=1).tolist(),
            "inference_probabilities_for_labels": inference[np.arange(2), labels].tolist(),
            "base_trainable_weights": len(base.trainable_weights),
            "head_trainable_tensors": len(model.trainable_weights),
        }
        print(json.dumps(result, indent=2))
        if not np.array_equal(np.argmax(inference, axis=1), labels):
            raise SystemExit("Two-image inference check failed")


if __name__ == "__main__":
    main()
