"""Stroke y Document: los trazos del dibujo, guardados como vectores.

Dependencias: numpy, model.brush.
Contratos:
- Stroke: points (float32, Nx2, píxeles del lienzo), brush. Inmutable, eq=False.
- Document:
  - add_stroke(stroke) -> int (id), get_stroke(id), replace_stroke(id, stroke),
    remove_stroke(id), clear()
  - get_stroke_at(point, tolerance) -> int | None
  - strokes: en orden de dibujo, el último encima.
Notas:
- get_stroke_at mide la distancia a los segmentos, no solo a los puntos, suma medio grosor
  y, en caso de solape, devuelve el trazo de encima.
- Admitir trazos de un solo punto.
"""

from dataclasses import dataclass

import numpy as np

from aerotrazo.model.brush import Brush


@dataclass(frozen=True, eq=False)
class Stroke:
    points: np.ndarray
    brush: Brush

    def __post_init__(self) -> None:
        points = np.array(self.points, dtype=np.float32)
        if points.ndim != 2 or points.shape[1] != 2 or len(points) == 0:
            raise ValueError(f"points debe tener forma (N, 2) con N >= 1: {points.shape}")
        points.setflags(write=False)
        object.__setattr__(self, "points", points)


class Document:
    def __init__(self) -> None:
        self._strokes: dict[int, Stroke] = {}
        self._next_id = 0

    @property
    def strokes(self) -> tuple[Stroke, ...]:
        return tuple(self._strokes.values())

    def add_stroke(self, stroke: Stroke) -> int:
        stroke_id = self._next_id
        self._next_id += 1
        self._strokes[stroke_id] = stroke
        return stroke_id

    def get_stroke(self, stroke_id: int) -> Stroke:
        return self._strokes[stroke_id]

    def replace_stroke(self, stroke_id: int, stroke: Stroke) -> None:
        if stroke_id not in self._strokes:
            raise KeyError(stroke_id)
        self._strokes[stroke_id] = stroke

    def remove_stroke(self, stroke_id: int) -> None:
        del self._strokes[stroke_id]

    def clear(self) -> None:
        self._strokes.clear()

    def get_stroke_at(self, point: tuple[float, float], tolerance: float) -> int | None:
        for stroke_id, stroke in reversed(self._strokes.items()):
            reach = tolerance + stroke.brush.thickness / 2
            if _distance_to_polyline(point, stroke.points) <= reach:
                return stroke_id
        return None


def _distance_to_polyline(point: tuple[float, float], points: np.ndarray) -> float:
    target = np.asarray(point, dtype=np.float32)
    if len(points) == 1:
        return float(np.linalg.norm(points[0] - target))
    starts = points[:-1]
    segments = points[1:] - starts
    lengths_sq = np.einsum("ij,ij->i", segments, segments)
    projections = np.einsum("ij,ij->i", target - starts, segments)
    # Los segmentos de longitud cero (puntos repetidos) se miden desde su inicio.
    t = np.clip(projections / np.where(lengths_sq > 0, lengths_sq, 1), 0, 1)
    nearest = starts + t[:, None] * segments
    return float(np.linalg.norm(nearest - target, axis=1).min())
