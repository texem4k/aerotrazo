"""Constantes ajustables. Ningún otro módulo debe contener valores mágicos.

Contenido: cámara y resolución, ruta del modelo de manos, umbrales de detección y gestos,
suavizado, tiempos de permanencia, paleta BGR, grosores y medidas de la barra.

Dependencias: ninguna del paquete.
Notas:
- model/ no lo importa: recibe los valores como parámetros.
- Valores de partida: gesto estable 3-5 fotogramas, confirmar botón 0,8 s, limpiar todo 1 s.
"""

from pathlib import Path

# ---------- Config para cámara ----------
CAMERA_INDEX = 0
RES_CAM = (1280, 720)  # resolución pedida; la cámara puede dar otra: usar frame.shape
FPS = 30
MAX_READ_FAILURES = 30  # lecturas fallidas seguidas antes de dar la cámara por perdida
FPS_METER_ALPHA = 0.1  # media exponencial del medidor de FPS: menor = lectura más estable

# ---------- Modelo detector de manos y conexiones entre puntos----------
HANDMODEL_PATH = Path(__file__).resolve().parent / "hand_landmarker.task"
HANDMODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
    "hand_landmarker/float16/latest/hand_landmarker.task"
)

# ---------- Detección y suavizado de manos ----------
NUM_HANDS = 2
MIN_DETECTION_CONF = 0.5  # confianza mínima para detectar una mano nueva en el fotograma
MIN_PRESENCE_CONF = 0.5  # confianza mínima de que la mano sigue presente (puntos válidos)
MIN_TRACKING_CONF = 0.5  # confianza mínima del seguimiento; si baja, vuelve a detectar
SMOOTH_ALPHA = 0.5  # filtro exponencial por mano: 1 = sin suavizado, menor = más suave
LOST_FRAMES_RESET = 3  # fotogramas sin ver una mano antes de reiniciar su suavizado

CONNECTION_HAND = [
    (0, 1),
    (1, 2),
    (2, 3),
    (3, 4),
    (0, 5),
    (5, 6),
    (6, 7),
    (7, 8),
    (5, 9),
    (9, 10),
    (10, 11),
    (11, 12),
    (9, 13),
    (13, 14),
    (14, 15),
    (15, 16),
    (13, 17),
    (0, 17),
    (17, 18),
    (18, 19),
    (19, 20),
]


# ---------- Nº píxeles de grosor del trazo ----------
THICKNESS = [10, 20, 40, 60, 80, 100]

# ---------- Nº de fotogramas seguidos para aceptar un gesto ----------
N_FRAMES = 4
