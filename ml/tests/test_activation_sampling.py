import json
import time

import numpy as np
import pytest

from solanumia_ml.activation_sampling import LAYERS, make_sampler


def test_mobilenet_sampling_is_exact_and_does_not_change_weights(tmp_path):
    tf = pytest.importorskip("tensorflow")
    from solanumia_ml.training_observer import TrainingObserver

    tf.keras.utils.set_random_seed(17)
    with tf.device("/CPU:0"):
        base = tf.keras.applications.MobileNetV2(include_top=False, weights=None, input_shape=(224, 224, 3))
        base.trainable = False
        preprocessing = tf.keras.layers.Rescaling(1 / 127.5, offset=-1)
        classifier = tf.keras.layers.Dense(18, activation="softmax", name="classification")
        sample = make_sampler(base, preprocessing, classifier)
        pixels = tf.reshape(tf.cast(tf.range(224 * 224 * 3) % 256, tf.float32), (1, 224, 224, 3))
        base(preprocessing(pixels), training=False)  # Warm up CPU kernels before timing.
        before = [w.numpy().copy() for w in base.weights]
        baseline_started = time.perf_counter()
        base(preprocessing(pixels), training=False)
        baseline = time.perf_counter() - baseline_started
        values, elapsed = sample(pixels)
        direct = tf.keras.Model(base.input, [base.get_layer(n).output for n in LAYERS.values()])(
            preprocessing(pixels), training=False)
        for (group, name), tensor in zip(LAYERS.items(), direct):
            assert values[group]["name"] == name
            assert values[group]["shape"] == list(tensor.shape)
            assert values[group]["magnitude"] == pytest.approx(float(tf.reduce_mean(tf.abs(tensor))))
            assert values[group]["mean"] == pytest.approx(float(tf.reduce_mean(tensor)))
        probabilities = classifier(tf.reduce_mean(direct[-1], axis=(1, 2)), training=False)
        assert values["classifier"]["magnitude"] == pytest.approx(float(tf.reduce_max(probabilities)))
        assert all(np.array_equal(old, w.numpy()) for old, w in zip(before, base.weights))
        # One synthetic optimizer step on a small classifier, followed by the actual observer path.
        head = classifier
        optimizer = tf.keras.optimizers.SGD(0.01)
        with tf.GradientTape() as tape:
            logits = head(tf.reduce_mean(base(preprocessing(pixels), training=False), axis=(1, 2)))
            loss = tf.reduce_mean(tf.keras.losses.sparse_categorical_crossentropy(tf.constant([1]), logits))
        optimizer.apply_gradients(zip(tape.gradient(loss, head.trainable_weights), head.trainable_weights))
        after_training, _ = sample(pixels)
        assert after_training["classifier"]["magnitude"] != values["classifier"]["magnitude"]
        path = tmp_path / "event.json"
        with TrainingObserver(path, 1, 1, interval=0) as observer:
            observer.activations(after_training, 1, 1, elapsed)
            observer.batch(1, 1, float(loss), 0.0)
            event = json.loads(path.read_text())
            assert event["activations"] == after_training
            assert event["activation_sample"]["images"] == 1
        print(f"CPU forward baseline={baseline:.3f}s sample={elapsed:.3f}s; one sample per epoch")
