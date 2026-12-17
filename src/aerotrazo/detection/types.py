"""Tipos que intercambian detección, acciones y barra.

Dependencias: numpy. Sin cv2 ni mediapipe, para probar los gestos sin cámara.
Contratos:
- Handedness (Enum): LEFT, RIGHT. Mano real del usuario.
- Hand: points (float32, 21x2, normalizados 0-1), handedness, confidence (0-1).
- Gesture (Enum): DRAW, ERASE, SELECT, POINT, OPEN, AREA, NONE.
- GestureEvent: gesture, pointer (x, y en píxeles), handedness. Uno por mano visible.
Notas:
- Dataclasses inmutables; Hand con eq=False porque contiene un ndarray.
- Los puntos siguen el orden de MediaPipe (4 = punta del pulgar, 8 = punta del índice).
"""

from dataclasses import dataclass
from enum import Enum, auto

import numpy as np


class Handedness(Enum):
    """Mano real del usuario: izquierda o derecha."""

    LEFT = auto()
    RIGHT = auto()


class Gesture(Enum):
    """Gestos reconocibles de una mano."""

    DRAW = auto()
    ERASE = auto()
    SELECT = auto()
    POINT = auto()
    OPEN = auto()
    AREA = auto()
    NONE = auto()


@dataclass(frozen=True, eq=False)
class Hand:
    """Una mano detectada: 21 puntos normalizados, lateralidad y confianza."""

    points: np.ndarray
    handedness: Handedness
    confidence: float

    def __post_init__(self) -> None:
        """Valida la forma de los puntos y los deja como array de solo lectura."""
        points = np.array(self.points, dtype=np.float32)
        if points.shape != (21, 2):
            raise ValueError(f"points debe tener forma (21, 2): {points.shape}")
        points.setflags(write=False)
        object.__setattr__(self, "points", points)


@dataclass(frozen=True)
class GestureEvent:
    """Gesto reconocido en una mano, con la posición del puntero en píxeles."""

    gesture: Gesture
    pointer: tuple[float, float]
    handedness: Handedness
