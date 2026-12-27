# Ajusta estos valores a tu entrenamiento
MODEL_PATH = "model/XrayFinal_focal_loss_final(1).keras"
CLASSES = [
    'Atelectasis', 'Cardiomegaly', 'Consolidation', 'Edema', 'Effusion',
    'Emphysema', 'Fibrosis', 'Hernia', 'Infiltration', 'Mass',
    'Nodule', 'Pleural_Thickening', 'Pneumonia', 'Pneumothorax'
] # mismo orden que en el entrenamiento
IMG_SIZE = (224, 224)
COLOR_MODE = "RGB"                # "L" si entrenaste en escala de grises
SCALE = 1 / 255.0                 # 1.0 si el modelo ya normaliza por dentro
MAX_BYTES = 5 * 1024 * 1024
