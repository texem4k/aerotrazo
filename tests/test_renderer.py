"""Pruebas de render/renderer.py sobre fotogramas sintéticos pequeños.

Casos: sin trazos el fotograma no cambia y no se modifica el original; un trazo pinta su
color; trazo de un punto; overlays se pintan pero no quedan en la capa; la capa no se
repinta sin cambios, al añadir solo pinta lo nuevo y al reemplazar o borrar se rehace; la
opacidad no oscurece los cruces y se mezcla también en overlays; trazos fuera de la
imagen; patrón sin pintado.
Dependencias: pytest, numpy, app_state, model, render.
"""

import numpy as np
import pytest

from aerotrazo.app_state import AppState
from aerotrazo.model.brush import Brush, BrushPattern
from aerotrazo.model.document import Stroke
from aerotrazo.render import renderer
from aerotrazo.render.renderer import Renderer

GRAY = 100
RED = (0, 0, 255)


@pytest.fixture
def frame():
    image = np.full((60, 80, 3), GRAY, dtype=np.uint8)
    image.setflags(write=False)  # render no debe modificar el fotograma de entrada
    return image


def line(*points, color=RED, thickness=5, opacity=1.0, pattern=BrushPattern.SOLID):
    brush = Brush(color=color, thickness=thickness, opacity=opacity, pattern=pattern)
    return Stroke(np.array(points), brush)


def test_without_strokes_frame_is_unchanged(frame):
    image = Renderer().render(frame, AppState())
    assert image is not frame
    np.testing.assert_array_equal(image, frame)


def test_stroke_is_painted_with_its_color(frame):
    state = AppState()
    state.document.add_stroke(line((10, 30), (70, 30)))
    image = Renderer().render(frame, state)
    assert image[30, 40].tolist() == list(RED)
    assert image[5, 40].tolist() == [GRAY] * 3


def test_single_point_stroke_paints_a_dot(frame):
    state = AppState()
    state.document.add_stroke(line((40, 30), thickness=9))
    image = Renderer().render(frame, state)
    assert image[30, 40].tolist() == list(RED)
    assert image[30, 50].tolist() == [GRAY] * 3


def test_overlays_are_painted_but_not_cached(frame):
    state = AppState()
    painter = Renderer()
    state.overlays.append(line((10, 30), (70, 30)))
    assert painter.render(frame, state)[30, 40].tolist() == list(RED)
    state.overlays.clear()
    assert painter.render(frame, state)[30, 40].tolist() == [GRAY] * 3


def test_layer_is_only_repainted_as_needed(frame, monkeypatch):
    calls = []
    real_paint = renderer._paint

    def counting_paint(*args):
        calls.append(args)
        return real_paint(*args)

    monkeypatch.setattr(renderer, "_paint", counting_paint)
    state = AppState()
    first_id = state.document.add_stroke(line((10, 30), (70, 30)))
    painter = Renderer()
    painter.render(frame, state)
    painter.render(frame, state)
    assert len(calls) == 1  # sin cambios en el documento no se repinta

    state.document.add_stroke(line((10, 10), (70, 10)))
    image = painter.render(frame, state)
    assert len(calls) == 2  # al añadir, solo se pinta el trazo nuevo
    assert image[10, 40].tolist() == list(RED)

    state.document.replace_stroke(first_id, line((10, 50), (70, 50)))
    image = painter.render(frame, state)
    assert len(calls) == 4  # al reemplazar, se rehace la capa con los dos trazos
    assert image[30, 40].tolist() == [GRAY] * 3
    assert image[50, 40].tolist() == list(RED)


def test_removed_strokes_disappear(frame):
    state = AppState()
    stroke_id = state.document.add_stroke(line((10, 30), (70, 30)))
    painter = Renderer()
    painter.render(frame, state)
    state.document.remove_stroke(stroke_id)
    np.testing.assert_array_equal(painter.render(frame, state), frame)


def test_transparent_overlay_is_blended(frame):
    state = AppState()
    state.overlays.append(line((10, 30), (70, 30), opacity=0.5))
    expected = np.array([GRAY, GRAY, GRAY]) * 0.5 + np.array(RED) * 0.5
    pixel = Renderer().render(frame, state)[30, 40].astype(int)
    np.testing.assert_allclose(pixel, expected, atol=1)


def test_opacity_does_not_darken_self_crossings(frame):
    state = AppState()
    cross = line((10, 10), (70, 50), (70, 10), (10, 50), thickness=7, opacity=0.5)
    state.document.add_stroke(cross)
    image = Renderer().render(frame, state).astype(int)
    crossing = image[30, 40]
    elsewhere = image[10, 70]
    expected = np.array([GRAY, GRAY, GRAY]) * 0.5 + np.array(RED) * 0.5
    np.testing.assert_allclose(crossing, expected, atol=1)
    np.testing.assert_allclose(elsewhere, expected, atol=1)


def test_strokes_outside_the_frame(frame):
    state = AppState()
    state.document.add_stroke(line((-50, -50), (-10, -10)))
    state.document.add_stroke(line((-20, 30), (20, 30)))
    image = Renderer().render(frame, state)
    assert image[30, 10].tolist() == list(RED)
    assert image[5, 5].tolist() == [GRAY] * 3


def test_unpainted_pattern_raises(frame):
    state = AppState()
    state.overlays.append(line((10, 30), (70, 30), pattern=BrushPattern.DASHED))
    with pytest.raises(NotImplementedError):
        Renderer().render(frame, state)
