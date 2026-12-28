# 🧠 Desarrollo del modelo

[← Volver al README](../README.md)

Clasificador de 14 hallazgos en radiografías de tórax, entrenado con NIH ChestX-ray14. **AUC-ROC promedio en prueba: 0,835.**

## 1. Redes neuronales convolucionales

Una red convolucional (CNN) aprende a reconocer patrones en imágenes aplicando pequeños filtros que recorren toda la imagen.

- **Convolución:** cada filtro produce un mapa que indica dónde aparece un patrón.
- **Activación:** una función no lineal permite aprender relaciones complejas.
- **Reducción (*pooling*):** disminuye la resolución y conserva lo más relevante.
- **Jerarquía:** las primeras capas suelen detectar bordes y texturas; las profundas, estructuras más complejas.

## 2. Arquitectura: DenseNet121

En una DenseNet, dentro de cada bloque denso cada capa recibe las salidas de **todas las anteriores**. Esto favorece la reutilización de características y el flujo del gradiente con relativamente pocos parámetros.

```mermaid
flowchart LR
    A[Imagen 224x224x3] --> B[Convolución inicial]
    B --> C[4 bloques densos<br/>6, 12, 24 y 16 capas]
    C --> D[Global average pooling]
    D --> E[14 salidas sigmoide]
```

Entre los bloques hay capas de transición que reducen el tamaño. Se usan 14 sigmoides, y no *softmax*, porque una radiografía puede tener varios hallazgos a la vez.

Se partió de pesos preentrenados en ImageNet (*transfer learning*). El enfoque está inspirado en [DannyNet](https://www.kaggle.com/code/tjmiljr/dannynet-keras-final).

## 3. Datos

[ChestX-ray14 a 224×224](https://www.kaggle.com/datasets/khanfashee/nih-chest-x-ray-14-224x224-resized). La división es **por paciente** (semilla 42) para que nadie aparezca en dos conjuntos.

| Conjunto | Pacientes | Uso |
|---|---|---|
| Entrenamiento | 70 % | Aprender los pesos |
| Validación | 10 % | Elegir el modelo y los umbrales |
| Prueba | 20 % | Evaluación final |

## 4. Preprocesamiento y aumento de datos

Lectura en 3 canales, redimensionado bilineal a 224×224 y `densenet.preprocess_input`. La API aplica exactamente lo mismo.

Solo en entrenamiento: volteo horizontal, cambios de brillo (±25) y contraste (0,9 a 1,1) y recorte aleatorio (85 a 100 %).

## 5. Entrenamiento

| | Fase 1 | Fase 2 |
|---|---|---|
| Qué se entrena | Solo la capa de salida | Toda la red salvo *BatchNorm* |
| Tasa inicial (AdamW) | 1e-3 | 5e-5 |
| Épocas máximas | 5 | 25 |

- **Pérdida:** *binary focal cross-entropy* (γ=2), que reduce el peso de los ejemplos fáciles.
- **Lote:** 32. **Weight decay:** 1e-5.
- **Control:** se guarda el modelo con mejor AUC de validación, la tasa se reduce tras 2 épocas sin mejora y se detiene tras 5.
- **Hardware:** GPU T4 en Google Colab, con respaldo por época en Drive.

La fase 1 alcanzó un AUC de validación de 0,738.

## 6. Resultados en prueba

Los umbrales maximizan el F1 en **validación**.

| Hallazgo | Positivos | AUC-ROC | AUC-PR | Umbral | Precisión | Sensibilidad | F1 |
|---|---|---|---|---|---|---|---|
| Atelectasis | 2202 | 0,810 | 0,342 | 0,350 | 0,315 | 0,555 | 0,402 |
| Cardiomegaly | 580 | 0,908 | 0,291 | 0,342 | 0,345 | 0,393 | 0,367 |
| Consolidation | 960 | 0,806 | 0,162 | 0,320 | 0,188 | 0,416 | 0,259 |
| Edema | 460 | 0,896 | 0,167 | 0,420 | 0,219 | 0,283 | 0,247 |
| Effusion | 2543 | 0,883 | 0,513 | 0,434 | 0,494 | 0,549 | 0,520 |
| Emphysema | 577 | 0,919 | 0,371 | 0,348 | 0,439 | 0,437 | 0,438 |
| Fibrosis | 338 | 0,806 | 0,099 | 0,286 | 0,129 | 0,302 | 0,181 |
| Hernia | 44 | 0,937 | 0,265 | 0,227 | 0,320 | 0,364 | 0,340 |
| Infiltration | 3890 | 0,709 | 0,344 | 0,387 | 0,330 | 0,531 | 0,407 |
| Mass | 958 | 0,835 | 0,299 | 0,340 | 0,326 | 0,410 | 0,363 |
| Nodule | 1257 | 0,763 | 0,226 | 0,342 | 0,286 | 0,300 | 0,293 |
| Pleural_Thickening | 632 | 0,803 | 0,150 | 0,350 | 0,178 | 0,312 | 0,226 |
| Pneumonia | 269 | 0,741 | 0,036 | 0,251 | 0,048 | 0,245 | 0,080 |
| Pneumothorax | 971 | 0,870 | 0,296 | 0,359 | 0,306 | 0,496 | 0,378 |

**Lectura:** el modelo ordena razonablemente bien los casos (AUC-ROC), pero con clases raras la precisión es baja. En *Pneumonia*, cerca de 1 de cada 20 avisos es correcto. No es apto para uso clínico.

## 7. Explicabilidad

Grad-CAM sobre `conv5_block16_concat` resalta las zonas que influyeron en cada predicción. Su resolución es baja y no delimita lesiones.

## 8. Limitaciones y mejoras

- Las etiquetas se extrajeron automáticamente de informes y contienen ruido.
- El volteo horizontal altera la lateralidad anatómica; conviene medir su efecto en otro experimento.
- Sin validación externa, calibración ni análisis por edad, sexo o proyección.

## Referencias

- Wang et al., *ChestX-ray8*, CVPR 2017.
- Huang et al., *Densely Connected Convolutional Networks*, CVPR 2017.
- Lin et al., *Focal Loss for Dense Object Detection*, ICCV 2017.
- Selvaraju et al., *Grad-CAM*, ICCV 2017.
