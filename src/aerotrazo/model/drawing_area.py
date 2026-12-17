"""DrawingArea: rectángulo fuera del cual no se dibuja.

Dependencias: numpy, model.geometry.
Contratos:
- DrawingArea: left, top, right, bottom en píxeles. Inmutable.
- from_corners(corner, opposite): dos esquinas opuestas, en cualquier orden.
- contains(point) -> bool; el borde cuenta como interior.
- outline() -> ndarray Nx2 cerrado, para pintar el borde con un Brush.
Notas:
- Sin área definida (None) se dibuja en todo el lienzo.
- Aquí solo va la geometría; el gesto con dos manos está en actions/area.py.
"""

from dataclasses import dataclass

import numpy as np

from aerotrazo.model.geometry import Point


@dataclass(frozen=True)
class DrawingArea:
    left: float
    top: float
    right: float
    bottom: float

    def __post_init__(self) -> None:
        if self.left > self.right or self.top > self.bottom:
            raise ValueError(f"los límites están invertidos: {self}")

    @classmethod
    def from_corners(cls, corner: Point, opposite: Point) -> "DrawingArea":
        left, right = sorted((corner[0], opposite[0]))
        top, bottom = sorted((corner[1], opposite[1]))
        return cls(left, top, right, bottom)

    def contains(self, point: Point) -> bool:
        x, y = point
        return self.left <= x <= self.right and self.top <= y <= self.bottom

    def outline(self) -> np.ndarray:
        return np.array(
            [
                (self.left, self.top),
                (self.right, self.top),
                (self.right, self.bottom),
                (self.left, self.bottom),
                (self.left, self.top),
            ],
            dtype=np.float32,
        )
