<div align="center">

# 🌸 Patli

**Predecir tu hoy para proteger tu mañana**

Clasificación de 14 hallazgos en radiografías de tórax con deep learning y explicaciones visuales (Grad-CAM)

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![TensorFlow](https://img.shields.io/badge/TensorFlow-Keras-FF6F00?logo=tensorflow&logoColor=white)
![Flask](https://img.shields.io/badge/API-Flask-000000?logo=flask)
![React](https://img.shields.io/badge/Web-React-61DAFB?logo=react&logoColor=black)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)

![Demo de Patli](docs/Screencast-From-2026-12-27-13-14-11.gif)
[🧠 Cómo se desarrolló el modelo](docs/MODELO.md)

</div>

> ⚠️ Proyecto educativo y de portfolio. **No es un dispositivo médico ni sirve para diagnosticar.**

## ✨ Qué hace

1. Subes una radiografía de tórax (PNG o JPG).
2. El modelo estima la probabilidad de cada uno de los 14 hallazgos.
3. Grad-CAM resalta las zonas que más influyeron en la predicción que elijas.

## 🏗️ Arquitectura

```mermaid
flowchart LR
    U[Usuario] --> W[Web en React]
    W -->|/predict y /gradcam| A[API en Flask]
    A --> P[Preprocesamiento DenseNet]
    P --> M[Modelo DenseNet en Keras]
    M --> A
```

| Método | Ruta | Devuelve |
|---|---|---|
| GET | `/health` | Estado del servicio |
| POST | `/predict` | Probabilidad de cada hallazgo |
| POST | `/gradcam` | Imagen PNG con el mapa de calor |

## 🔍 Un reto que resolví

Al principio la API daba probabilidades distintas a las del notebook. La causa era el *training-serving skew*: la API dividía los píxeles entre 255 y el modelo esperaba la normalización de DenseNet. Igualar el preprocesamiento corrigió la diferencia.

## 🚀 Ejecutarlo en local

Necesitas Git y Docker.

```bash
git clone https://github.com/AlexxScript/xraypatli.git
cd xraypatli
# Descarga el modelo de https://github.com/AlexxScript/xraypatli/releases/tag/v1.0 y guárdalo en backend/model/model.keras
docker compose up --build
```

Abre http://localhost:3000

## 📁 Estructura

```
├── backend/   # API, inferencia, Grad-CAM y pruebas
├── web/       # Interfaz en React
├── docs/      # Documentación del modelo
└── docker-compose.yml
```

## 📊 Resultados

| Métrica (conjunto de prueba) | Valor |
|---|---|
| AUC-ROC promedio | COMPLETAR |

El detalle por clase está en [docs/MODELO.md](docs/MODELO.md).

## ⚠️ Limitaciones

- Las etiquetas de ChestX-ray14 se extrajeron automáticamente de informes radiológicos y contienen errores.
- El modelo no se ha validado clínicamente ni con imágenes de otros hospitales.
- Grad-CAM muestra qué influyó en el modelo; no delimita una lesión.


## 📚 Datos

[NIH ChestX-ray14](https://nihcc.app.box.com/v/ChestXray-NIHCC) (Wang et al., CVPR 2017).

## 👤 Autor

**LUIS ALEJANDRO** · [LinkedIn](https://www.linkedin.com/in/alejandro-ameneyro?utm_source=share_via&utm_content=profile&utm_medium=member_android) · [Correo](mailto:ameneyroalex@gmail.com)