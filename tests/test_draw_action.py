"""Pruebas de actions/draw.py con eventos sintéticos.

Casos: el trazo en curso va en overlays y pasa a Document al terminar el gesto o al
desaparecer la mano; descarta puntos casi repetidos; conserva el pincel inicial; solo
dibuja la mano que empezó; salir del área cierra el trazo y volver a entrar abre otro.
Dependencias: pytest, numpy, config, app_state, detection.types, model.
"""

from dataclasses import replace

import numpy as np

from aerotrazo import config
from aerotrazo.actions.draw import DrawAction
from aerotrazo.app_state import AppState
from aerotrazo.detection.types import Gesture, GestureEvent, Handedness
from aerotrazo.model.drawing_area import DrawingArea

RIGHT, LEFT = Handedness.RIGHT, Handedness.LEFT
STEP = config.MIN_POINT_DISTANCE * 5


def draw(x, y=0.0, hand=RIGHT):
    return GestureEvent(Gesture.DRAW, (x, y), hand)


def pause(x, y=0.0, hand=RIGHT):
    return GestureEvent(Gesture.OPEN, (x, y), hand)


def run(action, state, frames):
    """Pasa una lista de eventos por fotograma, vaciando overlays como hace App."""
    for events in frames:
        state.overlays.clear()
        action.update(events, state)


def stroke_points(state, index=0):
    return state.document.strokes[index].points.tolist()


def test_stroke_is_overlay_while_drawing_and_document_after():
    action, state = DrawAction(), AppState()
    run(action, state, [[draw(0)], [draw(STEP)]])
    assert state.document.strokes == ()
    [overlay] = state.overlays
    assert overlay.points.tolist() == [[0, 0], [STEP, 0]]

    run(action, state, [[pause(2 * STEP)]])
    assert state.overlays == []
    assert stroke_points(state) == [[0, 0], [STEP, 0]]


def test_hand_disappearing_finishes_stroke():
    action, state = DrawAction(), AppState()
    run(action, state, [[draw(0)], []])
    assert len(state.document.strokes) == 1


def test_single_point_stroke_is_kept():
    action, state = DrawAction(), AppState()
    run(action, state, [[draw(5, 5)], [pause(5, 5)]])
    assert stroke_points(state) == [[5, 5]]


def test_near_duplicate_points_are_dropped():
    action, state = DrawAction(), AppState()
    almost = config.MIN_POINT_DISTANCE / 2
    run(action, state, [[draw(0)], [draw(almost)], [draw(STEP)], []])
    assert stroke_points(state) == [[0, 0], [STEP, 0]]


def test_keeps_brush_it_started_with():
    action, state = DrawAction(), AppState()
    original = state.brush
    run(action, state, [[draw(0)]])
    state.brush = replace(original, thickness=original.thickness + 1)
    run(action, state, [[draw(STEP)], []])
    assert state.document.strokes[0].brush is original


def test_only_the_hand_that_started_draws():
    action, state = DrawAction(), AppState()
    run(
        action,
        state,
        [
            [draw(0, hand=RIGHT), draw(500, hand=LEFT)],
            [draw(STEP, hand=RIGHT), draw(600, hand=LEFT)],
            [pause(STEP, hand=RIGHT), draw(700, hand=LEFT)],
            [draw(800, hand=LEFT)],
            [],
        ],
    )
    first, second = state.document.strokes
    assert first.points[:, 0].tolist() == [0, STEP]
    assert second.points[:, 0].tolist() == [700, 800]


def test_leaving_area_finishes_and_reentering_starts_new_stroke():
    action, state = DrawAction(), AppState()
    state.area = DrawingArea(left=0, top=-10, right=100, bottom=10)
    run(action, state, [[draw(10)], [draw(50)], [draw(150)], [draw(90)], [draw(70)], []])
    assert stroke_points(state, 0) == [[10, 0], [50, 0]]
    assert stroke_points(state, 1) == [[90, 0], [70, 0]]


def test_drawing_outside_area_does_nothing():
    action, state = DrawAction(), AppState()
    state.area = DrawingArea(left=0, top=0, right=100, bottom=100)
    run(action, state, [[draw(200, 200)], [draw(300, 200)], []])
    assert state.document.strokes == ()
    assert np.size(state.overlays) == 0
