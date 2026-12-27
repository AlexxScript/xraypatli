import io
from functools import lru_cache
import tensorflow as tf
import numpy as np
from PIL import Image

from . import config


def preprocess(data: bytes):
    image = tf.io.decode_image(data, channels=3, expand_animations=False)
    image = tf.cast(image, tf.float32)
    image = tf.image.resize(image, [224, 224])
    image = tf.keras.applications.densenet.preprocess_input(image)
    return tf.expand_dims(image, axis=0)


@lru_cache(maxsize=1)
def get_model():
    import keras
    return keras.models.load_model(config.MODEL_PATH, compile=False)


def predict(x: np.ndarray) -> dict:
    out = get_model().predict(x, verbose=0)[0]
    if len(out) == 1:  # salida sigmoide: probabilidad de la segunda clase
        out = [1 - out[0], out[0]]
    if len(out) != len(config.CLASSES):
        raise ValueError("CLASSES no coincide con la salida del modelo")
    return {c: float(p) for c, p in zip(config.CLASSES, out)}
