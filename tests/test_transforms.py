"""Pruebas de model/transforms.py.

Casos: mover, escalar y rotar respecto al centro o a un origin dado; se conserva el pincel
y el trazo original no cambia.
Dependencias: pytest, numpy, model.
"""

import math

import numpy as np
import pytest

from aerotrazo.model import transforms
from aerotrazo.model.brush import Brush
from aerotrazo.model.document import Stroke

POINTS = [(0, 0), (4, 0), (4, 2)]


@pytest.fixture
def stroke():
    return Stroke(np.array(POINTS), Brush(color=(0, 0, 255), thickness=4))


@pytest.mark.parametrize(
    ("transform", "amounts", "expected"),
    [
        (transforms.translate, (10, -5), [(10, -5), (14, -5), (14, -3)]),
        (transforms.scale, (2,), [(-2, -1), (6, -1), (6, 3)]),
        (transforms.rotate, (math.pi / 2,), [(3, -1), (3, 3), (1, 3)]),
    ],
)
def test_transform_returns_new_stroke_with_same_brush(stroke, transform, amounts, expected):
    transformed = transform(stroke, *amounts)
    np.testing.assert_allclose(transformed.points, expected, atol=1e-6)
    assert transformed.brush is stroke.brush
    np.testing.assert_array_equal(stroke.points, POINTS)


@pytest.mark.parametrize(
    ("transform", "amount", "expected"),
    [
        (transforms.scale, 2, [(0, 0), (8, 0), (8, 4)]),
        (transforms.rotate, math.pi / 2, [(0, 0), (0, 4), (-2, 4)]),
    ],
)
def test_transform_around_given_origin(stroke, transform, amount, expected):
    transformed = transform(stroke, amount, origin=(0, 0))
    np.testing.assert_allclose(transformed.points, expected, atol=1e-6)
