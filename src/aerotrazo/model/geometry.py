"""Matemáticas puras sobre puntos. No conoce trazos ni pinceles.

Dependencias: numpy.
Contratos (points: array Nx2; las transformaciones devuelven un array nuevo):
- Point: alias de (x, y).
- bounding_box(points) -> (left, top, right, bottom).
- center(points) -> Point, centro del cuadro delimitador.
- translate(points, dx, dy), scale(points, factor, origin), rotate(points, angle, origin).
- distance_to_polyline(point, vertices) -> distancia mínima a los segmentos.
Notas:
- Ángulos en radianes. En píxeles la Y crece hacia abajo: positivo = giro horario en pantalla.
- scale exige factor > 0.
"""

import math

import numpy as np

Point = tuple[float, float]


def bounding_box(points: np.ndarray) -> tuple[float, float, float, float]:
    left, top = points.min(axis=0)
    right, bottom = points.max(axis=0)
    return float(left), float(top), float(right), float(bottom)


def center(points: np.ndarray) -> Point:
    left, top, right, bottom = bounding_box(points)
    return (left + right) / 2, (top + bottom) / 2


def translate(points: np.ndarray, dx: float, dy: float) -> np.ndarray:
    return points + np.array([dx, dy])


def scale(points: np.ndarray, factor: float, origin: Point) -> np.ndarray:
    if factor <= 0:
        raise ValueError(f"factor debe ser mayor que 0: {factor}")
    pivot = np.array(origin)
    return pivot + (points - pivot) * factor


def rotate(points: np.ndarray, angle: float, origin: Point) -> np.ndarray:
    pivot = np.array(origin)
    cos, sin = math.cos(angle), math.sin(angle)
    # Traspuesta de la matriz habitual, porque cada punto es una fila.
    rotation = np.array([[cos, sin], [-sin, cos]])
    return pivot + (points - pivot) @ rotation


def distance_to_polyline(point: Point, vertices: np.ndarray) -> float:
    target = np.array(point, dtype=np.float32)
    if len(vertices) == 1:
        return float(np.linalg.norm(vertices[0] - target))

    starts = vertices[:-1]
    segments = vertices[1:] - starts
    projections = np.sum((target - starts) * segments, axis=1)
    squared_lengths = np.sum(segments**2, axis=1)
    # Un segmento de longitud cero (puntos repetidos) se mide desde su inicio.
    squared_lengths[squared_lengths == 0] = 1
    fractions = np.clip(projections / squared_lengths, 0, 1)

    nearest_points = starts + fractions[:, np.newaxis] * segments
    return float(np.linalg.norm(nearest_points - target, axis=1).min())
