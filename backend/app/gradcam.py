import cv2
import numpy as np
import tensorflow as tf

from . import inference

LAST_CONV_LAYER = "conv5_block16_concat"


def make_heatmap(x, class_index: int) -> np.ndarray:
    model = inference.get_model()
    grad_model = tf.keras.models.Model(
        inputs=model.inputs,
        outputs=[model.get_layer(LAST_CONV_LAYER).output, model.output],
    )
    with tf.GradientTape() as tape:
        conv_outputs, predictions = grad_model(x)
        class_channel = predictions[:, class_index]
    grads = tape.gradient(class_channel, conv_outputs)
    pooled = tf.reduce_mean(grads, axis=(0, 1, 2))
    heatmap = tf.squeeze(conv_outputs[0] @ pooled[..., tf.newaxis])
    heatmap = tf.maximum(heatmap, 0)
    max_value = tf.reduce_max(heatmap)
    if max_value != 0:
        heatmap /= max_value
    return heatmap.numpy()


def overlay_png(data: bytes, class_index: int) -> bytes:
    original = tf.io.decode_image(data, channels=3, expand_animations=False).numpy()
    heatmap = make_heatmap(inference.preprocess(data), class_index)
    heatmap = cv2.resize(heatmap, (original.shape[1], original.shape[0]))
    color = cv2.applyColorMap(np.uint8(255 * heatmap), cv2.COLORMAP_JET)  # BGR
    base = cv2.cvtColor(original, cv2.COLOR_RGB2BGR)
    mix = cv2.addWeighted(base, 0.6, color, 0.4, 0)
    ok, png = cv2.imencode(".png", mix)
    if not ok:
        raise RuntimeError("No se pudo generar la imagen")
    return png.tobytes()
