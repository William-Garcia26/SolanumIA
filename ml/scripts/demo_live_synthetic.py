"""Demostración local supervisada: datos sintéticos, sin modelos ni fotografías."""
import json
import sys
import time
from pathlib import Path

import numpy as np
import tensorflow as tf

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ml" / "src"))
from solanumia_ml.training_observer import TrainingObserver

EVENT = ROOT / "visualizador-neuronal" / "public" / "entrenamiento.json"


def main():
    tf.keras.utils.set_random_seed(41)
    tf.config.set_visible_devices([], "GPU")
    model = tf.keras.Sequential([
        tf.keras.layers.Input((2,)),
        tf.keras.layers.Dense(2, kernel_initializer="zeros", bias_initializer="zeros"),
    ])
    optimizer = tf.keras.optimizers.SGD(learning_rate=0.3)
    inputs = tf.constant([[-2., -1.], [-1., 1.], [1., -1.], [2., 1.]], dtype=tf.float32)
    labels = tf.constant([0, 0, 1, 1], dtype=tf.int32)
    EVENT.parent.mkdir(parents=True, exist_ok=True)
    # Never replace a previous academic run or another demonstration.
    try:
        with EVENT.open("x", encoding="utf-8") as stream:
            json.dump({"preparing": True}, stream)
    except FileExistsError:
        raise SystemExit("Ya existe entrenamiento.json; consérvalo o retíralo manualmente antes de la demostración.") from None
    print("Demostración sintética en CPU: 4 épocas, 4 lotes por época, sin guardar modelo.", flush=True)
    with TrainingObserver(EVENT, 4, 4, source="synthetic") as live:
        for epoch in range(1, 5):
            loss_sum = correct = count = 0
            for batch in range(1, 5):
                with tf.GradientTape() as tape:
                    logits = model(inputs, training=True)
                    loss = tf.reduce_mean(tf.keras.losses.sparse_categorical_crossentropy(
                        labels, logits, from_logits=True))
                gradients = tape.gradient(loss, model.trainable_weights)
                optimizer.apply_gradients(zip(gradients, model.trainable_weights))
                loss_sum += float(loss.numpy()) * len(labels)
                correct += int(np.sum(np.argmax(logits.numpy(), axis=1) == labels.numpy()))
                count += len(labels)
                live.batch(epoch, batch, loss_sum / count, correct / count)
                print(json.dumps({"epoch": epoch, "batch": batch, "loss": loss_sum / count,
                                  "accuracy": correct / count}), flush=True)
                time.sleep(2.1)  # Gives the browser time to poll each real update.
            live.epoch({"epoch": epoch, "loss": loss_sum / count,
                        "training_accuracy": correct / count})
    print("Demostración finalizada. El JSON queda disponible para inspección.", flush=True)


if __name__ == "__main__":
    main()
