"""Pruebas de model/brush.py.

Casos: valores fuera de rango en cada campo; color y grosor no enteros.
Dependencias: pytest, model.
"""

from dataclasses import replace

import pytest

from aerotrazo.model.brush import Brush

VALID_BRUSH = Brush(color=(0, 0, 0), thickness=1)


@pytest.mark.parametrize(
    "changes",
    [
        {"color": (0, 0, 256)},
        {"color": (0, 0)},
        {"color": (0, 0, 0.5)},
        {"thickness": 2.5},
        {"thickness": 0},
        {"opacity": 1.1},
        {"spacing": 0},
    ],
)
def test_rejects_invalid_values(changes):
    with pytest.raises(ValueError):
        replace(VALID_BRUSH, **changes)
