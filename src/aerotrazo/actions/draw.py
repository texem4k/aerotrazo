"""DrawAction: crea trazos mientras el gesto es DRAW.

Dependencias: numpy, config, app_state, model (brush, document, geometry), detection.types.
Contrato: update(events, state), según actions/__init__.py.
Notas:
- El trazo en curso va en state.overlays; al terminar el gesto pasa a Document.
- Conserva el pincel con el que empezó.
- Salir del área cierra el trazo; volver a entrar empieza otro.
- Descartar puntos casi repetidos. Dibuja una sola mano: la que empezó el trazo.
"""

import math

import numpy as np

from .. import config
from ..app_state import AppState
from ..detection.types import Gesture, GestureEvent, Handedness
from ..model.brush import Brush
from ..model.document import Stroke
from ..model.drawing_area import DrawingArea
from ..model.geometry import Point


class DrawAction:
    def __init__(self) -> None:
        self._hand: Handedness | None = None
        self._brush: Brush | None = None
        self._points: list[Point] = []

    def update(self, events: list[GestureEvent], state: AppState) -> None:
        if self._hand is not None:
            event = next((e for e in events if e.handedness is self._hand), None)
            if event is not None and _can_draw(event, state.area):
                self._add_point(event.pointer)
            else:
                self._finish(state)

        if self._hand is None:
            event = next((e for e in events if _can_draw(e, state.area)), None)
            if event is not None:
                self._hand = event.handedness
                self._brush = state.brush
                self._points = [event.pointer]

        if self._hand is not None:
            state.overlays.append(self._stroke())

    def _add_point(self, point: Point) -> None:
        if math.dist(point, self._points[-1]) >= config.MIN_POINT_DISTANCE:
            self._points.append(point)

    def _finish(self, state: AppState) -> None:
        state.document.add_stroke(self._stroke())
        self._hand = None
        self._brush = None
        self._points = []

    def _stroke(self) -> Stroke:
        return Stroke(np.array(self._points), self._brush)


def _can_draw(event: GestureEvent, area: DrawingArea | None) -> bool:
    return event.gesture is Gesture.DRAW and (area is None or area.contains(event.pointer))
