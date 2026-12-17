"""Pruebas de model/geometry.py.

Casos: trasladar, escalar y rotar con resultados conocidos; ida y vuelta al original;
el array de entrada no se modifica; factor de escala no válido; distancia a una polilínea.
Dependencias: pytest, numpy, model.
"""

import math

import numpy as np
import pytest

from aerotrazo.model import geometry

ORIGIN = (0, 0)


@pytest.fixture
def points():
    """Array de solo lectura, como los de Stroke: falla si una función lo modifica."""
    array = np.array([(0, 0), (4, 0), (4, 2)], dtype=np.float32)
    array.setflags(write=False)
    return array


def test_bounding_box_and_center(points):
    assert geometry.bounding_box(points) == (0, 0, 4, 2)
    assert geometry.center(points) == (2, 1)


def test_translate(points):
    moved = geometry.translate(points, 10, -5)
    np.testing.assert_allclose(moved, [(10, -5), (14, -5), (14, -3)])


def test_scale_keeps_origin_fixed(points):
    scaled = geometry.scale(points, 2, origin=(4, 0))
    np.testing.assert_allclose(scaled, [(-4, 0), (4, 0), (4, 4)])


@pytest.mark.parametrize("factor", [0, -1])
def test_scale_rejects_non_positive_factor(points, factor):
    with pytest.raises(ValueError):
        geometry.scale(points, factor, ORIGIN)


def test_positive_rotation_is_clockwise_on_screen(points):
    rotated = geometry.rotate(points, math.pi / 2, ORIGIN)
    np.testing.assert_allclose(rotated, [(0, 0), (0, 4), (-2, 4)], atol=1e-6)


def test_inverse_transforms_restore_points(points):
    pivot = geometry.center(points)
    rotated = geometry.rotate(points, 0.7, pivot)
    scaled = geometry.scale(rotated, 3, pivot)
    restored = geometry.rotate(geometry.scale(scaled, 1 / 3, pivot), -0.7, pivot)
    np.testing.assert_allclose(restored, points, atol=1e-6)


@pytest.mark.parametrize(
    ("point", "expected"),
    [((2, 0), 0), ((2, -3), 3), ((-3, -4), 5), ((6, 1), 2)],
)
def test_distance_to_polyline(points, point, expected):
    assert geometry.distance_to_polyline(point, points) == pytest.approx(expected)


@pytest.mark.parametrize("vertices", [[(0, 0)], [(0, 0), (0, 0)]])
def test_distance_to_degenerate_polyline(vertices):
    assert geometry.distance_to_polyline((3, 4), np.array(vertices)) == pytest.approx(5)
