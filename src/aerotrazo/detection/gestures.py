"""GestureRecognizer: clasifica el gesto de cada mano.

Dependencias: numpy, config, detection.types. Sin cv2 ni mediapipe.
Contrato: recognize(hands, frame_size) -> list[GestureEvent], uno por mano;
frame_size = (ancho, alto), no el shape de numpy (alto, ancho).
Gestos: DRAW índice; POINT índice y corazón; OPEN mano abierta; ERASE puño;
        SELECT pellizco; AREA pulgar e índice en L.
Notas:
- Estabilidad por mano: mientras un gesto nuevo se confirma, se emite el último estable,
  nunca NONE. Entrar en un gesto exige config.N_FRAMES fotogramas seguidos; salir de DRAW,
  solo config.DRAW_EXIT_FRAMES, para no dejar una cola de puntos al final del trazo.
- Dedo extendido: la punta está más lejos de la muñeca que la PIP, con histéresis entre
  config.FINGER_EXTENDED_ON y _OFF. No depende de la orientación de la mano.
- Puntero: punta del índice; en SELECT, centro del pellizco; en ERASE, centro de la palma.
  Se recorta al fotograma: MediaPipe puede dar coordenadas algo fuera de 0-1.
- Se mide en píxeles: las coordenadas normalizadas deforman las distancias si la imagen
  no es cuadrada.
- El estado de una mano se olvida en cuanto deja de verse.
Pendiente, con sus acciones (necesitan el pulgar):
- SELECT exigirá además el índice no plegado: en un puño, la punta del pulgar queda junto
  al índice y se confundiría con un pellizco. Histéresis también en el pellizco.
- AREA solo con recognize(..., allow_area=True) (modo AREA); si no, la L cuenta como DRAW,
  porque un pulgar suelto al dibujar no debe cortar el trazo.
"""

from dataclasses import dataclass, field

import numpy as np

from .. import config
from .types import Gesture, GestureEvent, Hand, Handedness

_WRIST = 0
_INDEX_TIP = 8
_PIPS = [6, 10, 14, 18]  # índice, corazón, anular, meñique
_TIPS = [8, 12, 16, 20]
_PALM = [0, 5, 9, 13, 17]  # muñeca y nudillos

# Dedos extendidos (índice, corazón, anular, meñique) -> gesto. El resto es NONE.
_GESTURE_BY_FINGERS = {
    (True, False, False, False): Gesture.DRAW,
    (True, True, False, False): Gesture.POINT,
    (True, True, True, True): Gesture.OPEN,
    (False, False, False, False): Gesture.ERASE,
}


@dataclass
class _HandState:
    extended: np.ndarray = field(default_factory=lambda: np.zeros(len(_TIPS), dtype=bool))
    stable: Gesture = Gesture.NONE
    candidate: Gesture = Gesture.NONE
    count: int = 0


class GestureRecognizer:
    """Clasifica cada mano y estabiliza el gesto fotograma a fotograma."""

    def __init__(self) -> None:
        self._states: dict[Handedness, _HandState] = {}

    def recognize(self, hands: list[Hand], frame_size: tuple[int, int]) -> list[GestureEvent]:
        size = np.array(frame_size, dtype=np.float32)
        states = {}
        events = []
        for hand in hands:
            state = self._states.get(hand.handedness, _HandState())
            states[hand.handedness] = state
            points = hand.points * size
            state.extended = _extended_fingers(points, state.extended)
            observed = _GESTURE_BY_FINGERS.get(tuple(state.extended), Gesture.NONE)
            gesture = _stabilize(state, observed)
            events.append(
                GestureEvent(gesture, _pointer(points, gesture, size), hand.handedness)
            )
        self._states = states
        return events


def _extended_fingers(points: np.ndarray, previous: np.ndarray) -> np.ndarray:
    wrist = points[_WRIST]
    tip_reach = np.linalg.norm(points[_TIPS] - wrist, axis=1)
    pip_reach = np.linalg.norm(points[_PIPS] - wrist, axis=1)
    ratios = tip_reach / pip_reach
    thresholds = np.where(previous, config.FINGER_EXTENDED_OFF, config.FINGER_EXTENDED_ON)
    return ratios > thresholds


def _stabilize(state: _HandState, observed: Gesture) -> Gesture:
    if observed == state.stable:
        state.count = 0
        return state.stable
    if observed != state.candidate:
        state.candidate = observed
        state.count = 0
    state.count += 1
    needed = config.DRAW_EXIT_FRAMES if state.stable is Gesture.DRAW else config.N_FRAMES
    if state.count >= needed:
        state.stable = observed
        state.count = 0
    return state.stable


def _pointer(points: np.ndarray, gesture: Gesture, size: np.ndarray) -> tuple[float, float]:
    pointer = points[_PALM].mean(axis=0) if gesture is Gesture.ERASE else points[_INDEX_TIP]
    x, y = np.clip(pointer, 0, size - 1)
    return float(x), float(y)
