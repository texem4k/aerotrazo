"""Pruebas de model/drawing_area.py.

Casos: esquinas en cualquier orden; puntos dentro, en el borde y fuera; contorno cerrado;
límites invertidos.
Dependencias: pytest, model.
"""

import pytest

from aerotrazo.model.drawing_area import DrawingArea

AREA = DrawingArea(left=10, top=20, right=30, bottom=60)


@pytest.mark.parametrize(
    ("corner", "opposite"),
    [
        ((10, 20), (30, 60)),
        ((30, 60), (10, 20)),
        ((30, 20), (10, 60)),
        ((10, 60), (30, 20)),
    ],
)
def test_from_corners_accepts_any_order(corner, opposite):
    assert DrawingArea.from_corners(corner, opposite) == AREA


@pytest.mark.parametrize("point", [(20, 40), (10, 20), (30, 60)])
def test_contains_interior_and_border(point):
    assert AREA.contains(point)


@pytest.mark.parametrize("point", [(9, 40), (31, 40), (20, 19), (20, 61)])
def test_excludes_points_outside_each_side(point):
    assert not AREA.contains(point)


def test_outline_is_closed():
    assert AREA.outline().tolist() == [[10, 20], [30, 20], [30, 60], [10, 60], [10, 20]]


def test_rejects_inverted_limits():
    with pytest.raises(ValueError):
        DrawingArea(left=30, top=20, right=10, bottom=60)
