"""HandTracker: localiza hasta dos manos y suaviza sus puntos.

Dependencias: cv2 (BGR a RGB), mediapipe, config, detection.types.
Contratos:
- detect(frame_bgr, timestamp_ms) -> list[Hand]; lista vacía si no hay manos.
- close() y uso con `with`.
Notas:
- MediaPipe 1.4.0 no incluye mp.solutions: usar HandLandmarker (Tasks) en modo VIDEO,
  num_hands=2 y el modelo hand_landmarker.task, que se descarga aparte.
- MediaPipe exige que timestamp_ms crezca en cada llamada; detect lo garantiza subiendo
  1 ms los valores repetidos (time.monotonic tiene poca resolución en Windows).
- Camera entrega la imagen ya espejada (modo selfie), que es lo que MediaPipe espera para
  etiquetar la lateralidad: la etiqueta ya es la mano real del usuario, no se invierte.
- El suavizado va por mano y se reinicia cuando la mano desaparece.
"""

from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision

from .. import config
from .types import Hand, Handedness

_HANDEDNESS = {"Left": Handedness.LEFT, "Right": Handedness.RIGHT}


class HandTracker:
    """Detecta hasta dos manos con MediaPipe y suaviza sus puntos por mano."""

    def __init__(self, model_path=config.HANDMODEL_PATH):
        """Inicialización del modelo de manos"""
        model_path = Path(model_path)
        if not model_path.is_file():
            raise FileNotFoundError(
                f"Falta el modelo de manos en {model_path}. "
                f"Descárgalo de {config.HANDMODEL_URL}"
            )
        options = vision.HandLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=str(model_path)),
            running_mode=vision.RunningMode.VIDEO,
            num_hands=config.NUM_HANDS,
            min_hand_detection_confidence=config.MIN_DETECTION_CONF,
            min_hand_presence_confidence=config.MIN_PRESENCE_CONF,
            min_tracking_confidence=config.MIN_TRACKING_CONF,
        )

        self._landmarker = vision.HandLandmarker.create_from_options(options)
        self._smoothed: dict[Handedness, np.ndarray] = {}
        self._missed: dict[Handedness, int] = {}
        self._last_timestamp_ms = -1

    def detect(self, frame_bgr, timestamp_ms: int) -> list[Hand]:
        """Detecta y devuelve una 'Hand', abtracción de una mano con sus puntos y confianza"""
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        timestamp_ms = max(int(timestamp_ms), self._last_timestamp_ms + 1)
        self._last_timestamp_ms = timestamp_ms
        result = self._landmarker.detect_for_video(image, timestamp_ms)

        hands = []
        seen = set()
        for landmarks, categories in zip(
            result.hand_landmarks, result.handedness, strict=True
        ):
            category = categories[0]
            side = _HANDEDNESS[category.category_name]
            if side in seen:  # dos detecciones con la misma etiqueta: se conserva la primera
                continue
            seen.add(side)
            raw = np.array([[p.x, p.y] for p in landmarks], dtype=np.float32)
            hands.append(Hand(self._smooth(side, raw), side, float(category.score)))

        self._update_missing(seen)
        return hands

    def _smooth(self, side: Handedness, points: np.ndarray) -> np.ndarray:
        """Aplica el filtro exponencial a los puntos de una mano."""
        self._missed[side] = 0
        previous = self._smoothed.get(side)
        if previous is not None:
            alpha = config.SMOOTH_ALPHA
            points = alpha * points + (1 - alpha) * previous
        self._smoothed[side] = points
        return points

    def _update_missing(self, seen: set) -> None:
        """Cuenta los fotogramas sin ver cada mano y reinicia su suavizado al perderla."""
        for side in list(self._smoothed):
            if side in seen:
                continue
            self._missed[side] = self._missed.get(side, 0) + 1
            if self._missed[side] >= config.LOST_FRAMES_RESET:
                del self._smoothed[side]
                del self._missed[side]

    def close(self) -> None:
        """Libera el detector de MediaPipe."""
        self._landmarker.close()

    def __enter__(self):
        """Devuelve el tracker al entrar en un bloque `with`."""
        return self

    def __exit__(self, *exc):
        """Cierra el tracker al salir del bloque `with`."""
        self.close()


def draw_skeleton(frame_bgr, hands: list[Hand]) -> None:
    """Dibuja puntos y conexiones sobre el fotograma (depuración)."""
    h, w = frame_bgr.shape[:2]
    for hand in hands:
        pts = [(int(x * w), int(y * h)) for x, y in hand.points]
        for a, b in config.CONNECTION_HAND:
            cv2.line(frame_bgr, pts[a], pts[b], config.SKELETON_LINE_COLOR, 2)
        for p in pts:
            cv2.circle(frame_bgr, p, 4, config.SKELETON_POINT_COLOR, -1)
