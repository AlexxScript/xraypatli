import json
from pathlib import Path
MODEL_PATH = "model/model.keras"
_cfg = json.loads(Path("model/config.json").read_text())
CLASSES = _cfg["classes"]
THRESHOLDS = dict(zip(CLASSES, _cfg["thresholds"]))
IMG_SIZE = (224, 224)
COLOR_MODE = "RGB"                # "L" si entrenaste en escala de grises
SCALE = 1 / 255.0                 # 1.0 si el modelo ya normaliza por dentro
MAX_BYTES = 5 * 1024 * 1024
