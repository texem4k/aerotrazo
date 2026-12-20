"""Pruebas de model/document.py.

Casos: añadir, reemplazar, borrar y limpiar; orden de los trazos; ids estables;
get_stroke_at sobre un segmento, fuera de tolerancia, con solape y con un solo punto;
revision sube con cada cambio.
Dependencias: pytest, numpy, model.
"""

import numpy as np
import pytest

from aerotrazo.model.brush import Brush
from aerotrazo.model.document import Document, Stroke

BRUSH = Brush(color=(0, 0, 255), thickness=4)


def make_stroke(*points):
    return Stroke(np.array(points), BRUSH)


@pytest.mark.parametrize("points", [np.empty((0, 2)), np.zeros(2), np.zeros((3, 3))])
def test_stroke_rejects_invalid_points(points):
    with pytest.raises(ValueError):
        Stroke(points, BRUSH)


def test_stroke_is_independent_from_source_array():
    source = np.zeros((2, 2), dtype=np.float32)
    stroke = Stroke(source, BRUSH)
    source[0] = 99
    assert stroke.points[0].tolist() == [0, 0]
    with pytest.raises(ValueError):
        stroke.points[0] = 1


def test_replace_keeps_id_and_order():
    document = Document()
    first, second, new = (make_stroke((i, i)) for i in range(3))
    first_id = document.add_stroke(first)
    document.add_stroke(second)
    document.replace_stroke(first_id, new)
    assert document.get_stroke(first_id) is new
    assert document.strokes == (new, second)


def test_ids_are_not_reused():
    document = Document()
    first_id = document.add_stroke(make_stroke((0, 0)))
    document.remove_stroke(first_id)
    second_id = document.add_stroke(make_stroke((0, 0)))
    document.clear()
    third_id = document.add_stroke(make_stroke((0, 0)))
    assert len({first_id, second_id, third_id}) == 3


def test_revision_increases_with_every_change():
    document = Document()
    revisions = [document.revision]
    stroke_id = document.add_stroke(make_stroke((0, 0)))
    revisions.append(document.revision)
    document.replace_stroke(stroke_id, make_stroke((1, 1)))
    revisions.append(document.revision)
    document.remove_stroke(stroke_id)
    revisions.append(document.revision)
    document.clear()
    revisions.append(document.revision)
    assert revisions == sorted(set(revisions))


def test_clear_removes_all_strokes():
    document = Document()
    document.add_stroke(make_stroke((0, 0)))
    document.add_stroke(make_stroke((1, 1)))
    document.clear()
    assert document.strokes == ()


def test_unknown_id_raises():
    document = Document()
    with pytest.raises(KeyError):
        document.get_stroke(0)
    with pytest.raises(KeyError):
        document.replace_stroke(0, make_stroke((0, 0)))
    with pytest.raises(KeyError):
        document.remove_stroke(0)


def test_get_stroke_at_measures_segments_and_thickness():
    document = Document()
    stroke_id = document.add_stroke(make_stroke((0, 0), (100, 0)))
    assert document.get_stroke_at((50, 5), tolerance=3) == stroke_id
    assert document.get_stroke_at((50, 5.5), tolerance=3) is None
    assert document.get_stroke_at((106, 0), tolerance=3) is None


def test_get_stroke_at_returns_top_stroke():
    document = Document()
    document.add_stroke(make_stroke((0, 0), (100, 0)))
    top_id = document.add_stroke(make_stroke((50, -50), (50, 50)))
    assert document.get_stroke_at((50, 0), tolerance=0) == top_id


@pytest.mark.parametrize("points", [[(10, 10)], [(10, 10), (10, 10)]])
def test_get_stroke_at_with_degenerate_strokes(points):
    document = Document()
    stroke_id = document.add_stroke(make_stroke(*points))
    assert document.get_stroke_at((11, 10), tolerance=0) == stroke_id
    assert document.get_stroke_at((20, 10), tolerance=0) is None
