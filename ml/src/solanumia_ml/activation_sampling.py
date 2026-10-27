"""Optional bounded MobileNetV2 activation summaries for one development image."""
import time

LAYERS = {"stem": "Conv1_relu", "inverted": "block_6_expand_relu", "features": "out_relu"}


def make_sampler(base, preprocessing, classifier=None):
    import tensorflow as tf

    probe = tf.keras.Model(base.input, [base.get_layer(name).output for name in LAYERS.values()])

    def sample(pixels):
        started = time.perf_counter()
        outputs = probe(preprocessing(pixels[:1]), training=False)
        result = {}
        items = list(zip(LAYERS.items(), outputs))
        if classifier is not None:
            pooled = tf.reduce_mean(outputs[-1], axis=(1, 2))
            items.append((("classifier", "classification"), classifier(pooled, training=False)))
        for (group, name), tensor in items:
            result[group] = {
                "name": name, "type": "MobileNetV2", "shape": list(tensor.shape),
                "min": float(tf.reduce_min(tensor).numpy()), "max": float(tf.reduce_max(tensor).numpy()),
                "mean": float(tf.reduce_mean(tensor).numpy()),
                "magnitude": float((tf.reduce_max(tensor) if group == "classifier"
                                    else tf.reduce_mean(tf.abs(tensor))).numpy()),
            }
        return result, time.perf_counter() - started

    return sample
