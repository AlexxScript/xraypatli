from flask import Flask, Response, jsonify, request

from . import config, gradcam, inference

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = config.MAX_BYTES


def read_image():
    """Devuelve los bytes de la imagen, o None si falta o no es válida."""
    file = request.files.get("file")
    if file is None:
        return None
    data = file.read()
    try:
        inference.preprocess(data)
    except Exception:
        return None
    return data


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.post("/predict")
def predict():
    data = read_image()
    if data is None:
        return jsonify(error="Envía una imagen válida en el campo 'file'"), 400
    return jsonify(probabilidades=inference.predict(inference.preprocess(data)),
               umbrales=config.THRESHOLDS)


@app.post("/gradcam")
def grad_cam():
    data = read_image()
    disease = request.form.get("disease")
    if data is None or disease not in config.CLASSES:
        return jsonify(error="Imagen o enfermedad no válida"), 400
    png = gradcam.overlay_png(data, config.CLASSES.index(disease))
    return Response(png, mimetype="image/png")
